import json
import os

from taskfactory.evaluate import evaluate_solution, verify_task
from taskfactory.pipeline import Config, generate
from taskfactory.util import load_repo, write_files

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_run_produces_accepted_tasks_and_artifacts(textkit_run):
    out, summary = textkit_run
    assert summary["counts"]["accepted"] >= 3
    for f in ("report.html", "EVIDENCE.md", "summary.json", "run.db"):
        assert os.path.exists(os.path.join(out, f))
    tid = summary["tasks"][0]["id"]
    for f in ("task.json", "TASK.md", "reference.diff", "solver_repo", "hidden_tests", "reference"):
        assert os.path.exists(os.path.join(out, "tasks", tid, f))


def test_every_accepted_task_passes_all_gates(textkit_run):
    out, summary = textkit_run
    for t in summary["tasks"]:
        rec = json.load(open(os.path.join(out, "tasks", t["id"], "task.json")))
        assert all(g["passed"] for g in rec["validation"].values())
        assert set(rec["validation"]) >= {"fail_to_pass", "pass_to_pass", "determinism", "leak_check", "mutation"}


def test_packaged_tasks_reverify_from_disk(textkit_run):
    out, summary = textkit_run
    res = verify_task(os.path.join(out, "tasks", summary["tasks"][0]["id"]))
    assert res["valid"]


def test_solver_never_sees_hidden_tests(textkit_run):
    out, summary = textkit_run
    for t in summary["tasks"]:
        root = os.path.join(out, "tasks", t["id"])
        solver, hidden = load_repo(os.path.join(root, "solver_repo")), load_repo(os.path.join(root, "hidden_tests"))
        rec = json.load(open(os.path.join(root, "task.json")))
        for tid in rec["tests"]["fail_to_pass_hidden"]:
            func = tid.split("[")[0].rsplit(".", 1)[-1]
            assert not any(f"def {func}(" in src for p, src in solver.items() if p in hidden), func


def test_evaluate_distinguishes_unsolved_from_solved(textkit_run, tmp_path):
    out, summary = textkit_run
    root = os.path.join(out, "tasks", summary["tasks"][0]["id"])
    write_files(load_repo(os.path.join(root, "solver_repo")), str(tmp_path))
    assert not evaluate_solution(root, str(tmp_path))["resolved"]
    write_files(load_repo(os.path.join(root, "reference")), str(tmp_path))
    assert evaluate_solution(root, str(tmp_path))["resolved"]


def test_same_seed_reproduces_identical_manifest(textkit_run, tmp_path):
    out, summary = textkit_run
    again = generate(os.path.join(ROOT, "demo_repos", "textkit"), str(tmp_path / "again"), Config(seed=7, n=5, jobs=2),
                     log=lambda *_: None)
    assert again["manifest_hash"] == summary["manifest_hash"]
    assert [t["content_hash"] for t in again["tasks"]] == [t["content_hash"] for t in summary["tasks"]]
