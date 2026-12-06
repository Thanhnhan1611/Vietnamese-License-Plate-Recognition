"""Command-line entry point for one-image ALPR inference."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from alpr.pipeline import ALPRPipeline, read_image


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True, type=Path)
    parser.add_argument("--weights", type=Path, default=Path("models/detection/best.pt"))
    parser.add_argument("--preprocessing", default="adaptive")
    parser.add_argument("--confidence", type=float, default=0.25)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--gpu-ocr", action="store_true")
    args = parser.parse_args()

    image = read_image(args.image)
    pipeline = ALPRPipeline(
        args.weights,
        preprocessing_method=args.preprocessing,
        confidence=args.confidence,
        gpu=args.gpu_ocr,
        device=args.device,
    )
    print(json.dumps(pipeline.predict(image), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
