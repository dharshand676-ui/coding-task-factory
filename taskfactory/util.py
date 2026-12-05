"""Shared helpers: repo loading, hashing, and AST source surgery."""
from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import textwrap
from typing import Callable, Dict, Optional, Tuple

Files = Dict[str, str]

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".factory", ".venv", "venv", "node_modules", ".mypy_cache"}
TEXT_EXT = {".py", ".md", ".txt", ".json", ".cfg", ".ini", ".toml", ".yaml", ".yml"}


def load_repo(root: str) -> Files:
    """Read all text files of a repo into a {relative_path: content} dict (sorted, deterministic)."""
    files: Files = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for fn in sorted(filenames):
            if os.path.splitext(fn)[1] not in TEXT_EXT:
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            with open(full, encoding="utf-8") as fh:
                files[rel] = fh.read()
    return files


def write_files(files: Files, dest: str) -> None:
    for rel, content in files.items():
        path = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)


def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha(obj, n: int = 16) -> str:
    data = obj if isinstance(obj, str) else canonical(obj)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()[:n]


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def is_test_path(path: str) -> bool:
    base = os.path.basename(path)
    return (path.startswith("tests/") or "/tests/" in path or base.startswith("test_")
            or base.endswith("_test.py") or base == "conftest.py")


# ----------------------------------------------------------------------------- AST surgery
FuncNode = (ast.FunctionDef, ast.AsyncFunctionDef)


def find_function(tree: ast.AST, qualname: str):
    """Locate `func` or `Class.method` in a module tree."""
    nodes = tree.body  # type: ignore[attr-defined]
    node = None
    for part in qualname.split("."):
        node = next((n for n in nodes if isinstance(n, FuncNode + (ast.ClassDef,)) and n.name == part), None)
        if node is None:
            return None
        nodes = node.body
    return node


def node_span(node) -> Tuple[int, int]:
    start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
    return start, node.end_lineno


def docstring_node(node):
    first = node.body[0]
    if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
        return first
    return None


def replace_body(src: str, qualname: str, body_text: str) -> str:
    """Replace a function body with `body_text`, keeping signature, decorators and docstring."""
    node = find_function(ast.parse(src), qualname)
    lines = src.split("\n")
    doc = docstring_node(node)
    first = node.body[0]
    start = (doc.end_lineno + 1) if doc is not None else first.lineno
    indent = " " * first.col_offset
    new_body = [indent + ln for ln in body_text.split("\n")]
    return "\n".join(lines[: start - 1] + new_body + lines[node.end_lineno:])


def transform_function(src: str, qualname: str, fn: Callable[[ast.AST], Optional[bool]]) -> Optional[str]:
    """Apply `fn` to the parsed function segment; splice the re-rendered segment back into `src`.

    `fn` returns False/None when nothing changed (then None is returned and nothing is unparsed).
    """
    tree = ast.parse(src)
    node = find_function(tree, qualname)
    if node is None:
        return None
    start, end = node_span(node)
    lines = src.split("\n")
    segment = textwrap.dedent("\n".join(lines[start - 1:end]))
    seg_tree = ast.parse(segment)
    if not fn(seg_tree.body[0]):
        return None
    ast.fix_missing_locations(seg_tree)
    rendered = ast.unparse(seg_tree).split("\n")
    indent = " " * node.col_offset
    rendered = [indent + ln if ln.strip() else ln for ln in rendered]
    return "\n".join(lines[: start - 1] + rendered + lines[end:])


def function_body_source(src: str, qualname: str) -> str:
    """Source of a function body without signature or docstring."""
    node = find_function(ast.parse(src), qualname)
    doc = docstring_node(node)
    stmts = node.body[1:] if doc is not None else node.body
    if not stmts:
        return ""
    return "\n".join(ast.get_source_segment(src, s) or "" for s in stmts)


def signature_of(src: str, qualname: str) -> str:
    node = find_function(ast.parse(src), qualname)
    args = ast.unparse(node.args)
    ret = f" -> {ast.unparse(node.returns)}" if node.returns is not None else ""
    return f"def {node.name}({args}){ret}"
