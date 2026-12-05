"""Vietnamese plate text normalization and structure checks.

Rules here are heuristics for a declared dataset scope. They are not ground
truth, and they never rewrite characters automatically.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from alpr.metrics import normalize_plate

# Canonical strings have separators removed and letters uppercased.
# These cover common civilian car and motorbike layouts only.
_KNOWN_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("car_1letter_5digit", re.compile(r"^\d{2}[A-Z]\d{5}$")),
    ("car_2letter_5digit", re.compile(r"^\d{2}[A-Z]{2}\d{5}$")),
    ("car_1letter_4digit", re.compile(r"^\d{2}[A-Z]\d{4}$")),
    ("moto_letter_digit_5", re.compile(r"^\d{2}[A-Z]\d\d{5}$")),
    ("moto_letter_digit_4", re.compile(r"^\d{2}[A-Z]\d\d{4}$")),
)

# Single-character confusions that may be *suggested*, never applied.
_CONFUSIONS = {"O": "0", "0": "O", "I": "1", "1": "I", "S": "5", "5": "S", "B": "8", "8": "B"}


@dataclass(frozen=True)
class PlateCheck:
    raw_text: str
    canonical: str
    status: str  # valid | invalid | uncertain
    pattern: str | None
    suggestions: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "raw_text": self.raw_text,
            "canonical": self.canonical,
            "status": self.status,
            "pattern": self.pattern,
            "suggestions": list(self.suggestions),
        }


def match_pattern(canonical: str) -> str | None:
    for name, pattern in _KNOWN_PATTERNS:
        if pattern.fullmatch(canonical):
            return name
    return None


def _suggestions(canonical: str) -> tuple[str, ...]:
    """One-edit confusion candidates that would match a known pattern."""
    found: list[str] = []
    for index, char in enumerate(canonical):
        if char not in _CONFUSIONS:
            continue
        candidate = canonical[:index] + _CONFUSIONS[char] + canonical[index + 1 :]
        if match_pattern(candidate) and candidate not in found:
            found.append(candidate)
    return tuple(found)


def check_plate(raw_text: str) -> PlateCheck:
    """Classify a raw OCR string without modifying it into a 'corrected' plate.

    valid: canonical form matches a documented civilian pattern.
    invalid: empty, or too short/long to be a civilian plate in scope.
    uncertain: plausible length but no documented pattern (diplomatic, military,
    temporary, or an OCR string that should stay unresolved).
    """
    canonical = normalize_plate(raw_text)
    if not canonical or not (6 <= len(canonical) <= 9):
        return PlateCheck(raw_text, canonical, "invalid", None, ())
    pattern = match_pattern(canonical)
    if pattern:
        return PlateCheck(raw_text, canonical, "valid", pattern, ())
    return PlateCheck(raw_text, canonical, "uncertain", None, _suggestions(canonical))
