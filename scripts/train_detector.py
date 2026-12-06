"""Train/fine-tune a YOLO plate detector on a verified dataset YAML."""
from __future__ import annotations

import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--weights", default="yolo11n.pt")
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--image-size", type=int, default=640)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--project", type=Path, default=Path("results/detection_training"))
    parser.add_argument("--name", default="baseline")
    args = parser.parse_args()

    if not args.data.is_file():
        raise FileNotFoundError(f"Dataset YAML not found: {args.data}")
    if args.epochs <= 0 or args.image_size <= 0 or args.batch <= 0:
        raise ValueError("epochs, image-size and batch must be positive")
    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise SystemExit("Install detector dependencies: pip install -e '.[vision]'") from exc

    model = YOLO(args.weights)
    model.train(
        data=str(args.data),
        epochs=args.epochs,
        imgsz=args.image_size,
        batch=args.batch,
        device=args.device,
        seed=args.seed,
        deterministic=True,
        project=str(args.project),
        name=args.name,
    )


if __name__ == "__main__":
    main()
