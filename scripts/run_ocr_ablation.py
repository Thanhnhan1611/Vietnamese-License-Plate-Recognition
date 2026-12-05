"""Run controlled OCR-only preprocessing ablations on a labeled crop manifest."""
from __future__ import annotations

import argparse
import csv
import json
import time
from pathlib import Path

import cv2

from alpr.metrics import corpus_cer, exact_match_accuracy, normalize_plate
from alpr.ocr import EasyOcrReader
from alpr.preprocessing import preprocess


def percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    if not ordered:
        raise ValueError("cannot calculate percentile of empty values")
    index = round((len(ordered) - 1) * q)
    return ordered[index]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--split", default="test")
    parser.add_argument("--image-root", type=Path, default=Path("."))
    parser.add_argument("--output-dir", type=Path, default=Path("results/experiments/ocr_ablation"))
    parser.add_argument("--methods", nargs="+",
                        default=["original", "clahe", "gamma", "bilateral", "adaptive_threshold"])
    parser.add_argument("--gpu", action="store_true")
    args = parser.parse_args()

    with args.manifest.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows or not {"image_path", "ground_truth"}.issubset(rows[0]):
        raise ValueError("Manifest requires image_path and ground_truth columns")
    if "split" in rows[0]:
        rows = [row for row in rows if row.get("split") == args.split]
    if not rows:
        raise ValueError(f"No rows found for split={args.split!r}")

    # The same OCR instance and same crop list are used for all methods.
    reader = EasyOcrReader(gpu=args.gpu)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    predictions: list[dict[str, str | float | int]] = []
    summary: dict[str, dict[str, float | int]] = {}

    for method in args.methods:
        references: list[str] = []
        hypotheses: list[str] = []
        total_elapsed: list[float] = []
        ocr_elapsed: list[float] = []
        preprocessing_elapsed: list[float] = []
        for row in rows:
            image_path = args.image_root / row["image_path"]
            image = cv2.imread(str(image_path))
            if image is None:
                raise FileNotFoundError(f"Could not read image: {image_path}")

            total_started = time.perf_counter()
            preprocessing_started = time.perf_counter()
            transformed = preprocess(image, method)
            preprocessing_seconds = time.perf_counter() - preprocessing_started
            ocr_started = time.perf_counter()
            prediction = normalize_plate(reader.read_text(transformed))
            ocr_seconds = time.perf_counter() - ocr_started
            total_seconds = time.perf_counter() - total_started

            reference = normalize_plate(row["ground_truth"])
            references.append(reference)
            hypotheses.append(prediction)
            total_elapsed.append(total_seconds)
            ocr_elapsed.append(ocr_seconds)
            preprocessing_elapsed.append(preprocessing_seconds)
            predictions.append({
                "image_path": row["image_path"],
                "method": method,
                "ground_truth": reference,
                "prediction": prediction,
                "exact_match": int(reference == prediction),
                "preprocessing_latency_seconds": preprocessing_seconds,
                "ocr_latency_seconds": ocr_seconds,
                "total_latency_seconds": total_seconds,
            })

        summary[method] = {
            "n": len(references),
            "exact_match_accuracy": exact_match_accuracy(references, hypotheses),
            "corpus_cer": corpus_cer(references, hypotheses),
            "mean_preprocessing_latency_seconds": sum(preprocessing_elapsed) / len(preprocessing_elapsed),
            "mean_ocr_latency_seconds": sum(ocr_elapsed) / len(ocr_elapsed),
            "mean_total_latency_seconds": sum(total_elapsed) / len(total_elapsed),
            "p50_total_latency_seconds": percentile(total_elapsed, 0.50),
            "p95_total_latency_seconds": percentile(total_elapsed, 0.95),
        }

    pred_path = args.output_dir / "predictions.csv"
    with pred_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(predictions[0]))
        writer.writeheader()
        writer.writerows(predictions)
    summary_path = args.output_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"Predictions: {pred_path}")
    print(f"Summary: {summary_path}")


if __name__ == "__main__":
    main()
