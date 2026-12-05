"""End-to-end pipeline: analyze -> seed -> generate -> validate (gates) -> calibrate -> package -> report."""
from __future__ import annotations

import ast
import json
import os
import shutil
import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from . import validators as V
from .analyzer import analyze
from .calibrate import estimate_difficulty
from .generators import build_addition, build_bug, build_removal, load_bundles, split_tests
from .llm import LLM
from .mutation import count_mutants
from .runner import PytestRunner
from .schema import TYPE_SHORT, Draft
from .seeder import plan
from .spec import build_spec
from .util import canonical, find_function, load_repo, sha, slug, write_files


@dataclass
class Config:
    seed: int = 1337
    n: int = 20
    jobs: int = 2
    bug_ratio: float = 0.4
    thresholds: V.Thresholds = field(default_factory=V.Thresholds)
    use_llm: bool = False
    docker_image: Optional[str] = None
    cache_dir: str = ".factory_cache"


@dataclass
class Outcome:
    draft: Draft
    gates: List[V.GateResult] = field(default_factory=list)
    accepted: bool = False
    failed_gate: Optional[str] = None
    difficulty: Dict = field(default_factory=dict)
    content_hash: str = ""
    task_id: str = ""

    def gate(self, name):
        return next((g for g in self.gates if g.name == name), None)


def _target_stats(draft: Draft) -> Dict:
    loc = cx = sites = 0
    from .analyzer import _complexity
    for t in draft.targets:
        tree = ast.parse(draft.reference_full[t["file"]])
        for q in t["qualnames"]:
            node = find_function(tree, q)
            loc += node.end_lineno - node.lineno + 1
            cx += _complexity(node)
            sites += count_mutants(draft.reference_full[t["file"]], q)
    return {"loc": loc, "complexity": cx, "mutation_sites": sites}


def process(draft: Draft, cfg: Config, runner: PytestRunner, llm: Optional[LLM]) -> Outcome:
    out = Outcome(draft)
    thr = cfg.thresholds

    def stop(g: V.GateResult) -> Outcome:
        out.gates.append(g)
        if not g.passed:
            out.failed_gate = g.name
            return out
        return None  # type: ignore

    r = stop(V.gate_sandbox_safety(draft))
    if r:
        return r
    base, ref = runner.run(draft.baseline_full), runner.run(draft.reference_full)
    g = V.gate_fail_to_pass(draft, base, ref)
    if stop(g):
        return out
    f2p = sorted(t for t, s in ref.statuses.items() if s == "PASS" and base.statuses.get(t) != "PASS")
    if stop(V.gate_pass_to_pass(base, ref)):
        return out
    draft.f2p, draft.p2p = f2p, sorted(base.passed())
    split_tests(draft, f2p, f"{cfg.seed}:{draft.label}:{draft.repo_hash}")
    build_spec(draft, base.messages)
    if llm is not None:
        _polish_spec(draft, llm)
    if stop(V.gate_determinism(draft, runner, ref, base, thr.determinism_runs)):
        return out
    if stop(V.gate_leak(draft, thr.leak)):
        return out
    judge = (lambda d: _llm_judge(d, llm)) if llm is not None else None
    if stop(V.gate_alignment(draft, f2p, thr.alignment, judge)):
        return out
    if stop(V.gate_anti_trivial(draft, runner, f2p)):
        return out
    if stop(V.gate_alt_solution(draft, runner)):
        return out
    if stop(V.gate_mutation(draft, runner, thr, cfg.seed)):
        return out

    stats = _target_stats(draft)
    feats = {**stats, "n_tests": len(f2p), "type": draft.type}
    out.difficulty = {**estimate_difficulty(feats), "features": stats | {"n_tests": len(f2p)}}
    content = {"view": draft.solver_view, "hidden": draft.hidden_overlay, "ref": draft.changed_non_test_files(),
               "spec": draft.spec_md, "f2p": f2p, "p2p": draft.p2p}
    out.content_hash = sha(content)
    out.task_id = f"{draft.repo}-{TYPE_SHORT[draft.type]}-{slug(draft.targets[0]['qualnames'][0])}-{out.content_hash[:6]}"
    out.accepted = True
    return out


def _polish_spec(draft: Draft, llm: LLM) -> None:
    from .prompts import SPEC_POLISH_PROMPT
    try:
        text = llm.complete(SPEC_POLISH_PROMPT.format(interface=draft.interface,
                                                       requirements="\n".join(f"- {r}" for r in draft.requirements)))
        reqs = [ln.split(". ", 1)[-1].strip() for ln in text.splitlines() if ln.strip()[:1].isdigit()]
        if len(reqs) >= max(1, len(draft.requirements) - 1):
            old = "\n".join(f"{i}. {r}" for i, r in enumerate(draft.requirements, 1))
            new = "\n".join(f"{i}. {r}" for i, r in enumerate(reqs, 1))
            draft.spec_md = draft.spec_md.replace(old, new)
            draft.requirements = reqs
    except Exception:
        pass  # keep deterministic spec


def _llm_judge(draft: Draft, llm: LLM) -> dict:
    from .prompts import JUDGE_PROMPT
    tests = "\n\n".join(draft.reference_full[p] for p in sorted(draft.reference_full)
                        if p in (draft.hidden_overlay or {}) or p in (draft.presplit or {}).get("visible", {}))
    raw = llm.complete(JUDGE_PROMPT.format(spec=draft.spec_md, tests=tests[:12000]))
    return json.loads(raw[raw.index("{"): raw.rindex("}") + 1])


# ------------------------------------------------------------------------------------------ packaging
def _diff(draft: Draft) -> str:
    import difflib
    chunks = []
    for path, new in sorted(draft.changed_non_test_files().items()):
        old = draft.baseline_full.get(path, "")
        chunks += difflib.unified_diff(old.splitlines(True), new.splitlines(True), f"a/{path}", f"b/{path}")
    return "".join(chunks)


def task_record(o: Outcome) -> dict:
    d = o.draft
    return {
        "schema_version": 1, "task_id": o.task_id, "type": d.type, "repo": d.repo, "repo_snapshot": d.repo_hash,
        "title": d.title, "difficulty": o.difficulty, "requirements": d.requirements, "interface": d.interface,
        "targets": d.targets,
        "tests": {"fail_to_pass_visible": d.visible_ids, "fail_to_pass_hidden": d.hidden_ids, "pass_to_pass": d.p2p},
        "reference_files": sorted(d.changed_non_test_files()), "hidden_test_files": sorted(d.hidden_overlay or {}),
        "validation": {g.name: g.to_dict() for g in o.gates}, "seed": d.seed, "content_hash": o.content_hash,
        "evaluator_notes": {k: v for k, v in d.meta.items() if k in ("injected_bug", "feature_id")},
    }


def write_task(out_dir: str, o: Outcome) -> None:
    d = o.draft
    root = os.path.join(out_dir, "tasks", o.task_id)
    os.makedirs(root, exist_ok=True)
    with open(os.path.join(root, "task.json"), "w", encoding="utf-8") as fh:
        json.dump(task_record(o), fh, indent=2, sort_keys=True)
    with open(os.path.join(root, "TASK.md"), "w", encoding="utf-8") as fh:
        fh.write(d.spec_md)
    write_files(d.solver_view, os.path.join(root, "solver_repo"))
    write_files(d.hidden_overlay or {}, os.path.join(root, "hidden_tests"))
    write_files(d.changed_non_test_files(), os.path.join(root, "reference"))
    with open(os.path.join(root, "reference.diff"), "w", encoding="utf-8") as fh:
        fh.write(_diff(d))


def write_rejected(out_dir: str, o: Outcome) -> None:
    root = os.path.join(out_dir, "rejected")
    os.makedirs(root, exist_ok=True)
    name = f"{o.draft.repo}-{slug(o.draft.label)}"
    rec = {"label": o.draft.label, "type": o.draft.type, "failed_gate": o.failed_gate,
           "gates": [g.to_dict() for g in o.gates], "injected_bug": o.draft.meta.get("injected_bug")}
    with open(os.path.join(root, name + ".json"), "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=2, sort_keys=True)


def _log_db(out_dir: str, outcomes: List[Outcome]) -> None:
    con = sqlite3.connect(os.path.join(out_dir, "run.db"))
    con.execute("DROP TABLE IF EXISTS attempts")
    con.execute("CREATE TABLE attempts(label TEXT, type TEXT, accepted INT, failed_gate TEXT, task_id TEXT, evidence TEXT)")
    for o in outcomes:
        con.execute("INSERT INTO attempts VALUES (?,?,?,?,?,?)",
                    (o.draft.label, o.draft.type, int(o.accepted), o.failed_gate, o.task_id,
                     json.dumps([g.to_dict() for g in o.gates])))
    con.commit()
    con.close()


# ---------------------------------------------------------------------------------------------- main
def generate(repo_path: str, out_dir: str, cfg: Config, log=print) -> dict:
    started = time.time()
    files = load_repo(repo_path)
    repo = os.path.basename(os.path.abspath(repo_path))
    repo_hash = sha(files, 8)
    cands = analyze(files)
    bundles = load_bundles(repo_path)
    items = plan(cands, len(bundles), cfg.n, cfg.seed, cfg.bug_ratio)
    log(f"[factory] repo={repo}@{repo_hash} candidates={len(cands)} bundles={len(bundles)} planned={len(items)} seed={cfg.seed}")

    drafts: List[Draft] = []
    unbuildable = 0
    for kind, ref in items:
        try:
            if kind == "feature_addition":
                d = build_addition(files, bundles[ref], repo, repo_hash, cfg.seed)
            elif kind == "feature_removal":
                d = build_removal(files, ref, repo, repo_hash, cfg.seed)
            else:
                d = build_bug(files, ref, repo, repo_hash, cfg.seed)
        except Exception as exc:  # generation failures are counted, not hidden
            log(f"[factory] could not build {kind}: {exc}")
            d = None
        if d is None:
            unbuildable += 1
        else:
            drafts.append(d)

    runner = PytestRunner(docker_image=cfg.docker_image)
    llm = LLM(cache_dir=cfg.cache_dir) if cfg.use_llm and LLM.available() else None
    if cfg.use_llm and llm is None:
        log("[factory] --llm requested but ANTHROPIC_API_KEY/anthropic package missing; using deterministic mode")
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir)

    with ThreadPoolExecutor(max_workers=cfg.jobs) as pool:
        outcomes = list(pool.map(lambda d: process(d, cfg, runner, llm), drafts))

    for o in outcomes:
        status = "ACCEPT" if o.accepted else f"REJECT@{o.failed_gate}"
        log(f"[factory] {o.draft.label:<42} {status}")
        (write_task if o.accepted else write_rejected)(out_dir, o)
    _log_db(out_dir, outcomes)

    from .report import build_summary, write_reports
    summary = build_summary(repo, repo_hash, cfg, len(items), unbuildable, outcomes, time.time() - started)
    write_reports(out_dir, summary)
    log(f"[factory] accepted {summary['counts']['accepted']}/{summary['counts']['planned']}  "
        f"manifest={summary['manifest_hash']}  report={os.path.join(out_dir, 'report.html')}")
    return summary
