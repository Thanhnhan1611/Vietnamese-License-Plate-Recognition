"""Run controlled OCR-only preprocessing ablations on a labeled crop manifest."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import time
from collections import defaultdict
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import cv2
import numpy as np

from alpr.metrics import corpus_cer, exact_match_accuracy, normalize_plate
from alpr.ocr import EasyOcrReader
from alpr.preprocessing import preprocess
from alpr.quality import QualityStats, adaptive_preprocess


def percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    if not ordered:
        raise ValueError("cannot calculate percentile of empty values")
    index = round((len(ordered) - 1) * q)
    return ordered[index]


def package_version(name: str) -> str:
    try:
        return version(name)
    except PackageNotFoundError:
        return "not-installed"


def preprocess_for_method(
    image: np.ndarray,
    method: str,
    low_brightness: float = 75.0,
    low_contrast: float = 28.0,
) -> tuple[np.ndarray, str, QualityStats | None]:
    """Apply a fixed transform or the configured adaptive selector."""
    if method == "adaptive":
        return adaptive_preprocess(
            image,
            low_brightness=low_brightness,
            low_contrast=low_contrast,
        )
    return preprocess(image, method), method, None


def metric_summary(references: list[str], hypotheses: list[str], elapsed: list[float]) -> dict:
    return {
        "n": len(references),
        "exact_match_accuracy": exact_match_accuracy(references, hypotheses),
        "corpus_cer": corpus_cer(references, hypotheses),
        "mean_total_latency_seconds": sum(elapsed) / len(elapsed),
        "p50_total_latency_seconds": percentile(elapsed, 0.50),
        "p95_total_latency_seconds": percentile(elapsed, 0.95),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--split", default="test")
    parser.add_argument("--image-root", type=Path, default=Path("."))
    parser.add_argument("--output-dir", type=Path, default=Path("results/experiments/ocr_ablation"))
    parser.add_argument(
        "--methods",
        nargs="+",
        default=["original", "clahe", "gamma", "bilateral", "adaptive"],
    )
    parser.add_argument("--gpu", action="store_true")
    parser.add_argument("--low-brightness", type=float, default=75.0)
    parser.add_argument("--low-contrast", type=float, default=28.0)
    args = parser.parse_args()

    with args.manifest.open("r", encoding="utf-8-sig", newline="") as handle:
        reader_csv = csv.DictReader(handle)
        if not reader_csv.fieldnames or not {"image_path", "ground_truth"}.issubset(reader_csv.fieldnames):
            raise ValueError("Manifest requires image_path and ground_truth columns")
        fieldnames = reader_csv.fieldnames
        rows = list(reader_csv)
    if "split" in fieldnames:
        rows = [row for row in rows if row.get("split") == args.split]
    if not rows:
        raise ValueError(f"No rows found for split={args.split!r}")

    supported = {
        "original", "grayscale", "clahe", "gamma", "bilateral",
        "sharpen", "adaptive_threshold", "adaptive",
    }
    unknown = sorted(set(args.methods) - supported)
    if unknown:
        raise ValueError(f"Unsupported methods: {unknown}. Choose from {sorted(supported)}")
    if args.low_brightness < 0 or args.low_contrast < 0:
        raise ValueError("Adaptive thresholds must be non-negative")

    # One OCR instance and identical test crops are reused across all methods.
    ocr_reader = EasyOcrReader(gpu=args.gpu)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    predictions: list[dict[str, str | float | int]] = []
    summary: dict[str, dict] = {}

    for method in args.methods:
        references: list[str] = []
        hypotheses: list[str] = []
        total_elapsed: list[float] = []
        preprocessing_elapsed: list[float] = []
        ocr_elapsed: list[float] = []
        by_condition: dict[str, dict[str, list]] = defaultdict(
            lambda: {"references": [], "hypotheses": [], "latency": []}
        )

        for row in rows:
            image_path = args.image_root / row["image_path"]
            image = cv2.imread(str(image_path))
            if image is None:
                raise FileNotFoundError(f"Could not read image: {image_path}")

            total_started = time.perf_counter()
            preprocessing_started = time.perf_counter()
            transformed, selected_method, quality = preprocess_for_method(
                image,
                method,
                low_brightness=args.low_brightness,
                low_contrast=args.low_contrast,
            )
            preprocessing_seconds = time.perf_counter() - preprocessing_started

            ocr_started = time.perf_counter()
            prediction = normalize_plate(ocr_reader.read_text(transformed))
            ocr_seconds = time.perf_counter() - ocr_started
            total_seconds = time.perf_counter() - total_started

            reference = normalize_plate(row["ground_truth"])
            condition = (row.get("condition") or "unspecified").strip() or "unspecified"
            quality_values = quality.to_dict() if quality is not None else {}
            references.append(reference)
            hypotheses.append(prediction)
            total_elapsed.append(total_seconds)
            preprocessing_elapsed.append(preprocessing_seconds)
            ocr_elapsed.append(ocr_seconds)
            by_condition[condition]["references"].append(reference)
            by_condition[condition]["hypotheses"].append(prediction)
            by_condition[condition]["latency"].append(total_seconds)

            # Per-image values are local research artifacts; do not commit them publicly.
            predictions.append({
                "image_path": row["image_path"],
                "group_id": row.get("group_id", ""),
                "condition": condition,
                "method": method,
                "selected_method": selected_method,
                "ground_truth": reference,
                "prediction": prediction,
                "exact_match": int(reference == prediction),
                "brightness": quality_values.get("brightness", ""),
                "contrast": quality_values.get("contrast", ""),
                "sharpness": quality_values.get("sharpness", ""),
                "preprocessing_latency_seconds": preprocessing_seconds,
                "ocr_latency_seconds": ocr_seconds,
                "total_latency_seconds": total_seconds,
            })

        method_summary = metric_summary(references, hypotheses, total_elapsed)
        method_summary.update({
            "mean_preprocessing_latency_seconds": sum(preprocessing_elapsed) / len(preprocessing_elapsed),
            "mean_ocr_latency_seconds": sum(ocr_elapsed) / len(ocr_elapsed),
        })
        method_summary["by_condition"] = {
            condition: metric_summary(
                values["references"], values["hypotheses"], values["latency"]
            )
            for condition, values in sorted(by_condition.items())
        }
        summary[method] = method_summary

    predictions_path = args.output_dir / "predictions.csv"
    with predictions_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(predictions[0]))
        writer.writeheader()
        writer.writerows(predictions)

    manifest_hash = hashlib.sha256(args.manifest.read_bytes()).hexdigest()
    metadata = {
        "manifest_sha256": manifest_hash,
        "manifest_path_name": args.manifest.name,
        "split": args.split,
        "n_samples": len(rows),
        "methods": args.methods,
        "ocr_engine": "EasyOCR",
        "gpu_requested": args.gpu,
        "adaptive_thresholds": {
            "low_brightness": args.low_brightness,
            "low_contrast": args.low_contrast,
        },
        "environment": {
            "python": platform.python_version(),
            "opencv": cv2.__version__,
            "easyocr": package_version("easyocr"),
        },
        "note": "Timing excludes image file I/O and model initialization. Run on the same hardware and report this protocol.",
    }
    (args.output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    (args.output_dir / "run_metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    print(f"Predictions: {predictions_path}")
    print(f"Summary: {args.output_dir / 'summary.json'}")
    print(f"Metadata: {args.output_dir / 'run_metadata.json'}")


if __name__ == "__main__":
    main()
