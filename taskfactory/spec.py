"""Spec writer: turns a verified draft into requirements, interface and a markdown task statement.

Deterministic by default (derived from docstrings, signatures and raised exceptions). Never includes the
reference implementation. Optional LLM polishing is applied afterwards and still has to pass the leak gate.
"""
from __future__ import annotations

import ast
import re
from typing import List

from .schema import Draft
from .util import find_function, signature_of, docstring_node


def humanize(test_id: str) -> str:
    name = test_id.split("[", 1)[0].rsplit(".", 1)[-1]
    name = re.sub(r"^test_?", "", name).replace("_", " ").strip()
    return (name[:1].upper() + name[1:]) if name else test_id


def raised_exceptions(src: str, qualname: str) -> List[str]:
    node = find_function(ast.parse(src), qualname)
    names = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Raise) and n.exc is not None:
            exc = n.exc.func if isinstance(n.exc, ast.Call) else n.exc
            if isinstance(exc, ast.Name) and exc.id != "NotImplementedError":
                names.add(exc.id)
    return sorted(names)


def _sentences(text: str) -> List[str]:
    parts = re.split(r"(?<=[.!?])\s+", " ".join(text.split()))
    return [p.strip() for p in parts if p.strip()]


def build_spec(draft: Draft, baseline_messages: dict) -> None:
    ref = draft.reference_full
    if draft.type == "feature_addition":
        meta = draft.feature
        draft.requirements = list(meta["requirements"])
        draft.interface = meta["interface"]
        intro = meta["summary"]
        sections = []
    else:
        target = draft.targets[0]
        src, q = ref[target["file"]], target["qualnames"][0]
        node = find_function(ast.parse(src), q)
        doc = ast.get_docstring(node) or ""
        reqs = _sentences(doc)
        for exc in raised_exceptions(src, q):
            reqs.append(f"Raise `{exc}` for invalid input, as described above.")
        draft.requirements = reqs
        draft.interface = signature_of(src, q)
        if draft.type == "feature_removal":
            intro = (f"The body of `{q}` in `{target['file']}` has been removed and replaced with a "
                     f"`NotImplementedError` stub. Re-implement it so that it behaves as documented.")
        else:
            intro = (f"`{q}` in `{target['file']}` contains a bug: it no longer behaves as documented. "
                     f"Find and fix it without changing the public interface.")
        sections = []

    vis = sorted({humanize(t) for t in draft.visible_ids})
    lines = [f"# {draft.title}", "", f"**Repository:** `{draft.repo}` (snapshot `{draft.repo_hash}`)  ",
             f"**Task type:** {draft.type.replace('_', ' ')}", "", "## Background", "", intro, "",
             "## Interface (must be kept)", "", "```python", draft.interface, "```", "", "## Requirements", ""]
    lines += [f"{i}. {r}" for i, r in enumerate(draft.requirements, 1)]
    if draft.type == "bug_injection" and draft.visible_ids:
        lines += ["", "## Observed failures", "", "These visible tests currently fail:", ""]
        for tid in draft.visible_ids[:6]:
            msg = baseline_messages.get(tid, "")
            lines.append(f"- `{tid.split('.')[-1]}`" + (f" - {msg.splitlines()[0][:100]}" if msg else ""))
    elif vis:
        lines += ["", "## Behaviours covered by the visible tests", ""] + [f"- {v}" for v in vis]
    if draft.hidden_ids:
        lines += ["", "Additional hidden tests exercise edge cases of the requirements above."]
    lines += ["", "## Rules", "",
              "- Do not modify existing tests; hidden tests are restored before grading.",
              "- Use only the Python standard library and modules already in the repository.",
              "- All previously passing tests must keep passing."]
    draft.spec_md = "\n".join(lines) + "\n"
