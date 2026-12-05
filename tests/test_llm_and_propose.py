import json
import os
import shutil

from taskfactory.generators import load_bundles
from taskfactory.llm import LLM
from taskfactory.propose import propose_feature

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_llm_cache_and_audit_log(tmp_path):
    calls = []
    llm = LLM(cache_dir=str(tmp_path), complete_fn=lambda p, n: calls.append(p) or "answer")
    assert llm.complete("hello") == "answer" and llm.complete("hello") == "answer"
    assert len(calls) == 1  # second call served from the content-hash cache
    log = [json.loads(line) for line in open(tmp_path / "calls.jsonl")]
    assert [r["cached"] for r in log] == [False, True] and log[0]["prompt_sha"] == log[1]["prompt_sha"]


def test_propose_feature_writes_a_loadable_bundle_after_repair(tmp_path):
    repo = tmp_path / "shop"
    shutil.copytree(os.path.join(ROOT, "demo_repos", "shop"), repo)
    b = load_bundles(str(repo))[0]
    good = {**{k: b["meta"][k] for k in ("title", "summary", "requirements", "interface", "targets")},
            "id": "coupons-copy", "stub": b["stub"], "reference": b["reference"],
            "visible_tests": b["visible"], "hidden_tests": b["hidden"]}
    broken = json.loads(json.dumps(good))
    broken["reference"] = b["stub"]  # first attempt is wrong -> must be repaired using test feedback
    answers = iter([json.dumps(broken), json.dumps(good)])
    seen = []
    llm = LLM(cache_dir=str(tmp_path / "cache"), complete_fn=lambda p, n: seen.append(p) or next(answers))
    dest = propose_feature(str(repo), llm, repairs=2, log=lambda *_: None)
    assert os.path.exists(os.path.join(dest, "feature.json"))
    assert "FAILED the reference run" in seen[1]  # failure output was fed back to the model
    assert any(x["meta"]["id"] == "coupons-copy" for x in load_bundles(str(repo)))
