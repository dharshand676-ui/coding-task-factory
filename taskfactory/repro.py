"""Repeatability experiment: same seed twice -> identical manifest; different seed -> different tasks."""
from __future__ import annotations

import json
import os
import shutil

from .pipeline import Config, generate


def run_repro(repo: str, out_dir: str, cfg: Config, log=print) -> dict:
    quiet = lambda *_: None
    runs = {}
    for name, seed in (("a", cfg.seed), ("b", cfg.seed), ("c", cfg.seed + 1)):
        c = Config(**{**cfg.__dict__, "seed": seed})
        runs[name] = generate(repo, os.path.join(out_dir, f"run_{name}"), c, log=quiet)
        log(f"[repro] run {name} seed={seed} manifest={runs[name]['manifest_hash']} accepted={runs[name]['counts']['accepted']}")
    ids = lambda r: sorted(t["id"] for t in r["tasks"])
    result = {"seed": cfg.seed, "run_a": runs["a"]["manifest_hash"], "run_b": runs["b"]["manifest_hash"],
              "run_c": runs["c"]["manifest_hash"], "same_seed_identical": runs["a"]["manifest_hash"] == runs["b"]["manifest_hash"]
              and ids(runs["a"]) == ids(runs["b"]),
              "different_seed_differs": runs["a"]["manifest_hash"] != runs["c"]["manifest_hash"],
              "tasks_in_common_a_c": len(set(ids(runs["a"])) & set(ids(runs["c"]))), "tasks_a": len(ids(runs["a"]))}
    with open(os.path.join(out_dir, "repro.json"), "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
    # embed the verdict in run_a's report
    shutil.copy(os.path.join(out_dir, "repro.json"), os.path.join(out_dir, "run_a", "repro.json"))
    from .report import write_reports
    write_reports(os.path.join(out_dir, "run_a"), runs["a"])
    return result
