"""Evaluate a trained YOLO detector on a named dataset split."""
from __future__ import annotations

import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--split", choices=["val", "test"], default="test")
    parser.add_argument("--image-size", type=int, default=640)
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()

    for path in (args.weights, args.data):
        if not path.is_file():
            raise FileNotFoundError(f"Required file not found: {path}")
    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise SystemExit("Install detector dependencies: pip install -e '.[vision]'") from exc

    model = YOLO(str(args.weights))
    metrics = model.val(
        data=str(args.data),
        split=args.split,
        imgsz=args.image_size,
        device=args.device,
        plots=True,
    )
    print("Detection metrics")
    for name in ("box.map", "box.map50", "box.map75", "box.mp", "box.mr"):
        value = getattr(metrics, name, None)
        if value is not None:
            print(f"{name}: {float(value):.6f}")


if __name__ == "__main__":
    main()
