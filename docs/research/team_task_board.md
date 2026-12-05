# Team Research Task Board

This board is the working backlog for the three-person team. Tasks marked **Blocked** require the authorized dataset archive and verified annotation schema. A file existing in the repository is not sufficient evidence that a task is complete.

## Current phase: Dataset intake and baseline readiness

| ID | Owner | Priority | Task | Deliverable | Acceptance criteria | Status |
|---|---|---|---|---|---|---|
| DATA-01 | TV2 | P0 | Download candidate VNLP archive and recheck source terms | Local archive + completed Dataset Card | Source and access terms recorded; required citations noted; archive not committed | Blocked |
| DATA-02 | TV2 | P0 | Inventory archive and inspect annotation schema | inventory.json + schema note | Image count, formats, folder layout, annotation type and coordinate convention verified from files | Ready |
| DATA-03 | TV2 | P0 | Validate image integrity and annotations | validation report + issue log | Corrupt images, missing labels, invalid boxes and exact duplicates identified | Ready |
| DATA-04 | TV2 + TV1 | P0 | Establish vehicle/sequence/plate grouping and leakage-safe split | train/val/test manifests | No known group or plate identity crosses splits; test manifest frozen | Blocked |
| DET-01 | TV1 | P1 | Confirm full-scene detection data and convert labels to YOLO | dataset.yaml + YOLO labels | Conversion checked visually on sampled images; boxes are in correct coordinate format | Blocked |
| DET-02 | TV1 | P1 | Train detection baseline on GPU runtime | best.pt + run log | Training config, commit, dataset manifest hash and validation results recorded | Blocked |
| OCR-01 | TV3 | P1 | Prepare verified ground-truth plate-crop manifest | crop manifest | Image/transcription pairing reviewed; group_id populated; held-out split frozen | Blocked |
| OCR-02 | TV3 | P1 | Run OCR baseline and fixed preprocessing comparisons | E0–E3 predictions + summary | Same crops and OCR configuration for all methods; CER and exact match generated from saved predictions | Blocked |
| OCR-03 | TV3 + TV1 | P1 | Run adaptive preprocessing and paired group-bootstrap comparison | E4 summary + paired comparison | Thresholds tuned on validation only; exact same test sample keys and group IDs compared | Blocked |
| SYS-01 | TV1 | P2 | Run full source-image pipeline and end-to-end evaluation | source-image prediction manifest | Detector misses remain in denominator; end-to-end exact match and CER reported | Blocked |
| PAPER-01 | All | P2 | Update manuscript with verified methods and results | manuscript revision | Every reported metric traces to saved result artifacts; limitations and dataset citation included | Blocked |

## Role ownership

### TV1 — Lead / Detection / Integration
- Own architecture and detector experiment.
- Review dataset conversion and coordinate conventions.
- Maintain branches and PR review.
- Integrate detector, cropper, preprocessing and OCR.
- Verify end-to-end denominator and reported metrics.

### TV2 — Dataset / Image Processing
- Own source provenance, terms, inventory and annotation validation.
- Establish grouping keys and split protocol.
- Own data condition labels and their annotation policy.
- Review preprocessing output and per-condition sample counts.

### TV3 — OCR / Evaluation
- Own OCR engine setup and recognition baseline.
- Run fixed and adaptive OCR ablations on the same frozen test crops.
- Own CER, exact-match, latency, paired comparison and error analysis.
- Keep per-image predictions local and publish only approved aggregates.

## Daily review

At the end of each work session, update task status and attach evidence:
- command used;
- commit SHA;
- output artifact path;
- test/run result;
- unresolved issue.

Use **Blocked** only when a prerequisite is genuinely unavailable. Do not mark a task Done until the acceptance criteria pass.
