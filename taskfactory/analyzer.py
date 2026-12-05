"""Static analysis: find functions/methods that are good 'seams' for task generation."""
from __future__ import annotations

import ast
from dataclasses import asdict, dataclass, field
from typing import Dict, List

from .util import FuncNode, Files, docstring_node, is_test_path


@dataclass
class Candidate:
    file: str
    qualname: str
    lineno: int
    end_lineno: int
    loc: int
    complexity: int
    params: List[str]
    n_test_refs: int
    test_functions: List[str] = field(default_factory=list)

    @property
    def weight(self) -> float:
        return min(self.n_test_refs, 5) + 0.5 * min(self.complexity, 6) + 0.1 * min(self.loc, 15)

    def to_dict(self):
        return asdict(self)


def _complexity(node) -> int:
    score = 1
    for n in ast.walk(node):
        if isinstance(n, (ast.If, ast.For, ast.While, ast.IfExp, ast.ExceptHandler, ast.comprehension)):
            score += 1
        elif isinstance(n, ast.BoolOp):
            score += len(n.values) - 1
    return score


def _names_in(node) -> set:
    out = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Name):
            out.add(n.id)
        elif isinstance(n, ast.Attribute):
            out.add(n.attr)
    return out


def _test_references(files: Files) -> Dict[str, List[str]]:
    refs: Dict[str, List[str]] = {}
    for path, src in files.items():
        if not (path.endswith(".py") and is_test_path(path)):
            continue
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test"):
                for name in _names_in(node):
                    refs.setdefault(name, []).append(f"{path}::{node.name}")
    return refs


def analyze(files: Files, min_loc: int = 3) -> List[Candidate]:
    refs = _test_references(files)
    out: List[Candidate] = []
    for path in sorted(files):
        if not path.endswith(".py") or is_test_path(path) or path.endswith("__init__.py"):
            continue
        if path.startswith("."):
            continue
        try:
            tree = ast.parse(files[path])
        except SyntaxError:
            continue

        def consider(node, qual):
            if node.name.startswith("_") or docstring_node(node) is None:
                return
            body_stmts = node.body[1:]
            if not body_stmts or body_stmts[0].lineno == node.lineno:
                return
            loc = node.end_lineno - body_stmts[0].lineno + 1
            if loc < min_loc:
                return
            tests = sorted(set(refs.get(node.name, [])))
            if not tests:
                return
            out.append(Candidate(path, qual, node.lineno, node.end_lineno, loc, _complexity(node),
                                 [a.arg for a in node.args.args if a.arg != "self"], len(tests), tests))

        for node in tree.body:
            if isinstance(node, FuncNode):
                consider(node, node.name)
            elif isinstance(node, ast.ClassDef):
                for sub in node.body:
                    if isinstance(sub, FuncNode):
                        consider(sub, f"{node.name}.{sub.name}")
    return out
