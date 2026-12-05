"""CLI for paired comparison of two OCR ablation prediction CSV files."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from alpr.comparison import compare_prediction_rows, read_prediction_csv


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("results/metrics/paired_comparison.json"))
    parser.add_argument("--resamples", type=int, default=2000)
    parser.add_argument("--confidence", type=float, default=0.95)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    result = compare_prediction_rows(
        read_prediction_csv(args.baseline),
        read_prediction_csv(args.candidate),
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
