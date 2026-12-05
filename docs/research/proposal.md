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
The first study uses a fixed detector and OCR model to isolate preprocessing effects. Architectural model innovation is out of scope unless results and available data justify it.

## Threats
Dataset provenance, duplicate/group leakage, subjective quality labels, OCR engine dependence, language/plate-format assumptions, small subgroup sample sizes and domain shift must be documented.
