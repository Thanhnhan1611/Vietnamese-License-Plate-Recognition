# Reproducibility Checklist

For every reported experiment preserve:

- [ ] Unique experiment ID and timestamp
- [ ] Git commit SHA
- [ ] Dataset source, version and license
- [ ] Train/validation/test manifest hashes
- [ ] Group split seed and split script version
- [ ] Detector and OCR model identifiers and checkpoint SHA-256
- [ ] Full configuration and command
- [ ] Python and dependency versions
- [ ] OS, CPU, RAM and GPU/device
- [ ] Warm-up count, timed repetitions and latency stages
- [ ] Number of examples, exclusions and failed predictions
- [ ] Raw machine-readable aggregate metrics
- [ ] Analysis script and generated figure paths

Never use the held-out test set to choose thresholds, preprocessing methods or checkpoints.
