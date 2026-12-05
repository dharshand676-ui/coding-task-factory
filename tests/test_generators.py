from taskfactory.generators import hide_test_functions, parse_test_id, split_tests
from taskfactory.schema import Draft

TESTS = '''import pytest


@pytest.mark.parametrize("x", [1, 2])
def test_a(x):
    assert x


def test_b():
    assert True


def test_c():
    assert 1
'''


def test_hide_test_functions_removes_decorators_too():
    out = hide_test_functions(TESTS, {"test_a", "test_c"})
    assert "test_a" not in out and "parametrize" not in out and "test_c" not in out
    assert "def test_b" in out and "import pytest" in out
    compile(out, "t.py", "exec")


def test_parse_test_id_handles_params_with_dots():
    files = {"tests/test_x.py": TESTS}
    assert parse_test_id("tests.test_x.test_a[1.5-2]", files) == ("tests/test_x.py", "test_a")
    assert parse_test_id("tests.test_x.TestK.test_a", files) is None
    assert parse_test_id("tests.test_missing.test_a", files) is None


def test_split_hides_about_half_and_is_seeded():
    files = {"tests/test_x.py": TESTS}
    ids = ["tests.test_x.test_a[1]", "tests.test_x.test_a[2]", "tests.test_x.test_b", "tests.test_x.test_c"]

    def run(seed):
        d = Draft(type="feature_removal", repo="r", repo_hash="h", seed=0, title="t", baseline_full=dict(files),
                  reference_full=dict(files), targets=[{"file": "m.py", "qualnames": ["f"]}])
        split_tests(d, ids, seed)
        return d

    a, b = run("s1"), run("s1")
    assert a.hidden_ids == b.hidden_ids and a.hidden_ids and a.visible_ids
    assert set(a.hidden_ids) | set(a.visible_ids) == set(ids)
    assert "tests/test_x.py" in a.hidden_overlay and a.hidden_overlay["tests/test_x.py"] == TESTS
