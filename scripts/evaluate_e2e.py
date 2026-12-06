"""Evaluate predictions for every source image; detector misses count as errors."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from alpr.evaluation import end_to_end_exact_match_accuracy
from alpr.metrics import corpus_cer, normalize_plate


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True,
                        help="CSV with source_image,ground_truth,prediction columns")
    parser.add_argument("--output", type=Path, default=Path("results/metrics/e2e_summary.json"))
    args = parser.parse_args()

    with args.input.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    required = {"source_image", "ground_truth", "prediction"}
    if not rows or not required.issubset(rows[0]):
        raise ValueError(f"CSV must contain: {', '.join(sorted(required))}")

    references = [normalize_plate(row["ground_truth"]) for row in rows]
    predictions = [normalize_plate(row["prediction"]) for row in rows]
    summary = {
        "n_source_images": len(rows),
        "detector_or_ocr_misses": sum(not prediction for prediction in predictions),
        "end_to_end_exact_match_accuracy": end_to_end_exact_match_accuracy(
            references, predictions
        ),
        "corpus_cer": corpus_cer(references, predictions),
        "evaluation_unit": "source_image",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
