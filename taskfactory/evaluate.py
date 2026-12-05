"""Verify packaged tasks and grade candidate solutions (human or AI)."""
from __future__ import annotations

import json
import os
from typing import Dict, Optional

from .runner import PytestRunner
from .util import load_repo


def _load(task_dir: str):
    with open(os.path.join(task_dir, "task.json"), encoding="utf-8") as fh:
        return json.load(fh)


def verify_task(task_dir: str, runner: Optional[PytestRunner] = None) -> Dict:
    """Re-check a packaged task from disk: baseline fails the target tests, reference passes everything."""
    runner = runner or PytestRunner()
    rec = _load(task_dir)
    solver = load_repo(os.path.join(task_dir, "solver_repo"))
    hidden = load_repo(os.path.join(task_dir, "hidden_tests"))
    reference = load_repo(os.path.join(task_dir, "reference"))
    f2p = rec["tests"]["fail_to_pass_visible"] + rec["tests"]["fail_to_pass_hidden"]
    base = runner.run({**solver, **hidden})
    ref = runner.run({**solver, **hidden, **reference})
    ok_base = all(base.statuses.get(t) != "PASS" for t in f2p)
    ok_ref = ref.all_green() and all(ref.statuses.get(t) == "PASS" for t in f2p + rec["tests"]["pass_to_pass"])
    return {"task_id": rec["task_id"], "baseline_fails_targets": ok_base, "reference_passes_all": ok_ref,
            "valid": ok_base and ok_ref, "fail_to_pass": len(f2p)}


def evaluate_solution(task_dir: str, solution_dir: str, runner: Optional[PytestRunner] = None) -> Dict:
    """Grade a solution repo against the task's hidden tests (hidden tests are restored over the solution)."""
    runner = runner or PytestRunner()
    rec = _load(task_dir)
    hidden = load_repo(os.path.join(task_dir, "hidden_tests"))
    res = runner.run({**load_repo(solution_dir), **hidden})
    f2p = rec["tests"]["fail_to_pass_visible"] + rec["tests"]["fail_to_pass_hidden"]
    f2p_pass = [t for t in f2p if res.statuses.get(t) == "PASS"]
    p2p_fail = [t for t in rec["tests"]["pass_to_pass"] if res.statuses.get(t) != "PASS"]
    return {"task_id": rec["task_id"], "resolved": len(f2p_pass) == len(f2p) and not p2p_fail,
            "fail_to_pass": f"{len(f2p_pass)}/{len(f2p)}", "pass_to_pass_regressions": p2p_fail[:5]}
