# Ablation Matrix

| ID | Crop source | Preprocessing | OCR | Post-processing | Evaluation track |
|---|---|---|---|---|---|
| E0 | Ground-truth crop | Original | Frozen baseline | None | OCR-only |
| E1 | Same crop set | CLAHE | Same OCR | None | OCR-only |
| E2 | Same crop set | Gamma | Same OCR | None | OCR-only |
| E3 | Same crop set | Bilateral denoising | Same OCR | None | OCR-only |
| E4 | Same crop set | Quality-aware selector | Same OCR | None | OCR-only |
| E5 | Same crop set | Same as E4 | Same OCR | Format-aware correction | OCR-only |
| E6 | Source image | Full configured pipeline | Frozen OCR | Report raw/corrected separately | End-to-end |

## Controls

- Freeze the test manifest before experiments.
- Tune thresholds on validation only.
- Keep OCR weights and settings identical in E0-E4.
- Report the number of source images, ground-truth crops, failed reads and exclusions.
- A detector miss counts as an end-to-end failure.
- Do not pool metrics across quality groups without reporting group sample counts.
