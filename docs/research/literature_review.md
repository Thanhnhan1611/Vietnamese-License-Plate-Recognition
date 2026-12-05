# Related Work — Verified Starting References

This is a small verified starting bibliography, not a complete systematic review. Expand it with recent ALPR, scene-text recognition, low-light enhancement, image-quality assessment and dataset-leakage studies before claiming a research gap.

## Vietnamese ALPR and VNLP

### Trinh, Pham and Hoang (2022)
“Layout-invariant license plate detection and recognition.” 2022 International Conference on Multimedia Analysis and Pattern Recognition (MAPR), pp. 1–6. DOI: https://doi.org/10.1109/MAPR56351.2022.9924802.

The official VNLP dataset README asks users to cite this work when using the dataset. The paper is directly relevant to Vietnamese plate layouts and the dataset provenance.

### Pham (2023)
“Effective deep neural networks for license plate detection and recognition.” The Visual Computer, 39(3), 927–941. DOI: https://doi.org/10.1007/s00371-021-02375-0.

The official VNLP README also requests this citation. Treat the authors' reported metrics as prior-work results on their own evaluation setup, not directly comparable results for this project.

## Dataset source

### VNLP — fict-labs/VNLP
Official repository: https://github.com/fict-labs/VNLP

The README describes approximately 37,300 annotated Vietnamese license-plate images, with one-row and two-row subsets, bounding-box annotations and plate-character labels. The README links to a Google Drive archive. This repository must independently inspect the downloaded archive and licensing/terms before use.

## How to extend this review

For every additional paper, record:
- full bibliographic metadata and DOI/official URL;
- country/plate format and dataset provenance;
- detection and recognition architectures;
- whether OCR is evaluated on ground-truth crops or detector outputs;
- train/validation/test split unit and leakage controls;
- metrics and denominators;
- image conditions and subgroup sample sizes;
- runtime hardware and timing protocol;
- limitations and relevance to the present research question.

Do not call the proposed preprocessing study novel until this review has been expanded and compared against the most relevant prior work.
