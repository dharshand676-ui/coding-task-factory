import os
import shutil
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


@pytest.fixture(scope="session")
def textkit_run(tmp_path_factory):
    """One real end-to-end run on the second demo repo (reused by several tests)."""
    from taskfactory.pipeline import Config, generate
    out = str(tmp_path_factory.mktemp("run") / "out")
    summary = generate(os.path.join(ROOT, "demo_repos", "textkit"), out, Config(seed=7, n=5, jobs=2), log=lambda *_: None)
    return out, summary
