# First Experiment Runbook

## Before running

- [ ] Confirm the dataset's research-use license and citation requirements.
- [ ] Complete `docs/DATASET_CARD.md`.
- [ ] Download the candidate dataset only after reviewing current access terms and citation requirements.\n- [ ] Inventory the archive with `scripts/inspect_dataset.py`.\n- [ ] Prepare an authorized crop manifest with `image_path,ground_truth,group_id,condition,split`.\n- [ ] Validate the manifest and source images with `scripts/validate_manifest.py`.
- [ ] Verify annotation quality and group identifiers.
- [ ] Generate splits with `scripts/split_manifest.py`.
- [ ] Check split overlap with `scripts/validate_splits.py`.
- [ ] Freeze and hash the test manifest.

## OCR-only baseline and ablation

Install optional OCR dependencies:

```bash
pip install -e ".[ocr]"
```

Run the same crop manifest for all methods:

```bash
python scripts/run_ocr_ablation.py --manifest data/manifests/license_plate_crops.csv --split test --methods original clahe gamma bilateral adaptive
```

Inspect `summary.json` for aggregate exact-match accuracy, corpus CER and timing. Inspect `predictions.csv` locally for per-sample failures; do not commit it if it contains plate strings.

## Paired comparison

Use the same independent group identifiers used during splitting. Compare candidate methods on paired samples and report group-bootstrap confidence intervals. Interpret intervals alongside sample counts and runtime, not in isolation.

## Detector and end-to-end track

1. Prepare YOLO train/validation/test folders and a dataset YAML.
2. Train only on train and select checkpoints using validation.
3. Evaluate the frozen checkpoint on test.
4. Run each source image through the complete pipeline.
5. Include every eligible source image in the end-to-end manifest. Leave prediction blank for misses.
6. Run `scripts/evaluate_e2e.py`.

## Reporting

Record commit, data manifest hash, checkpoint hash, versions, configuration, hardware, commands, sample counts, failures and all metrics in the experiment log. Do not write result claims into the manuscript until the metrics can be regenerated from saved artifacts.


## Paired comparison

After running E0 and E4 on the same test manifest, use the paired comparator. Example:

    python scripts/compare_ocr_runs.py --baseline results/experiments/E0/predictions.csv --candidate results/experiments/E4/predictions.csv --output results/metrics/E0_vs_E4.json

The script checks matching samples, ground truth and group IDs, then reports the paired exact-match difference with a group-bootstrap interval. Ensure group IDs represent independent vehicles/sequences/plate identities, not per-image row IDs.
