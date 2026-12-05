"""Seeded, diversity-aware task planning."""
from __future__ import annotations

import random
from collections import Counter
from typing import List, Tuple

from .analyzer import Candidate


def _sample(cands: List[Candidate], k: int, rng: random.Random, exclude=()) -> List[Candidate]:
    pool = [c for c in sorted(cands, key=lambda c: (c.file, c.qualname)) if c.qualname not in exclude]
    chosen, per_file = [], Counter()
    while pool and len(chosen) < k:
        weights = [c.weight / (1 + per_file[c.file]) ** 2 for c in pool]  # penalise repeating a file
        idx = rng.choices(range(len(pool)), weights=weights)[0]
        c = pool.pop(idx)
        chosen.append(c)
        per_file[c.file] += 1
    return chosen


def plan(cands: List[Candidate], n_bundles: int, n: int, seed: int, bug_ratio: float = 0.4) -> List[Tuple[str, object]]:
    """Return [(type, Candidate|bundle_index)]. All feature bundles first, then removal/bug split by bug_ratio."""
    rng = random.Random(seed)
    items: List[Tuple[str, object]] = [("feature_addition", i) for i in range(min(n_bundles, n))]
    remaining = max(0, n - len(items))
    n_bug = round(remaining * bug_ratio)
    n_rm = remaining - n_bug
    removal = _sample(cands, n_rm, rng)
    bugs = _sample(cands, n_bug, rng, exclude={c.qualname for c in removal})
    items += [("feature_removal", c) for c in removal] + [("bug_injection", c) for c in bugs]
    return items
