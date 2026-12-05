"""A small, dependency-free mutation-testing engine (AST operators) used for the mutation-score gate."""
from __future__ import annotations

import ast
import random
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from .runner import PytestRunner
from .util import Files, transform_function

CMP_SWAP = {ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE,
            ast.GtE: ast.Gt, ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is}
BIN_SWAP = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.FloorDiv, ast.FloorDiv: ast.Mult,
            ast.Div: ast.Mult, ast.Mod: ast.FloorDiv}
BOOL_SWAP = {ast.And: ast.Or, ast.Or: ast.And}
AUG_SWAP = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.FloorDiv}


class Mutator(ast.NodeTransformer):
    """Counts mutation sites; applies exactly the `target`-th site (target=-1 only counts)."""

    def __init__(self, target: int = -1):
        self.target = target
        self.count = -1
        self.desc: Optional[str] = None

    def _hit(self, kind: str, node) -> bool:
        self.count += 1
        if self.count == self.target:
            try:
                snippet = ast.unparse(node)
            except Exception:
                snippet = "?"
            self.desc = f"{kind}: `{snippet[:70]}`"
            return True
        return False

    def visit_Expr(self, node):
        if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            return node  # docstring
        return self.generic_visit(node)

    def visit_Compare(self, node):
        self.generic_visit(node)
        for i, op in enumerate(node.ops):
            new = CMP_SWAP.get(type(op))
            if new and self._hit("comparison", node):
                node.ops[i] = new()
        return node

    def visit_BinOp(self, node):
        self.generic_visit(node)
        new = BIN_SWAP.get(type(node.op))
        if new and self._hit("arithmetic", node):
            node.op = new()
        return node

    def visit_BoolOp(self, node):
        self.generic_visit(node)
        new = BOOL_SWAP.get(type(node.op))
        if new and self._hit("boolean operator", node):
            node.op = new()
        return node

    def visit_AugAssign(self, node):
        self.generic_visit(node)
        new = AUG_SWAP.get(type(node.op))
        if new and self._hit("augmented assignment", node):
            node.op = new()
        return node

    def visit_UnaryOp(self, node):
        self.generic_visit(node)
        if isinstance(node.op, ast.Not) and self._hit("negation removal", node):
            return node.operand
        return node

    def visit_Constant(self, node):
        v = node.value
        if type(v) is bool:
            if self._hit("boolean constant", node):
                return ast.copy_location(ast.Constant(not v), node)
        elif type(v) is int:
            if self._hit("integer constant", node):
                return ast.copy_location(ast.Constant(v + 1), node)
        return node

    def visit_If(self, node):
        self.generic_visit(node)
        if self._hit("condition negation", node.test):
            node.test = ast.copy_location(ast.UnaryOp(ast.Not(), node.test), node.test)
        return node

    def visit_Return(self, node):
        self.generic_visit(node)
        if node.value is not None and not (isinstance(node.value, ast.Constant) and node.value.value is None):
            if self._hit("return value", node):
                node.value = ast.copy_location(ast.Constant(None), node.value)
        return node


def count_mutants(src: str, qualname: str) -> int:
    holder = {}

    def fn(func):
        m = Mutator(-1)
        m.visit(func)
        holder["n"] = m.count + 1
        return False

    transform_function(src, qualname, fn)
    return holder.get("n", 0)


def make_mutant(src: str, qualname: str, index: int) -> Optional[Tuple[str, str]]:
    holder = {}

    def fn(func):
        m = Mutator(index)
        m.visit(func)
        holder["desc"] = m.desc
        return m.desc is not None

    out = transform_function(src, qualname, fn)
    if out is None:
        return None
    return out, f"{qualname}: {holder['desc']}"


@dataclass
class MutationReport:
    total: int = 0
    killed: int = 0
    survivors: List[str] = field(default_factory=list)

    @property
    def score(self) -> float:
        return round(self.killed / self.total, 3) if self.total else 0.0


def run_mutation(runner: PytestRunner, files: Files, targets, max_mutants: int, seed: int,
                 timeout: int = 30) -> MutationReport:
    """targets: list of (file, [qualnames]). Samples up to max_mutants sites, seeded."""
    jobs = []
    for path, qualnames in targets:
        for q in qualnames:
            jobs += [(path, q, i) for i in range(count_mutants(files[path], q))]
    rng = random.Random(seed)
    if len(jobs) > max_mutants:
        jobs = sorted(rng.sample(jobs, max_mutants))
    report = MutationReport()
    for path, q, i in jobs:
        made = make_mutant(files[path], q, i)
        if made is None:
            continue
        mutated, desc = made
        res = runner.run({**files, path: mutated}, timeout=timeout)
        report.total += 1
        if res.timed_out or not res.all_green():
            report.killed += 1
        else:
            report.survivors.append(desc)
    return report
