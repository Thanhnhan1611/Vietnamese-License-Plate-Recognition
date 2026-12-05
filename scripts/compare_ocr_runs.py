"""Paired comparison of two OCR ablation prediction CSV files."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from alpr.evaluation import paired_group_bootstrap_delta
from alpr.metrics import normalize_plate


def read_predictions(path: Path) -> dict[str, dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    required = {"image_path", "group_id", "ground_truth", "prediction"}
    if not rows or not required.issubset(rows[0]):
        raise ValueError(f"{path} must include columns: {', '.join(sorted(required))}")
    output: dict[str, dict[str, str]] = {}
    for row in rows:
        key = (row.get("image_path") or "").strip()
        if not key:
            raise ValueError(f"{path} contains an empty image_path")
        if key in output:
            raise ValueError(f"{path} contains duplicate image_path rows")
        output[key] = row
    return output


def compare_prediction_files(
    baseline_rows: dict[str, dict[str, str]],
    candidate_rows: dict[str, dict[str, str]],
    *,
    n_resamples: int = 2000,
    confidence: float = 0.95,
    seed: int = 42,
) -> dict:
    if set(baseline_rows) != set(candidate_rows):
        missing_candidate = len(set(baseline_rows) - set(candidate_rows))
        missing_baseline = len(set(candidate_rows) - set(baseline_rows))
        raise ValueError(
            "Prediction files do not contain the same examples "
            f"(missing from candidate={missing_candidate}, missing from baseline={missing_baseline})"
        )

    ordered_keys = sorted(baseline_rows)
    references: list[str] = []
    baseline_predictions: list[str] = []
    candidate_predictions: list[str] = []
    group_ids: list[str] = []
    for key in ordered_keys:
        base = baseline_rows[key]
        candidate = candidate_rows[key]
        reference = normalize_plate(base["ground_truth"])
        candidate_reference = normalize_plate(candidate["ground_truth"])
        if reference != candidate_reference:
            raise ValueError(f"Ground-truth mismatch for sample key {key!r}")
        base_group = (base.get("group_id") or "").strip()
        candidate_group = (candidate.get("group_id") or "").strip()
        if not base_group or base_group != candidate_group:
            raise ValueError(f"Missing or inconsistent group_id for sample key {key!r}")
        references.append(reference)
        baseline_predictions.append(normalize_plate(base["prediction"]))
        candidate_predictions.append(normalize_plate(candidate["prediction"]))
        group_ids.append(base_group)

    result = paired_group_bootstrap_delta(
        references,
        baseline_predictions,
        candidate_predictions,
        group_ids,
        n_resamples=n_resamples,
        confidence=confidence,
        seed=seed,
    )
    result["baseline_method"] = next(iter(baseline_rows.values())).get("method", "baseline")
    result["candidate_method"] = next(iter(candidate_rows.values())).get("method", "candidate")
    result["comparison_unit"] = "paired source crop; bootstrap clusters by group_id"
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("results/metrics/paired_comparison.json"))
    parser.add_argument("--resamples", type=int, default=2000)
    parser.add_argument("--confidence", type=float, default=0.95)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    result = compare_prediction_files(
        read_predictions(args.baseline),
        read_predictions(args.candidate),
        n_resamples=args.resamples,
        confidence=args.confidence,
        seed=args.seed,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"Saved comparison: {args.output}")


if __name__ == "__main__":
    main()
