"""Text recognition metrics. Inputs must be normalized consistently."""
from __future__ import annotations

import re
from collections.abc import Iterable


def normalize_plate(text: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(text).upper())


def edit_distance(reference: str, hypothesis: str) -> int:
    """Levenshtein distance using O(min(n, m)) memory."""
    if len(reference) < len(hypothesis):
        reference, hypothesis = hypothesis, reference
    previous = list(range(len(hypothesis) + 1))
    for i, ref_char in enumerate(reference, start=1):
        current = [i]
        for j, hyp_char in enumerate(hypothesis, start=1):
            current.append(min(
                current[-1] + 1,
                previous[j] + 1,
                previous[j - 1] + (ref_char != hyp_char),
            ))
        previous = current
    return previous[-1]


def corpus_cer(references: Iterable[str], hypotheses: Iterable[str]) -> float:
    refs, hyps = list(references), list(hypotheses)
    if len(refs) != len(hyps):
        raise ValueError("references and hypotheses must have equal length")
    denominator = sum(len(ref) for ref in refs)
    if denominator == 0:
        raise ValueError("CER is undefined when total reference length is zero")
    return sum(edit_distance(r, h) for r, h in zip(refs, hyps)) / denominator


def exact_match_accuracy(references: Iterable[str], hypotheses: Iterable[str]) -> float:
    refs, hyps = list(references), list(hypotheses)
    if len(refs) != len(hyps):
        raise ValueError("references and hypotheses must have equal length")
    if not refs:
        raise ValueError("cannot evaluate an empty sample")
    return sum(r == h for r, h in zip(refs, hyps)) / len(refs)
