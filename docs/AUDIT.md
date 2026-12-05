# Phase 0 audit — 2026-12-05

Branch audited: `research/bootstrap`.
`main` only contains a one-line README. Active work is on `research/bootstrap`.

Unit tests after `pip install -e ".[dev]"`: **27 passed** (22 existing + 5 new format checks). No detector or OCR weights were loaded. No accuracy numbers exist and none are claimed.

| Component | Status | Problem | Proposed improvement | Priority |
|---|---|---|---|---|
| Package layout `src/alpr` | Working | Flat modules, not the nested packages in the target tree. Tests import the flat API. | Keep the flat package until a migration is reviewed. Do not rename mid-flight. | Low |
| Preprocessing | Partially working | Has original, grayscale, CLAHE, gamma, bilateral, unsharp, adaptive threshold. Missing Gaussian, median, NLM, Otsu. Gamma assumes uint8 via LUT. | Add missing methods as separate functions with tests. Document uint8 requirement. | Medium |
| Quality assessment | Partially working | Brightness, contrast, Laplacian sharpness only. Adaptive rule is brightness then contrast. Blur is not used to choose a method (intentional). No noise estimate. | Keep the rule-based baseline. Add noise estimate only with a frozen definition and a test. | Medium |
| Detector | Partially working | `YoloPlateDetector` is a real Ultralytics adapter with confidence checks and missing-weight errors. Not runnable here: no weights, `ultralytics` not installed. | Do not fake detections. | High (blocked on weights) |
| OCR | Partially working | EasyOCR adapter loads once per instance and returns text + confidence. No second engine. Not installed in the unit-test extra. | Survey a second engine later on the same crop manifest. Do not declare a winner. | High (blocked on data) |
| Text normalization | Working | `normalize_plate` strips separators. Suitable as a comparison key, not as a corrected plate. | Keep it. Do not silently fix characters inside it. | — |
| Vietnamese format check | Added on this branch | Previously there was no valid / invalid / uncertain classification. | `alpr.postprocessing.check_plate`. Suggestions are never written back as the prediction. | High |
| Pipeline | Partially working | Wires detector, crop, adaptive preprocess, OCR, normalize, and now format status. Still requires local weights. | Keep optional heavy deps out of the default install. | Medium |
| Data split / leakage | Working | Group split fails closed without a group key. Same plate cannot cross splits. Does not detect near-duplicate images. | Add an optional image-hash pass when real images exist. | High (when data arrives) |
| Metrics | Working | CER, exact match, e2e miss-as-failure, group bootstrap. Detection mAP is delegated to Ultralytics, not reimplemented. | Record Ultralytics outputs in the experiment log. | Medium |
| Experiment runner | Partially working | OCR ablation script exists and is unit-tested with a fake reader. No real run. | First real run only after an authorized crop manifest. | High (blocked on data) |
| Streamlit demo | Partially working | Uploads an image and calls the real pipeline. Errors if weights are missing. Does not draw boxes or show the crop. | Extend the UI without inventing confidences. | Medium |
| Tests / CI | Working | 27 unit tests locally. GitHub Actions workflow is present but was not re-run from this audit. | Keep tests free of EasyOCR and Ultralytics. | — |
| Research docs | Partially working | Proposal, protocol, split policy, dataset card template, task board, bibliography stub. Literature review is not a surveyed review. | Do not claim novelty. Fill citations only from sources that were opened. | High |
| Dataset / weights | Missing | By design. Templates only. | Record license and keep identifying images off the public repo. | Blocker for Gates 2–4 |

## Assumptions

- Civilian car/motorbike patterns in `postprocessing.py` are a starting scope, not a legal specification of every Vietnamese plate.
- Diplomatic, military, and temporary plates stay `uncertain` on purpose.
- This change does not delete the other contributor's modules.
