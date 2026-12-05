"""Difficulty calibration: a static estimator (always on) and an optional pass@k measurement with real models."""
from __future__ import annotations

import re
from typing import Dict, Optional

from .runner import PytestRunner


def estimate_difficulty(features: Dict) -> Dict:
    """Combine structural signals into a 0-1 score. Calibrated against pass@k when an LLM is available."""
    score = (0.25 * min(features["loc"] / 30, 1) + 0.30 * min(features["complexity"] / 14, 1)
             + 0.15 * min(features["n_tests"] / 12, 1) + 0.15 * min(features["mutation_sites"] / 40, 1)
             + 0.15 * {"feature_removal": 0.0, "bug_injection": 0.6, "feature_addition": 1.0}[features["type"]])
    label = "easy" if score < 0.28 else "medium" if score < 0.5 else "hard"
    return {"score": round(score, 3), "label": label}


def solve_task(task_dir: str, llm, runner: PytestRunner, k: int = 3) -> Dict:
    """pass@k on a packaged task: the model sees TASK.md + the target file(s) and returns replacement file content;
    the result is graded against the hidden tests exactly like any external solution."""
    import json
    import os
    from .prompts import SOLVE_PROMPT
    from .util import load_repo
    with open(os.path.join(task_dir, "task.json"), encoding="utf-8") as fh:
        rec = json.load(fh)
    spec = open(os.path.join(task_dir, "TASK.md"), encoding="utf-8").read()
    solver = load_repo(os.path.join(task_dir, "solver_repo"))
    hidden = load_repo(os.path.join(task_dir, "hidden_tests"))
    f2p = rec["tests"]["fail_to_pass_visible"] + rec["tests"]["fail_to_pass_hidden"]
    wins = 0
    for attempt in range(k):
        files = dict(solver)
        for t in rec["targets"]:
            out = llm.complete(SOLVE_PROMPT.format(spec=spec, path=t["file"], code=files[t["file"]], attempt=attempt),
                               max_tokens=4000, cache_salt=f"solve{attempt}")
            m = re.search(r"```(?:python)?\n(.*?)```", out, re.S)
            if m:
                files[t["file"]] = m.group(1)
        res = runner.run({**files, **hidden})
        wins += all(res.statuses.get(t) == "PASS" for t in f2p) and all(
            res.statuses.get(t) == "PASS" for t in rec["tests"]["pass_to_pass"])
    return {"task": rec["task_id"], "estimated": rec["difficulty"]["label"], "score": rec["difficulty"]["score"],
            "k": k, "passed": wins, "pass_rate": round(wins / k, 3)}
