# Vietnamese License Plate Recognition (ALPR)

A research-oriented, reproducible system for Vietnamese license-plate detection and recognition. The repository separates **detection**, **image-quality assessment**, **preprocessing**, **OCR**, **post-processing**, and **evaluation** so each component can be tested independently.

> **Research integrity:** this repository is an engineering and experimental framework. It does not contain a dataset or trained weights, and it makes no accuracy or state-of-the-art claim. Report performance only from a documented run on an authorized, held-out dataset.

## Research question

On a fixed Vietnamese plate-crop test set, do quality-aware preprocessing strategies improve exact plate recognition and character error rate compared with an unprocessed OCR baseline and fixed preprocessing, and what is their runtime cost?

The working contribution is a controlled, leakage-aware empirical study on Vietnamese plate data, implemented and evaluated within a complete ALPR pipeline. The project scope includes YOLO detection, cropping, quality assessment, preprocessing, OCR, post-processing, end-to-end evaluation, latency analysis and a reproducible demo. The OCR-only crop experiments isolate preprocessing effects; they do not replace full-system work. Do not claim that YOLO+OCR, CLAHE, or adaptive enhancement is new without a verified literature review.

## Pipeline

`Image → YOLO detector → plate crop → image quality assessment → preprocessing → OCR → text normalization → evaluation/export`

OCR-only experiments use ground-truth crops. End-to-end experiments start from source images; missed detections count as failures.

## Repository layout

```text
configs/                 # versioned experiment configuration
data/manifests/          # neutral CSV templates; no private data
docs/                    # architecture, dataset card, research protocol
models/                  # local checkpoints (git-ignored)
notebooks/               # exploratory and analysis notebooks
scripts/                 # data validation, splitting and experiments
src/alpr/                # installable Python package
tests/                   # fast unit tests
results/                 # generated, privacy-reviewed outputs
paper/                   # manuscript and bibliography
app/                     # optional Streamlit demo
```

## Quick start (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
pytest -q
```

For Command Prompt use `\.venv\Scripts\activate.bat`.

Install optional model and UI dependencies only when required:

```bash
pip install -e ".[vision,ocr,app]"
```

Training YOLO on CPU is likely to be slow. Use a GPU-enabled Colab/runtime for training, then download the trained checkpoint to `models/detection/` for local inference. Select a PyTorch/CUDA build compatible with the runtime.

## Run one-image inference

After installing the optional model dependencies and placing a compatible plate detector checkpoint at `models/detection/best.pt`:

```bash
alpr-predict --image path/to/vehicle.jpg --weights models/detection/best.pt --device cpu
```

The Streamlit demo is optional:

```bash
streamlit run app/streamlit_app.py
```

## Data protocol

1. Record dataset source, license/terms, citation requirements, collection conditions and privacy safeguards in `docs/DATASET_CARD.md`.
2. Build a manifest from the supplied CSV template.
3. Group repeated frames by vehicle/sequence and repeated plate identity where policy permits. Never use a unique row ID as the group.
4. Split by group, not by individual image. Keep the test split untouched until all thresholds and model choices are frozen.
5. Inspect cross-split overlap and near-duplicates. A plate hash can be used as a grouping key where storing readable identifiers is not appropriate; keep any salt private.

Example:

```bash
python scripts/split_manifest.py --input data/manifests/all_plates.csv --output-dir data/manifests/splits --train 0.8 --val 0.1 --seed 42
python scripts/validate_splits.py --train data/manifests/splits/train.csv --val data/manifests/splits/val.csv --test data/manifests/splits/test.csv
```

The splitter merges rows sharing a non-empty `group_id` or normalized `plate_text`. It fails closed when a row has no usable grouping key. It cannot identify visual near-duplicates without an additional image-hashing pass.

## OCR preprocessing ablation

Create a crop manifest with columns `image_path,ground_truth,group_id,condition,split`. Run:

```bash
python scripts/run_ocr_ablation.py --manifest data/manifests/license_plate_crops.csv --split test --output-dir results/experiments/ocr_ablation --methods original clahe gamma bilateral adaptive_threshold
```

The script uses the same OCR engine and test crops for every method. It reports preprocessing, OCR and total per-crop latency, plus exact-match accuracy and corpus CER. Calibrate adaptive thresholds on validation data only and freeze them before the final test run. Keep per-image predictions local; they may contain identifying plate strings.

## Detector training and evaluation

Prepare a YOLO dataset YAML with correct paths and class names:

```bash
python scripts/train_detector.py --data data/yolo/dataset.yaml --weights yolo11n.pt --epochs 50 --image-size 640 --batch 8 --device 0
python scripts/evaluate_detector.py --weights results/detection_training/baseline/weights/best.pt --data data/yolo/dataset.yaml --split test --device 0
```

Use `--device cpu` for CPU inference or a compatible GPU index for training. Keep the test split untouched during model selection.

## End-to-end evaluation

Prepare a CSV with columns `source_image,ground_truth,prediction,group_id,condition`. Use an empty prediction when the detector misses a plate. Then run:

```bash
python scripts/evaluate_e2e.py --input data/manifests/e2e_predictions.csv
```

Every eligible source image remains in the denominator; detector and OCR misses count as failures.

## Metrics

- Detection: precision, recall, mAP@0.5 and mAP@0.5:0.95 (with verified boxes).
- OCR: corpus character error rate (CER), exact-match plate accuracy on ground-truth crops.
- End-to-end: source-image exact-match accuracy; a missed detection is a failed image.
- Efficiency: mean/median/P95 latency and hardware details.
- Paired method comparison: group bootstrap by independent vehicle/sequence/plate unit.

Do not describe OCR-on-ground-truth-crops as end-to-end accuracy. Define the denominator for every metric.

## Privacy and licensing

License plates may be personal data depending on context and applicable law. Use data only under its license and lawful basis; restrict access, minimize retention and do not publish identifiable images/plate strings without authorization. Dataset manifests and per-image predictions are ignored by default.

## Development

- `main`: stable snapshots
- `develop`: integration branch
- `feature/<name>`: member work
- Use pull requests and require tests to pass.
- See [CONTRIBUTING.md](CONTRIBUTING.md).

## Research documentation

Start with:
1. [Architecture](docs/architecture.md)
2. [Dataset card](docs/DATASET_CARD.md)
3. [Research proposal](docs/research/proposal.md)
4. [Experimental protocol](docs/research/experimental_protocol.md)
5. [Ablation matrix](docs/research/ablation_matrix.md)
6. [Statistical analysis](docs/research/statistical_analysis.md)
7. [Reproducibility checklist](docs/research/reproducibility_checklist.md)
8. [Related work starting references](docs/research/literature_review.md)
9. [Paired comparison protocol](docs/research/paired_comparison.md)
10. [Solo full-scope research plan](docs/research/solo_research_plan.md)

The paper must distinguish published results from the project's own results. Leave result cells marked `[EXPERIMENT REQUIRED]` until a real run exists.


## Dataset intake tools

Use `scripts/inspect_dataset.py` to inventory a locally downloaded archive without printing image contents or plate text. Use `scripts/validate_manifest.py` to check crop paths, image readability, exact duplicates, optional bounding boxes and manifest split overlap. Its JSON report stores issue codes and aggregate counts, not raw plate strings or group identifiers. These tools do not prove that a dataset license permits redistribution.


## Paired OCR run comparison

Run E0 and E4 on the same test manifest, then compare their local prediction files using `scripts/compare_ocr_runs.py`. The comparator checks identical sample keys, matching ground truth and group IDs, then reports the paired exact-match difference with a group-bootstrap interval. See [paired comparison protocol](docs/research/paired_comparison.md). Keep per-image prediction files local.
