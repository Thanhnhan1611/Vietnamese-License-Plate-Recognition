# Paired OCR Run Comparison

Run the same OCR crop manifest, OCR engine, and test split with each preprocessing method. The ablation script writes one local predictions CSV per run. Keep these prediction files private because they contain ground-truth and predicted plate strings.

Compare two outputs:

    python scripts/compare_ocr_runs.py --baseline results/experiments/E0/predictions.csv --candidate results/experiments/E4/predictions.csv --output results/metrics/E0_vs_E4.json

The comparator:
- requires identical image-path keys in both files;
- checks that normalized ground-truth strings and group IDs match;
- computes paired exact-match accuracy difference;
- bootstraps whole group IDs with replacement, retaining all samples within each sampled group;
- saves the observed difference and confidence interval.

The group ID must represent an independent sampling unit such as a vehicle, recording sequence or stable plate-identity hash. The interval is not meaningful if group IDs are arbitrary row IDs or if the number of independent groups is very small. Report sample and group counts, method settings, manifest hash and timing protocol alongside the result.
