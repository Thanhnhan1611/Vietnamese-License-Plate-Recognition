# Solo Research Plan

This project is conducted by one researcher. The technical and research scope is unchanged: the goal remains a complete Vietnamese automatic license plate recognition (ALPR) study and working pipeline, not an OCR-only mini-project. Work is organized sequentially so that each stage produces verifiable artifacts for the next.

## Full project scope

The project includes all of the following workstreams:

1. Dataset acquisition, provenance and license review, archive inspection, annotation validation, privacy safeguards and leakage-resistant splitting.
2. License-plate detection: dataset conversion, YOLO training/model selection, detection metrics and error analysis.
3. Plate localization and crop handling: coordinate validation, crop generation, geometric/quality checks and failure logging.
4. Image-quality assessment and preprocessing: original image baseline, fixed transforms, quality-aware adaptive selection and validation-only threshold calibration.
5. OCR and post-processing: baseline recognition, controlled OCR ablations, normalization, optional format-aware correction and analysis of false corrections.
6. Complete end-to-end ALPR: source image → detection → crop → quality assessment → preprocessing → OCR → post-processing.
7. Evaluation: detection metrics, OCR-only metrics on ground-truth crops, end-to-end metrics on source images, per-condition analysis, latency and paired uncertainty estimates.
8. Reproducible demo/application, documentation, research paper and release preparation.

The OCR-only track is used to isolate preprocessing effects; it does not replace detector training or the end-to-end system evaluation.

## Sequential milestones

| Milestone | Work | Main artifacts | Exit criteria |
|---|---|---|---|
| M0 — Research setup | Confirm dataset source/terms/citations; establish environment, repository and experiment log | Dataset card, environment record, research log | Data access and research-use conditions documented |
| M1 — Dataset audit | Inventory archive, inspect real annotation schema, validate images/labels, inspect duplicates and groups | Inventory, schema note, validation report, issue log | No assumed schema; critical data issues documented and handled |
| M2 — Data protocol | Build dataset adapter/manifests; identify independent vehicle/sequence/plate groups; create train/validation/test partitions | Versioned manifests, split report, manifest hashes | No known group leakage; test set frozen |
| M3 — Detection baseline | Convert verified annotations; train/select YOLO detector using train/validation; evaluate once on test | Dataset YAML, training config, checkpoint, detector metrics | Model and evaluation are reproducible; missed/incorrect boxes analyzed |
| M4 — OCR baseline | Prepare ground-truth plate crops; select and freeze OCR engine/settings; establish original-crop baseline | Crop manifest, baseline predictions, CER/exact-match report | Same verified crop set and OCR configuration are available for comparisons |
| M5 — Preprocessing experiments | Run fixed methods and quality-aware adaptive method; tune selector only on validation; measure quality groups and latency | Experiment configs, predictions, aggregate summaries, paired comparison | Controlled comparisons use identical test samples and frozen settings |
| M6 — Recognition refinement | Evaluate normalization and format-aware post-processing separately; measure both gains and false corrections | Raw/corrected outputs, error taxonomy, comparison report | Raw OCR results remain available; correction effects are independently reported |
| M7 — End-to-end integration | Connect detector, cropper, quality assessment, preprocessing, OCR and post-processing | Integrated pipeline, source-image predictions, failure log | Every eligible source image stays in denominator; detector misses count as failures |
| M8 — System evaluation | Evaluate detection, OCR-only and end-to-end tracks; analyze conditions, confidence intervals and latency | Final metric tables, plots, statistical analysis, hardware/runtime record | Every reported number is traceable to a saved run and manifest |
| M9 — Demo and paper | Package demo, document setup/limitations, complete manuscript, audit citations and artifacts | Demo, paper PDF/source, bibliography, reproducibility bundle | Another person can follow the documented steps; no unsupported claims or private data published |

## Work management for one researcher

- Keep one active milestone at a time. It is acceptable to prepare later-stage documentation, but do not report dependent work as complete before its prerequisites pass.
- Use small commits and focused branches when useful; run tests before updating the research branch.
- Maintain a single experiment log containing: date, purpose, command, commit SHA, manifest hash, config, checkpoint hash, environment/hardware, output paths and interpretation.
- Keep the raw dataset, readable plate strings, per-image predictions, credentials and model checkpoints out of public Git unless a specific artifact is explicitly cleared for publication.
- Record blockers and decisions in the log rather than silently changing the protocol.
- Use a GPU runtime for detector training when local hardware is insufficient; keep data manifests and code versions consistent between local and cloud environments.
- Reserve the held-out test set for final evaluation. Any threshold, model, or hyperparameter selection must use training/validation data only.

## Research questions and evaluation tracks

The primary methodological question remains whether quality-aware preprocessing improves Vietnamese plate recognition under different image conditions, and what runtime cost it adds. That question is evaluated within the complete ALPR project:

- **Detection track:** plate localization quality and failure modes.
- **OCR-only track:** controlled preprocessing comparisons on ground-truth crops, isolating recognition from detector errors.
- **End-to-end track:** complete source-image recognition, with missed detections counted as failures.
- **System track:** runtime, robustness by image condition and practical demo behavior.

These tracks answer different questions and their metrics must not be presented as interchangeable.

## Definition of Done

The overall project is complete only when:
- the dataset source, terms, citations and annotation schema are verified;
- data splits are group-aware and the test manifest is frozen;
- a trained plate detector has documented test evaluation;
- OCR baselines and preprocessing comparisons are run on the same verified crop set;
- post-processing is evaluated separately from raw OCR;
- the integrated system is evaluated end-to-end on source images;
- accuracy, CER, detection metrics, latency and uncertainty are reported with explicit denominators and sample counts;
- the demo, paper and reproducibility records match the actual implementation and experiments.

Do not fill result tables with estimated or literature-derived values. Literature results are context, not this project's measurements.
