"""Evaluation helpers for OCR-only and source-image end-to-end experiments."""
from __future__ import annotations

import random
from collections import defaultdict
from collections.abc import Sequence

from alpr.metrics import normalize_plate


def end_to_end_exact_match_accuracy(
    references: Sequence[str], predictions: Sequence[str]
) -> float:
    """Compute source-image exact match; empty/missed predictions count as failures."""
    if len(references) != len(predictions):
        raise ValueError("references and predictions must have equal length")
    if not references:
        raise ValueError("cannot evaluate an empty sample")
    refs = [normalize_plate(value) for value in references]
    preds = [normalize_plate(value) for value in predictions]
    return sum(bool(pred) and ref == pred for ref, pred in zip(refs, preds)) / len(refs)


def paired_group_bootstrap_delta(
    references: Sequence[str],
    baseline_predictions: Sequence[str],
    candidate_predictions: Sequence[str],
    group_ids: Sequence[str],
    *,
    n_resamples: int = 2000,
    confidence: float = 0.95,
    seed: int = 42,
) -> dict[str, float | int]:
    """Cluster-bootstrap the paired exact-match accuracy difference.

    Groups (e.g. vehicle, recording sequence or plate identity) are sampled
    with replacement; all samples from a selected group move together.
    """
    lengths = {
        len(references), len(baseline_predictions),
        len(candidate_predictions), len(group_ids),
    }
    if len(lengths) != 1:
        raise ValueError("all input sequences must have equal length")
    if not references:
        raise ValueError("cannot bootstrap an empty sample")
    if n_resamples < 100:
        raise ValueError("n_resamples must be at least 100")
    if not 0 < confidence < 1:
        raise ValueError("confidence must be in (0, 1)")
    if any(not str(group).strip() for group in group_ids):
        raise ValueError("group_ids must be non-empty")

    refs = [normalize_plate(value) for value in references]
    base = [normalize_plate(value) for value in baseline_predictions]
    candidate = [normalize_plate(value) for value in candidate_predictions]
    groups: dict[str, list[int]] = defaultdict(list)
    for index, group in enumerate(group_ids):
        groups[str(group)].append(index)
    group_names = list(groups)
    if len(group_names) < 2:
        raise ValueError("at least two independent groups are required")

    def accuracy(indices: list[int], outputs: list[str]) -> float:
        if not indices:
            return 0.0
        return sum(bool(outputs[i]) and refs[i] == outputs[i] for i in indices) / len(indices)

    all_indices = list(range(len(refs)))
    observed_delta = accuracy(all_indices, candidate) - accuracy(all_indices, base)
    rng = random.Random(seed)
    deltas: list[float] = []
    for _ in range(n_resamples):
        sampled_groups = [rng.choice(group_names) for _ in group_names]
        sampled_indices = [
            index for group in sampled_groups for index in groups[group]
        ]
        deltas.append(accuracy(sampled_indices, candidate) - accuracy(sampled_indices, base))

    deltas.sort()
    alpha = (1.0 - confidence) / 2.0
    lower_index = max(0, min(len(deltas) - 1, int(alpha * len(deltas))))
    upper_index = max(0, min(len(deltas) - 1, int((1.0 - alpha) * len(deltas)) - 1))
    return {
        "baseline_accuracy": accuracy(all_indices, base),
        "candidate_accuracy": accuracy(all_indices, candidate),
        "observed_delta": observed_delta,
        "confidence": confidence,
        "ci_lower": deltas[lower_index],
        "ci_upper": deltas[upper_index],
        "n_samples": len(refs),
        "n_groups": len(group_names),
        "n_resamples": n_resamples,
    }
