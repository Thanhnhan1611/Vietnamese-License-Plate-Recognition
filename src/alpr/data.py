"""Leakage-aware grouping and splitting utilities for ALPR manifests."""
from __future__ import annotations

import random
import re
from collections import defaultdict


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


def split_rows(
    rows: list[dict[str, str]], train: float, val: float, seed: int
) -> dict[str, list[dict[str, str]]]:
    """Split rows while keeping shared group IDs or plate identities together.

    The returned ratios are approximate because groups are indivisible. A row
    without a stable group_id or a plate transcription/hash is rejected.
    """
    if not rows:
        raise ValueError("Manifest is empty")
    if train <= 0 or val < 0 or train + val >= 1:
        raise ValueError("Require train > 0, val >= 0 and train + val < 1")

    uf = UnionFind(len(rows))
    owners: dict[tuple[str, str], int] = {}
    for index, row in enumerate(rows):
        group = (row.get("group_id") or "").strip()
        plate = normalize_plate(row.get("plate_text") or row.get("ground_truth") or "")
        keys = []
        if group:
            keys.append(("group", group))
        if plate:
            keys.append(("plate", plate))
        if not keys:
            raise ValueError(
                f"Row {index + 2} has neither group_id nor plate_text/ground_truth; "
                "provide a stable grouping key to prevent leakage."
            )
        for key in keys:
            if key in owners:
                uf.union(index, owners[key])
            else:
                owners[key] = index

    grouped: dict[int, list[int]] = defaultdict(list)
    for index in range(len(rows)):
        grouped[uf.find(index)].append(index)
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
        name: [rows[index] for index in sorted(indices)]
        for name, indices in assigned.items()
        if targets[name] > 0
    }


def find_split_overlaps(
    splits: dict[str, list[dict[str, str]]]
) -> list[str]:
    """Return cross-split group/plate overlaps; empty means no key overlap."""
    seen: dict[tuple[str, str], str] = {}
    errors: list[str] = []
    for split_name, rows in splits.items():
        for row_number, row in enumerate(rows, start=1):
            group = (row.get("group_id") or "").strip()
            plate = normalize_plate(row.get("plate_text") or row.get("ground_truth") or "")
            keys = []
            if group:
                keys.append(("group", group))
            if plate:
                keys.append(("plate", plate))
            for key in keys:
                previous = seen.get(key)
                if previous is not None and previous != split_name:
                    errors.append(
                        f"{key[0]} {key[1]!r} overlaps between {previous} and "
                        f"{split_name} (row {row_number})"
                    )
                else:
                    seen[key] = split_name
    return errors
