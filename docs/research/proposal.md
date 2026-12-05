# Research Proposal

## Working title
**Quality-Aware Preprocessing for Vietnamese License Plate Recognition: A Controlled Empirical Evaluation**

## Problem
Vietnamese license plate OCR can be affected by illumination, contrast, blur, noise, perspective and small plate crops. A preprocessing transform that helps one image condition may harm another. The project will test this trade-off with a fixed OCR engine and an explicitly defined test protocol.

## Main research question
On an authorized Vietnamese plate-crop benchmark, how do fixed and quality-aware preprocessing strategies affect exact plate accuracy, corpus CER and inference latency compared with an unprocessed OCR baseline?

## Sub-questions
- RQ1: How does each transform perform overall and within documented image-quality groups?
- RQ2: Does a transparent quality-based selector outperform fixed transforms on the same held-out crops?
- RQ3: What additional effect, if any, comes from a separately evaluated format-aware post-processing stage?
- RQ4: What is the runtime cost of each strategy?

## Hypotheses to test
H1: Selected preprocessing strategies may improve OCR on particular degraded-image groups.
H2: A quality-based selector may provide a better accuracy/runtime trade-off than a single fixed transform.
H3: Format-aware post-processing may improve exact-match accuracy, but can also introduce false corrections.
H4: More processing may increase latency.

These are hypotheses, not findings.

## Planned contribution
A leakage-aware and reproducible empirical study on Vietnamese plate data, including controlled OCR-only ablations, condition-stratified analysis, paired uncertainty estimates and separate end-to-end evaluation. Novelty must be reassessed after a complete literature search.

## Scope
The project retains the complete Vietnamese ALPR research and implementation scope. It includes dataset auditing and leakage-resistant splitting; YOLO-based license-plate detection and evaluation; plate cropping; image-quality assessment; fixed and quality-aware preprocessing; OCR and separately evaluated post-processing; complete detector-to-text integration; end-to-end source-image evaluation; latency and error analysis; a reproducible demo; and the research paper.

The OCR-only experiment on ground-truth crops is a controlled sub-study used to isolate the effect of preprocessing from detector errors. It is not a replacement for detector training, system integration or end-to-end evaluation. The quality-aware preprocessing question remains the central methodological focus, while the complete ALPR pipeline remains the project deliverable. Any model or method comparison will be selected based on verified data, compute and empirical evidence; the scope is not reduced in advance.

## Threats
Dataset provenance, duplicate/group leakage, subjective quality labels, OCR engine dependence, language/plate-format assumptions, small subgroup sample sizes and domain shift must be documented.
