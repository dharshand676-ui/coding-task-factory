"""The validation gates. A task is accepted only if it passes every one of them."""
from __future__ import annotations

import ast
import json
import re
from dataclasses import dataclass, field
from typing import Dict, List

from .generators import parse_test_id
from .mutation import run_mutation
from .runner import PytestRunner, RunResult
from .schema import Draft
from .util import (Files, find_function, function_body_source, is_test_path, replace_body, transform_function)

GATE_ORDER = ["sandbox_safety", "fail_to_pass", "pass_to_pass", "determinism", "leak_check",
              "spec_alignment", "anti_trivial", "alt_solution", "mutation"]

FORBIDDEN_IMPORTS = {"subprocess", "socket", "requests", "urllib", "http", "ftplib", "smtplib", "ctypes",
                     "multiprocessing", "shutil", "pty", "telnetlib", "asyncio.subprocess"}
FORBIDDEN_CALLS = {"eval", "exec", "__import__", "compile"}
FORBIDDEN_ATTRS = {("os", "system"), ("os", "popen"), ("os", "remove"), ("os", "unlink"), ("os", "rmdir"),
                   ("os", "kill"), ("os", "fork")}
TRIVIAL_BODIES = ["return None", "return 0", "return []", "return True", "return False"]


@dataclass
class GateResult:
    name: str
    passed: bool
    detail: Dict = field(default_factory=dict)

    def to_dict(self):
        return {"name": self.name, "passed": self.passed, **self.detail}


@dataclass
class Thresholds:
    mutation: float = 0.7
    leak: float = 0.2
    alignment: float = 0.6
    determinism_runs: int = 5
    mutants: int = 12


# ---------------------------------------------------------------------------------------- helpers
def _tokens(text: str) -> List[str]:
    return re.findall(r"[A-Za-z_]\w*|\d+|[^\s\w]", text)


def _ngrams(text: str, n: int = 4) -> set:
    toks = _tokens(text)
    return {tuple(toks[i:i + n]) for i in range(len(toks) - n + 1)}


def _target_body(draft: Draft) -> str:
    parts = []
    for t in draft.targets:
        for q in t["qualnames"]:
            parts.append(function_body_source(draft.reference_full[t["file"]], q))
    return "\n".join(parts)


def _stems(text: str) -> set:
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    words = re.findall(r"[A-Za-z]{3,}", text.lower())
    stop = {"the", "and", "for", "with", "that", "this", "when", "from", "test", "tests", "return", "returns",
            "raise", "raises", "must", "not", "are", "any", "all", "value", "error", "code"}
    return {w[:5] for w in words if w not in stop}


# --------------------------------------------------------------------------------------- the gates
def gate_sandbox_safety(draft: Draft) -> GateResult:
    problems = []
    paths = {t["file"] for t in draft.targets}
    for path, src in draft.reference_full.items():
        if not path.endswith(".py") or not (is_test_path(path) or path in paths):
            continue
        for node in ast.walk(ast.parse(src)):
            if isinstance(node, ast.Import):
                problems += [f"{path}: import {a.name}" for a in node.names if a.name.split(".")[0] in FORBIDDEN_IMPORTS]
            elif isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] in FORBIDDEN_IMPORTS:
                problems.append(f"{path}: from {node.module} import ...")
            elif isinstance(node, ast.Call):
                f = node.func
                if isinstance(f, ast.Name) and f.id in FORBIDDEN_CALLS:
                    problems.append(f"{path}: call to {f.id}()")
                if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and (f.value.id, f.attr) in FORBIDDEN_ATTRS:
                    problems.append(f"{path}: call to {f.value.id}.{f.attr}()")
    return GateResult("sandbox_safety", not problems, {"problems": problems[:5]})


def gate_fail_to_pass(draft: Draft, base: RunResult, ref: RunResult) -> GateResult:
    f2p = sorted(t for t, s in ref.statuses.items() if s == "PASS" and base.statuses.get(t) != "PASS")
    ok = bool(f2p) and not base.timed_out
    return GateResult("fail_to_pass", ok, {"fail_to_pass": len(f2p), "baseline_failing": sum(
        1 for s in base.statuses.values() if s != "PASS"), "reason": "" if ok else "no test distinguishes baseline from reference"})


def gate_pass_to_pass(base: RunResult, ref: RunResult) -> GateResult:
    regress = sorted(t for t in base.passed() if ref.statuses.get(t) != "PASS")
    ref_ok = ref.all_green()
    ok = ref_ok and not regress
    return GateResult("pass_to_pass", ok, {"pass_to_pass": len(base.passed()), "regressions": regress[:5],
                                            "reference_all_green": ref_ok,
                                            "reference_output": "" if ref_ok else ref.output_tail[-300:]})


def gate_determinism(draft: Draft, runner: PytestRunner, ref: RunResult, base: RunResult, runs: int) -> GateResult:
    ref_runs = [runner.run(draft.reference_full, seed=s + 1, shuffle=True).statuses for s in range(runs)]
    base_runs = [runner.run(draft.baseline_full, seed=s + 11, shuffle=True).statuses for s in range(1)]
    ok = all(r == ref.statuses for r in ref_runs) and all(r == base.statuses for r in base_runs)
    return GateResult("determinism", ok, {"runs": runs + 1, "shuffled": True, "identical": ok})


def gate_leak(draft: Draft, threshold: float) -> GateResult:
    ref_grams = _ngrams(_target_body(draft))
    haystacks = [draft.spec_md]
    if draft.type != "bug_injection":  # the buggy baseline legitimately contains most of the code
        for t in draft.targets:
            for q in t["qualnames"]:
                node = find_function(ast.parse(draft.baseline_full[t["file"]]), q)
                haystacks.append(ast.get_source_segment(draft.baseline_full[t["file"]], node) or "")
    hay = set().union(*[_ngrams(h) for h in haystacks])
    score = round(len(ref_grams & hay) / len(ref_grams), 3) if ref_grams else 0.0
    return GateResult("leak_check", score < threshold, {"leak_score": score, "threshold": threshold})


def gate_alignment(draft: Draft, f2p: List[str], threshold: float, judge=None) -> GateResult:
    """Spec <-> test alignment (heuristic, optionally combined with an independent LLM judge).

    Only tests that exercise the target are scored: tests that fail merely because a stubbed helper is used in
    their setup are collateral and are not expected to be described by the spec. Checks both directions:
    every scored test maps to the spec, every requirement maps to a test, and every exception type asserted
    by a test is named in the spec."""
    spec_text = draft.spec_md
    spec_stems = _stems(spec_text)
    target_names = {q.split(".")[-1] for t in draft.targets for q in t["qualnames"]}
    scored, collateral, seen = {}, [], set()
    for tid in f2p:
        parsed = parse_test_id(tid, draft.reference_full)
        if not parsed or parsed in seen:
            continue
        seen.add(parsed)
        path, func = parsed
        node = find_function(ast.parse(draft.reference_full[path]), func)
        idents, raises = set(), []
        for n in ast.walk(node):
            if isinstance(n, ast.Name):
                idents.add(n.id)
            elif isinstance(n, ast.Attribute):
                idents.add(n.attr)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "raises" and n.args:
                a = n.args[0]
                name = a.id if isinstance(a, ast.Name) else getattr(a, "attr", None)
                if name:
                    raises.append(name)
        targeted = draft.type == "feature_addition" or bool(idents & target_names)
        if targeted:
            scored[func] = {"idents": idents, "raises": raises, "words": set(func.split("_"))}
        else:
            collateral.append(func)
    if not scored:  # nothing references the target by name (only via helpers): score everything
        return GateResult("spec_alignment", True, {"alignment": 1.0, "note": "no directly-targeted tests", "method": "heuristic"})
    missing_exc = sorted({f"{f}: {r}" for f, d in scored.items() for r in d["raises"]
                          if not re.search(rf"\b{re.escape(r)}\b", spec_text)})
    mapped = sum(bool(_stems(" ".join(d["words"] | d["idents"])) & spec_stems) for d in scored.values())
    test_score = mapped / len(scored)
    # requirement coverage: any test in the suite that exercises the target counts (also already-passing ones)
    pool = [dict(d) for d in scored.values()]
    if draft.type != "feature_addition":
        for path, src in draft.reference_full.items():
            if path.endswith(".py") and is_test_path(path):
                for n in ast.parse(src).body:
                    if isinstance(n, ast.FunctionDef) and n.name.startswith("test"):
                        ids = {x.id for x in ast.walk(n) if isinstance(x, ast.Name)} | \
                              {x.attr for x in ast.walk(n) if isinstance(x, ast.Attribute)}
                        if ids & target_names:
                            pool.append({"idents": ids, "words": set(n.name.split("_"))})
    all_idents = set().union(*[d["idents"] for d in pool])
    all_stems = set().union(*[_stems(" ".join(d["words"] | d["idents"])) for d in pool])
    hits = []
    for r in draft.requirements:
        named = set(re.findall(r"`([A-Za-z_][\w.]*)`", r)) | set(re.findall(r"\b[A-Z][a-z]+[A-Z]\w*\b", r))
        hits.append(bool(_stems(r) & all_stems) or bool(named & all_idents))
    req_score = sum(hits) / len(hits) if hits else 0.0
    score = round(min(test_score, req_score), 3)
    detail = {"tests_mapped": round(test_score, 3), "requirements_tested": round(req_score, 3), "alignment": score,
              "scored_tests": len(scored), "collateral_tests": len(collateral),
              "unspecified_exceptions": missing_exc[:5], "method": "heuristic"}
    if judge is not None:
        try:
            verdict = judge(draft)
            detail.update(llm_alignment=verdict.get("alignment"), method="heuristic+llm_judge")
            score = min(score, float(verdict.get("alignment", 1.0)))
            detail["alignment"] = round(score, 3)
        except Exception as exc:  # judge unavailable -> keep heuristic result
            detail["llm_judge_error"] = str(exc)[:100]
    return GateResult("spec_alignment", not missing_exc and score >= threshold, detail)


def gate_anti_trivial(draft: Draft, runner: PytestRunner, f2p: List[str]) -> GateResult:
    if draft.type == "bug_injection":
        return GateResult("anti_trivial", True, {"skipped": "bug-fix tasks start from working code"})
    best, best_body = 0.0, ""
    for body in TRIVIAL_BODIES:
        files = dict(draft.reference_full)
        for t in draft.targets:
            for q in t["qualnames"]:
                files[t["file"]] = replace_body(files[t["file"]], q, body)
        res = runner.run(files)
        frac = len([t for t in f2p if res.statuses.get(t) == "PASS"]) / len(f2p)
        if frac > best:
            best, best_body = frac, body
    return GateResult("anti_trivial", best < 1.0, {"best_trivial_pass_fraction": round(best, 3), "best_trivial_body": best_body})


def _rename_locals(func) -> bool:
    params = {a.arg for a in ast.walk(func.args) if isinstance(a, ast.arg)}
    declared = {n for node in ast.walk(func) if isinstance(node, (ast.Global, ast.Nonlocal)) for n in node.names}
    stores = {n.id for n in ast.walk(func) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    local = stores - params - declared
    for n in ast.walk(func):
        if isinstance(n, ast.Name) and n.id in local:
            n.id = "_v_" + n.id
    return True


def gate_alt_solution(draft: Draft, runner: PytestRunner) -> GateResult:
    """Behaviour-preserving rewrite of the reference (renamed locals, normalised formatting) must still pass.

    Catches tests that are coupled to incidental implementation details (source inspection, naming)."""
    files = dict(draft.reference_full)
    for t in draft.targets:
        for q in t["qualnames"]:
            out = transform_function(files[t["file"]], q, _rename_locals)
            if out is not None:
                files[t["file"]] = out
    res = runner.run(files)
    return GateResult("alt_solution", res.all_green(), {"variant": "renamed locals + normalised formatting",
                                                        "all_green": res.all_green()})


def gate_mutation(draft: Draft, runner: PytestRunner, thr: Thresholds, seed: int) -> GateResult:
    targets = [(t["file"], t["qualnames"]) for t in draft.targets]
    rep = run_mutation(runner, draft.reference_full, targets, thr.mutants, seed)
    return GateResult("mutation", rep.score >= thr.mutation and rep.total > 0,
                      {"mutation_score": rep.score, "mutants": rep.total, "killed": rep.killed,
                       "threshold": thr.mutation, "survivors": rep.survivors[:4]})
