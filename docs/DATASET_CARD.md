# Dataset Card — VNLP (candidate primary dataset)

**Status:** candidate selected for an initial audit; not yet downloaded or independently validated by this project.

## Identity and source
- Name: VNLP — Vietnamese License Plate Dataset
- Maintainer/source repository: https://github.com/fict-labs/VNLP
- Official README: https://github.com/fict-labs/VNLP/blob/main/readme.md
- Download location supplied by the authors: https://drive.google.com/drive/folders/19OnlE0gFXEMPyngxRZ980d4z0fGQ-C7T7?usp=sharing
- Required citations stated by the dataset authors:
  1. Thi-Anh-Loan Trinh, The Anh Pham, and Van-Dung Hoang (2022), “Layout-invariant license plate detection and recognition,” MAPR 2022, pp. 1–6, DOI: https://doi.org/10.1109/MAPR56351.2022.9924802.
  2. The-Anh Pham (2023), “Effective deep neural networks for license plate detection and recognition,” The Visual Computer, 39(3), 927–941, DOI: https://doi.org/10.1007/s00371-021-02375-0.

## Facts stated by the source README
- Approximately 37,300 images.
- One-row subset: 19,086 images.
- Two-row subset: 18,211 images.
- The subset counts sum to 37,297; treat the total as approximately 37.3k until the downloaded archive is inventoried.
- The README states that bounding-box coordinates and plate-character annotations are provided.
- Plate images are described as having 6–9 characters.
- Reported image dimensions are width 30–638 pixels and height 26–240 pixels.

These are source-reported facts, not counts or quality measurements independently verified by this repository.

## Access, license and permitted use
- Download availability: the authors' README links to a public Google Drive folder and describes the dataset as freely downloadable.
- Explicit SPDX/license identifier: **not identified in the source README at audit time**.
- Permission to redistribute the archive or individual images: **not established**.
- Commercial-use permission: **not established**.
- Required citation: both papers above, as requested by the dataset authors.

**Policy for this project:** do not mirror the archive, commit raw images, publish identifiable plate strings, or assume that free download implies redistribution or commercial rights. Check the current folder terms and, when necessary, obtain clarification from the dataset authors before reuse or public release.

## Composition to verify after download
- Actual archive layout and image extensions.
- Whether images are full vehicle scenes, plate crops, or a mixture in each subfolder.
- Annotation file format and coordinate convention.
- Whether bounding boxes are relative to the supplied image or another source image.
- Whether text labels include separators, whitespace, or special plate categories.
- Number of corrupt images, missing labels, duplicate images and duplicate plate identities.
- Whether one-row/two-row subsets overlap by vehicle or plate identity.

Do not infer these details from file or folder names alone.

## Grouping and leakage control
The official README does not, by itself, establish a unique vehicle/sequence key for every sample. The project must determine what grouping identifiers are present in the downloaded annotations. At minimum:
- keep repeated images of the same plate identity in one split;
- keep linked front/rear or sequence frames from one vehicle in one split when metadata allows;
- inspect exact and near-duplicate images;
- record cases where identity grouping is unavailable.

The grouping logic in this repository is a safeguard, not proof that every possible source of leakage has been eliminated.

## Privacy and limitations
License plates can be personal data depending on context. Restrict access to raw images, minimize copies, avoid uploading raw plates to public repositories and publish only permitted, privacy-reviewed aggregate results. The dataset may not represent all current Vietnamese plate types, regions, vehicles, lighting or camera conditions.

## Project validation status
- [ ] Archive downloaded from the official source.
- [ ] Terms and citation requirements rechecked.
- [ ] Archive inventory generated.
- [ ] Image/annotation schema confirmed.
- [ ] Data validation report generated.
- [ ] Group identifiers and split policy reviewed.
- [ ] Frozen train/validation/test manifests saved locally.
