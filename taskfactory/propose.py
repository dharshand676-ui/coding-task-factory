"""LLM feature proposer: writes a new feature bundle, then repairs it against the reference tests (feedback loop)."""
from __future__ import annotations

import json
import os
from typing import Optional

from .analyzer import analyze
from .llm import LLM
from .prompts import PROPOSE_PROMPT
from .runner import PytestRunner
from .util import load_repo, signature_of, write_files


def _summary(files) -> str:
    lines = ["Files: " + ", ".join(sorted(p for p in files if p.endswith(".py")))]
    for c in analyze(files, min_loc=1):
        lines.append(f"- {c.file}: {c.qualname}")
    return "\n".join(lines[:60])


def propose_feature(repo_path: str, llm: LLM, hint: str = "", repairs: int = 2, runner: Optional[PytestRunner] = None,
                    log=print) -> str:
    runner = runner or PytestRunner()
    files = load_repo(repo_path)
    feedback = ""
    for attempt in range(repairs + 1):
        raw = llm.complete(PROPOSE_PROMPT.format(summary=_summary(files), hint=hint, feedback=feedback),
                           max_tokens=8000, cache_salt=f"propose{attempt}")
        bundle = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
        ref_repo = {**files, **bundle["reference"], **bundle["visible_tests"], **bundle["hidden_tests"]}
        res = runner.run(ref_repo)
        if res.all_green():
            break
        feedback = "\nYour previous attempt FAILED the reference run. Fix it. Test output tail:\n" + res.output_tail
        log(f"[propose] attempt {attempt + 1} failed, feeding errors back")
    else:
        raise RuntimeError("proposed feature never passed its own reference tests")
    dest = os.path.join(repo_path, ".factory", "features", bundle["id"].replace("-", "_"))
    meta = {k: bundle[k] for k in ("id", "title", "summary", "requirements", "interface", "targets")}
    os.makedirs(dest, exist_ok=True)
    with open(os.path.join(dest, "feature.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
    for sub, key in (("stub", "stub"), ("reference", "reference"), ("visible_tests", "visible_tests"),
                     ("hidden_tests", "hidden_tests")):
        write_files(bundle[key], os.path.join(dest, sub))
    return dest
