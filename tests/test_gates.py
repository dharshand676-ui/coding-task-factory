"""Each gate must actually reject the kind of bad task it exists for."""
import pytest

from taskfactory.analyzer import analyze
from taskfactory.generators import build_removal
from taskfactory.pipeline import Config, process
from taskfactory.runner import PytestRunner
from taskfactory.util import sha

BODY = '''def compute(x):
    """Return x plus three, computed in two steps."""
    first = x + 1
    second = first + 2
    return second
'''
GOOD_TESTS = '''from pkg.m import compute


def test_compute_adds_three():
    assert compute(1) == 4
    assert compute(0) == 3
    assert compute(-3) == 0


def test_compute_two_steps_larger_input():
    assert compute(10) == 13
    assert compute(100) == 103
'''


def run_task(extra_tests="", body=BODY, tests=GOOD_TESTS, cfg=None):
    files = {"pkg/__init__.py": "", "pkg/m.py": body, "tests/test_m.py": tests + extra_tests}
    cands = [c for c in analyze(files) if c.qualname == "compute"]
    assert cands, "candidate not found"
    draft = build_removal(files, cands[0], "mini", sha(files, 8), 1)
    return process(draft, cfg or Config(seed=1), PytestRunner(), None)


def test_a_good_task_is_accepted():
    out = run_task()
    assert out.accepted, [g.to_dict() for g in out.gates if not g.passed]
    assert out.gate("mutation").detail["mutation_score"] >= 0.7


def test_flaky_test_is_rejected_by_determinism_gate():
    flaky = "\n\ndef test_compute_env_dependent():\n    import os\n    assert compute(1) == 4\n    assert os.environ['PYTHONHASHSEED'] == '0'\n"
    out = run_task(flaky)
    assert not out.accepted and out.failed_gate == "determinism"


def test_unsafe_test_code_is_rejected_by_sandbox_gate():
    out = run_task("\n\ndef test_compute_shell():\n    import subprocess\n    assert compute(1) == 4\n")
    assert not out.accepted and out.failed_gate == "sandbox_safety"


def test_task_with_no_distinguishing_test_is_rejected():
    out = run_task(tests="from pkg.m import compute\n\n\ndef test_import_only():\n    assert callable(compute)\n")
    assert not out.accepted and out.failed_gate == "fail_to_pass"


def test_weak_tests_are_rejected_by_mutation_gate():
    weak = "from pkg.m import compute\n\n\ndef test_compute_adds_three():\n    assert compute(1) == 4\n"
    body = BODY.replace("    return second", "    if x > 1000:\n        return second + 0\n    if x < -1000:\n        return second - 0\n    return second")
    out = run_task(body=body, tests=weak)
    assert not out.accepted and out.failed_gate == "mutation"
    assert out.gate("mutation").detail["survivors"]


def test_trivially_gameable_task_is_rejected_by_anti_trivial_gate():
    body = 'def compute(x):\n    """Do nothing useful with x."""\n    first = x + 1\n    second = first + 2\n    _ = second\n'
    tests = "from pkg.m import compute\n\n\ndef test_compute_does_nothing_useful():\n    assert compute(1) is None\n"
    out = run_task(body=body, tests=tests)
    assert not out.accepted and out.failed_gate == "anti_trivial"


def test_leaky_spec_is_rejected_by_leak_gate():
    from taskfactory.validators import gate_leak
    out = run_task()
    d = out.draft
    assert gate_leak(d, 0.2).passed
    d.spec_md += "\nHint:\n    first = x + 1\n    second = first + 2\n    return second\n"
    leaky = gate_leak(d, 0.2)
    assert not leaky.passed and leaky.detail["leak_score"] > 0.5


def test_spec_missing_an_asserted_exception_fails_alignment():
    from taskfactory.validators import gate_alignment
    body = BODY.replace('    first = x + 1', '    if x is None:\n        raise TypeError("x required")\n    first = x + 1')
    extra = "\n\ndef test_compute_rejects_none():\n    import pytest\n    with pytest.raises(TypeError):\n        compute(None)\n"
    out = run_task(extra, body=body)
    assert out.accepted, [g.to_dict() for g in out.gates if not g.passed]
    d = out.draft
    d.spec_md = d.spec_md.replace("TypeError", "an error")
    d.requirements = [r.replace("TypeError", "an error") for r in d.requirements]
    res = gate_alignment(d, d.f2p, 0.6)
    assert not res.passed and res.detail["unspecified_exceptions"]
