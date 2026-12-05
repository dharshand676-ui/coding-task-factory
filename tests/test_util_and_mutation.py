import ast

from taskfactory.mutation import Mutator, count_mutants, make_mutant, run_mutation
from taskfactory.runner import PytestRunner
from taskfactory.util import function_body_source, replace_body, signature_of, transform_function

SRC = '''
def f(a, b=2):
    """Add things."""
    total = a + b
    if total > 3:
        return total
    return 0


class C:
    def m(self, x):
        """Doc."""
        return x * 2
'''


def test_replace_body_keeps_signature_and_docstring():
    out = replace_body(SRC, "f", "raise NotImplementedError()")
    tree = ast.parse(out)
    assert "Add things." in out and "total = a + b" not in out
    assert signature_of(out, "f") == "def f(a, b=2)"
    assert isinstance(tree.body[0].body[1], ast.Raise)


def test_replace_body_works_on_methods():
    out = replace_body(SRC, "C.m", "return None")
    assert "x * 2" not in out and "Doc." in out


def test_function_body_source_excludes_docstring():
    body = function_body_source(SRC, "f")
    assert "Add things" not in body and "total = a + b" in body


def test_transform_function_is_noop_when_fn_declines():
    assert transform_function(SRC, "f", lambda node: False) is None


def test_mutation_sites_are_counted_and_docstrings_skipped():
    n = count_mutants(SRC, "f")
    assert n >= 5  # a+b, total>3, if, return total, return 0, constants
    m = Mutator(-1)
    m.visit(ast.parse('def g():\n    """doc"""\n    return 1'))
    assert m.count + 1 == 2  # int constant + return value, docstring ignored


def test_every_mutant_differs_and_parses():
    originals = {ast.dump(ast.parse(SRC))}
    for i in range(count_mutants(SRC, "f")):
        src, desc = make_mutant(SRC, "f", i)
        assert ast.dump(ast.parse(src)) not in originals
        assert desc.startswith("f:")


def test_mutation_engine_distinguishes_strong_from_weak_tests():
    files = {"m.py": "def add(a, b):\n    return a + b\n", "tests/test_m.py": "from m import add\n\n\ndef test_x():\n    assert add(2, 2) == 4\n"}
    runner = PytestRunner()
    weak = run_mutation(runner, files, [("m.py", ["add"])], 10, 1)
    files["tests/test_m.py"] += "\n\ndef test_y():\n    assert add(1, 2) == 3\n    assert add(0, 0) == 0\n"
    strong = run_mutation(runner, files, [("m.py", ["add"])], 10, 1)
    assert strong.score >= weak.score and strong.score == 1.0
