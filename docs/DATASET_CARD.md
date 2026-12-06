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


---

# Candidate source 2 — Kaggle License Plate Dataset

**Status:** locally downloaded candidate under audit. The local copy is not yet accepted as the sole dataset for the full ALPR study.

## Identity and source
- Kaggle URL: https://www.kaggle.com/datasets/raidendg/license-plate-dataset
- Owner: `raidendg`
- Dataset slug: `license-plate-dataset`
- Kaggle dataset ID: `8288360`
- Title: `license-plate-dataset`
- Subtitle in Kaggle metadata: `Vietnamese License plate recognition`
- Metadata description identifies it as a Vietnamese vehicle license-plate CCTV dataset and describes raw CCTV footage/image frames for ALPR, detection, tracking, low-light enhancement and motion-blur research.
- Source field in metadata: `CCTV`.

## License and usage — unresolved discrepancy
The Kaggle metadata supplied during the audit contains:
- Kaggle license field: `MIT`.
- Dataset description text: “All data are free to use for research and non-commercial experimentation.”

These statements are not fully consistent: the MIT label is permissive, while the prose explicitly limits the described permission to research/non-commercial experimentation. Until the dataset publisher confirms which terms control and whether publication/redistribution of images is permitted:
- use only for internal academic, non-commercial experiments consistent with the description;
- do not redistribute, mirror, or commit the raw images;
- do not include identifiable plate images in a public paper/demo/repository without explicit permission;
- retain a copy of the Kaggle metadata and the source URL in the research record.

This card records the metadata; it is not a legal determination.

## Local copy inspected by the project
The user-provided local inventory for `D:\\ML\\datasets\\VNLP` reports:
- 1,000 files total;
- 1,000 `.jpg` images;
- 0 annotation files among the extensions scanned by `scripts/inspect_dataset.py`;
- 24,747,135 bytes of image data;
- all discovered JPG files directly under the dataset root.

The user reports that the inspected images are cropped plate images. The listed sample filenames are numeric (for example `10148.jpg`, `10149.jpg`), which does not by itself provide a readable OCR transcript.

These local counts describe only the extracted directory that was inventoried; they do not establish the total number or complete structure of files hosted on Kaggle.

## Suitability for the full ALPR project
- **OCR/preprocessing:** potentially useful as unlabeled plate-crop images for qualitative inspection, preprocessing tests and OCR inference. It cannot support CER/exact-match claims until a verified ground-truth transcription is available for each evaluated crop.
- **Detection:** the locally inspected plate crops are not full vehicle/source images with plate bounding boxes, so they cannot serve as the detection training/evaluation set for vehicle-to-plate localization.
- **End-to-end ALPR:** cannot be evaluated from plate crops alone; source images with verified plate boxes are required.
- **Tracking:** no sequence/video or track annotations have been verified in the local copy.

## Remaining audit questions
- [ ] Finish paging through the Kaggle file listing and record the complete file inventory.
- [ ] Confirm whether the hosted dataset contains other folders, source frames, videos, annotation files or OCR labels not present in the current local folder.
- [ ] Inspect the Kaggle Data Card/version history and obtain publisher clarification on the MIT vs non-commercial wording.
- [ ] Identify whether any plate crops have paired transcriptions and how those labels are linked.
- [ ] Record whether images are Vietnamese plates and document any non-Vietnamese/out-of-scope samples.
- [ ] Determine whether the data has repeated frames or repeated plate identities before splitting.
- [ ] Do not use numeric filenames as OCR ground truth.

## Current decision
Keep this Kaggle copy as a **candidate supplemental plate-crop source** for now. Do not replace the full-scope ALPR data plan with it. The complete project still requires a verified source-image detection dataset, plate bounding boxes and a labeled OCR evaluation subset.


---

# Candidate sources 3 and 4 — Kaggle Detection and OCR

**Audit state:** Kaggle metadata retrieved and two pages of file listings inspected for each source. The complete listings and annotation formats have not yet been verified. Do not download/train against these sources until the audit is complete.

## Candidate 3 — Detection
- URL: https://www.kaggle.com/datasets/miahuynh04/vietnamese-license-plate-detection
- Owner: `miahuynh04`
- Dataset ID: `6410592`
- Title: `Vietnamese License Plate Detection`
- Kaggle metadata description and subtitle: empty in the retrieved metadata.
- Kaggle license field: `MIT`.
- Kaggle usability rating in retrieved metadata: `0.1875` (platform metadata only; not an independent data-quality score).
- First two inspected file-list pages contain paths under `License Plate Detection Dataset/images/test/` with JPG image files. No annotation file has been observed in those two pages.
- A continuation token was returned after page 2; the full listing is still pending.
- Do not assume YOLO, Pascal VOC, COCO or any other annotation format until annotation files are found and inspected.

## Candidate 4 — OCR
- URL: https://www.kaggle.com/datasets/wirqhuy/vietnamese-license-plate-ocr
- Owner: `wirqhuy`
- Dataset ID: `9179541`
- Title: `Vietnamese License Plate OCR`
- Kaggle metadata description and subtitle: empty in the retrieved metadata.
- Kaggle license field: `MIT`.
- Kaggle usability rating in retrieved metadata: `0.25` (platform metadata only; not an independent data-quality score).
- First two inspected file-list pages contain paths under `lp_ocr_dataset_vi/imgs/train/` with JPG files. No transcript/label file has been observed in those two pages.
- A continuation token was returned after page 2; the full listing is still pending.
- Do not infer OCR text from filenames such as `car_1.jpg`; the transcription mapping must be found in a verified annotation file or other explicit source.

## Joint audit decision
- Both sources are **provisional candidates only**.
- A Kaggle `MIT` field has been recorded, but check the dataset page, version and any source-specific terms before public redistribution or publication of images. Metadata descriptions are empty in the retrieved JSON.
- Continue pagination using the latest continuation token returned for each dataset until no token remains.
- Once the complete listing is available, download only if the file set contains the expected annotation assets and the terms are acceptable.
- For Detection, inspect whether labels and image paths are paired and whether boxes are valid.
- For OCR, inspect the exact transcript file, its delimiter/encoding, filename mapping and train/validation/test policy.
- Do not mark either source accepted or use its existing split as a leakage-safe test split until duplicate/group checks are complete.
