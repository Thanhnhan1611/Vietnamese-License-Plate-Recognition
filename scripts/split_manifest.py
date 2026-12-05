"""Deterministic group-aware train/validation/test split for CSV manifests."""
from __future__ import annotations

import argparse
import csv
import random
import re
from collections import defaultdict
from pathlib import Path


def normalize_plate(value: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", (value or "").upper())


class UnionFind:
    def __init__(self, size: int) -> None:
        self.parent = list(range(size))
        self.rank = [0] * size

    def find(self, item: int) -> int:
        if self.parent[item] != item:
            self.parent[item] = self.find(self.parent[item])
        return self.parent[item]

    def union(self, left: int, right: int) -> None:
        a, b = self.find(left), self.find(right)
        if a == b:
            return
        if self.rank[a] < self.rank[b]:
            a, b = b, a
        self.parent[b] = a
        if self.rank[a] == self.rank[b]:
            self.rank[a] += 1


def split_rows(rows: list[dict[str, str]], train: float, val: float, seed: int):
    if not rows:
        raise ValueError("Manifest is empty")
    if train <= 0 or val < 0 or train + val >= 1:
        raise ValueError("Require train > 0, val >= 0 and train + val < 1")

    uf = UnionFind(len(rows))
    owners: dict[tuple[str, str], int] = {}
    for i, row in enumerate(rows):
        group = (row.get("group_id") or "").strip()
        plate = normalize_plate(row.get("plate_text") or row.get("ground_truth") or "")
        keys = []
        if group:
            keys.append(("group", group))
        if plate:
            keys.append(("plate", plate))
        if not keys:
            raise ValueError(
                f"Row {i + 2} has neither group_id nor plate_text/ground_truth; "
                "provide a stable grouping key to prevent leakage."
            )
        for key in keys:
            if key in owners:
                uf.union(i, owners[key])
            else:
                owners[key] = i

    grouped: dict[int, list[int]] = defaultdict(list)
    for i in range(len(rows)):
        grouped[uf.find(i)].append(i)
    groups = list(grouped.values())
    targets = {"train": train, "val": val, "test": 1.0 - train - val}
    requested = [name for name, ratio in targets.items() if ratio > 0]
    if len(groups) < len(requested):
        raise ValueError(
            f"Need at least {len(requested)} independent groups for non-empty splits; "
            f"found {len(groups)}."
        )

    rng = random.Random(seed)
    rng.shuffle(groups)
    groups.sort(key=len, reverse=True)
    assigned: dict[str, list[int]] = {name: [] for name in targets}
    counts = {name: 0 for name in targets}

    # Seed every requested split with one independent group.
    for name in requested:
        group = groups.pop()
        assigned[name].extend(group)
        counts[name] += len(group)

    total = len(rows)
    for group in groups:
        destination = max(
            requested,
            key=lambda name: targets[name] * total - counts[name],
        )
        assigned[destination].extend(group)
        counts[destination] += len(group)

    return {
        name: [rows[i] for i in sorted(indices)]
        for name, indices in assigned.items()
        if targets[name] > 0
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--train", type=float, default=0.8)
    parser.add_argument("--val", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    with args.input.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("CSV must contain a header")
        rows = list(reader)
        fieldnames = reader.fieldnames
    result = split_rows(rows, args.train, args.val, args.seed)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, split in result.items():
        path = args.output_dir / f"{name}.csv"
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(split)
        print(f"{name}: {len(split)} rows -> {path}")


if __name__ == "__main__":
    main()
