# Data Split Policy

## Why split by group?

Frames from the same vehicle, recording sequence or plate identity are correlated. If they appear in both training and test partitions, evaluation may overestimate generalization.

## Group keys

The splitter joins rows when they share either:
- a stable `group_id` representing the vehicle or recording sequence; or
- the same normalized `plate_text` / `ground_truth`.

A stable salted hash can replace readable plate text if the salt remains private and is not committed. Do not use a unique image row ID as a group key.

## Important limitation

This utility only detects identity overlap represented in the manifest. It does not detect visually near-duplicate images, different crops of the same scene without shared identifiers, or incorrect/inconsistent labels. Add image hashing or embedding-based near-duplicate review where the dataset warrants it, and report the method in the paper.

## Procedure

1. Inspect and normalize annotations.
2. Establish vehicle/sequence grouping keys.
3. Run `scripts/split_manifest.py` with a fixed seed.
4. Run `scripts/validate_splits.py`.
5. Save split counts and manifest hashes.
6. Tune model and preprocessing choices on train/validation only.
7. Freeze all choices before evaluating the test set.
