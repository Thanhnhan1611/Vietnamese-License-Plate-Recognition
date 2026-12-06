# Baseline Acceptance Criteria

A baseline is accepted only when:

- [ ] Dataset source and permission are recorded.
- [ ] Dataset card has no unknowns silently replaced by guesses.
- [ ] Group split is generated with a fixed seed.
- [ ] Cross-split identifier overlap check passes.
- [ ] Test manifest and its hash are frozen.
- [ ] Detector checkpoint and OCR engine/version are recorded.
- [ ] OCR-only baseline uses ground-truth plate crops.
- [ ] Empty OCR predictions are counted as incorrect.
- [ ] End-to-end misses are counted against all source images.
- [ ] Metrics can be regenerated from a saved prediction file.
- [ ] Hardware and timing protocol are recorded.
