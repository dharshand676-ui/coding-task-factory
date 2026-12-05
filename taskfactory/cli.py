"""Command line interface: `taskfactory <command>`."""
from __future__ import annotations

import argparse
import json
import os
import sys

from .pipeline import Config, generate
from .validators import Thresholds


def _common(p):
    p.add_argument("--repo", required=True, help="path to the target repository")
    p.add_argument("--n", type=int, default=20, help="number of candidate tasks to generate")
    p.add_argument("--seed", type=int, default=1337)
    p.add_argument("--jobs", type=int, default=max(1, os.cpu_count() or 1))
    p.add_argument("--mutation-threshold", type=float, default=0.7)
    p.add_argument("--mutants", type=int, default=12, help="max mutants per task")
    p.add_argument("--leak-threshold", type=float, default=0.2)
    p.add_argument("--llm", action="store_true", help="enable optional Claude spec-polish + independent judge")
    p.add_argument("--docker", metavar="IMAGE", help="run tests in Docker (--network none) instead of local rlimit sandbox")


def _cfg(a) -> Config:
    return Config(seed=a.seed, n=a.n, jobs=a.jobs, use_llm=a.llm, docker_image=a.docker,
                  thresholds=Thresholds(mutation=a.mutation_threshold, leak=a.leak_threshold, mutants=a.mutants))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="taskfactory", description="Coding Task Factory")
    sub = ap.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("generate", help="generate + validate + package tasks")
    _common(g)
    g.add_argument("--out", required=True)

    r = sub.add_parser("repro", help="repeatability experiment (same seed x2, different seed x1)")
    _common(r)
    r.add_argument("--out", required=True)

    v = sub.add_parser("verify", help="re-validate a packaged task directory (or all tasks in a run directory)")
    v.add_argument("path")

    e = sub.add_parser("evaluate", help="grade a solution repo against a task's hidden tests")
    e.add_argument("task_dir")
    e.add_argument("--solution", required=True)

    c = sub.add_parser("calibrate", help="measure real pass@k with an LLM and compare with estimated difficulty")
    c.add_argument("run", help="output directory of a `generate` run")
    c.add_argument("--models", default=os.environ.get("FACTORY_MODEL", "claude-sonnet-5-5"),
                   help="comma-separated model names, e.g. a weak and a strong model")
    c.add_argument("--k", type=int, default=3)
    c.add_argument("--limit", type=int, default=50)

    pr = sub.add_parser("propose", help="LLM proposes a new feature bundle for a repo (needs ANTHROPIC_API_KEY)")
    pr.add_argument("--repo", required=True)
    pr.add_argument("--hint", default="")
    pr.add_argument("--repairs", type=int, default=2)

    a = ap.parse_args(argv)

    if a.cmd == "generate":
        s = generate(a.repo, a.out, _cfg(a))
        return 0 if s["counts"]["accepted"] else 1
    if a.cmd == "repro":
        from .repro import run_repro
        res = run_repro(a.repo, a.out, _cfg(a))
        print(json.dumps(res, indent=2))
        return 0 if res["same_seed_identical"] and res["different_seed_differs"] else 1
    if a.cmd == "verify":
        from .evaluate import verify_task
        dirs = [a.path] if os.path.exists(os.path.join(a.path, "task.json")) else [
            os.path.join(a.path, "tasks", d) for d in sorted(os.listdir(os.path.join(a.path, "tasks")))]
        bad = 0
        for d in dirs:
            res = verify_task(d)
            print(("OK   " if res["valid"] else "FAIL ") + res["task_id"])
            bad += not res["valid"]
        return 1 if bad else 0
    if a.cmd == "evaluate":
        from .evaluate import evaluate_solution
        res = evaluate_solution(a.task_dir, a.solution)
        print(json.dumps(res, indent=2))
        return 0 if res["resolved"] else 1
    if a.cmd == "propose":
        from .llm import LLM
        from .propose import propose_feature
        if not LLM.available():
            print("Set ANTHROPIC_API_KEY and `pip install anthropic` to use `propose`.", file=sys.stderr)
            return 2
        print("wrote", propose_feature(a.repo, LLM(), a.hint, a.repairs))
        return 0
    if a.cmd == "calibrate":
        from .calibrate import solve_task
        from .llm import LLM
        from .runner import PytestRunner
        if not LLM.available():
            print("Set ANTHROPIC_API_KEY and `pip install anthropic` to use `calibrate`.", file=sys.stderr)
            return 2
        runner = PytestRunner()
        task_dirs = [os.path.join(a.run, "tasks", d) for d in sorted(os.listdir(os.path.join(a.run, "tasks")))][: a.limit]
        results = []
        for model in a.models.split(","):
            llm = LLM(model=model.strip())
            for d in task_dirs:
                r = {"model": model.strip(), **solve_task(d, llm, runner, a.k)}
                results.append(r)
                print(r)
        with open(os.path.join(a.run, "calibration.json"), "w", encoding="utf-8") as fh:
            json.dump(results, fh, indent=2)
        by = {}
        for r in results:
            by.setdefault((r["model"], r["estimated"]), []).append(r["pass_rate"])
        for (m, lab), v in sorted(by.items()):
            print(f"{m:<22} {lab:<7} mean pass@1 = {sum(v) / len(v):.2f}  (n={len(v)})")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
