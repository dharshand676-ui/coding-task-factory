"""Task generators: feature removal, bug injection, feature addition (from reviewed feature bundles or LLM)."""
from __future__ import annotations

import ast
import json
import os
import random
from typing import List, Optional

from .analyzer import Candidate
from .mutation import count_mutants, make_mutant
from .schema import Draft
from .util import Files, load_repo, is_test_path, replace_body


def build_removal(files: Files, cand: Candidate, repo: str, repo_hash: str, seed: int) -> Optional[Draft]:
    """Delete a function body (keep signature + docstring). The original code is the reference solution."""
    stub = replace_body(files[cand.file], cand.qualname, f'raise NotImplementedError("TODO: implement {cand.qualname}")')
    return Draft(type="feature_removal", repo=repo, repo_hash=repo_hash, seed=seed,
                 title=f"Implement `{cand.qualname}`",
                 baseline_full={**files, cand.file: stub}, reference_full=dict(files),
                 targets=[{"file": cand.file, "qualnames": [cand.qualname]}],
                 meta={"candidate": cand.to_dict()})


def build_bug(files: Files, cand: Candidate, repo: str, repo_hash: str, seed: int) -> Optional[Draft]:
    """Inject one AST-level bug (seeded). The original code is the reference fix.

    The whole file is normalised with ast.unparse in BOTH baseline and reference, so the only difference between
    them is the injected bug (no formatting 'tell' that reveals where the bug is)."""
    normalised = ast.unparse(ast.parse(files[cand.file])) + "\n"
    n = count_mutants(normalised, cand.qualname)
    if n == 0:
        return None
    rng = random.Random(f"{seed}:{cand.file}:{cand.qualname}")
    idx = rng.randrange(n)
    made = make_mutant(normalised, cand.qualname, idx)
    if made is None:
        return None
    mutated, desc = made
    return Draft(type="bug_injection", repo=repo, repo_hash=repo_hash, seed=seed,
                 title=f"Fix the bug in `{cand.qualname}`",
                 baseline_full={**files, cand.file: mutated}, reference_full={**files, cand.file: normalised},
                 targets=[{"file": cand.file, "qualnames": [cand.qualname]}],
                 meta={"candidate": cand.to_dict(), "injected_bug": desc, "mutation_index": idx})


# ---------------------------------------------------------------------------------- feature bundles
def load_bundles(repo_path: str) -> List[dict]:
    """Feature bundles live in <repo>/.factory/features/<name>/ (feature.json, stub/, reference/, visible_tests/, hidden_tests/)."""
    root = os.path.join(repo_path, ".factory", "features")
    bundles = []
    if not os.path.isdir(root):
        return bundles
    for name in sorted(os.listdir(root)):
        d = os.path.join(root, name)
        meta_path = os.path.join(d, "feature.json")
        if not os.path.exists(meta_path):
            continue
        with open(meta_path, encoding="utf-8") as fh:
            meta = json.load(fh)
        bundles.append({
            "dir": d, "meta": meta,
            "stub": load_repo(os.path.join(d, "stub")),
            "reference": load_repo(os.path.join(d, "reference")),
            "visible": load_repo(os.path.join(d, "visible_tests")),
            "hidden": load_repo(os.path.join(d, "hidden_tests")),
        })
    return bundles


def build_addition(files: Files, bundle: dict, repo: str, repo_hash: str, seed: int) -> Draft:
    meta = bundle["meta"]
    tests = {**bundle["visible"], **bundle["hidden"]}
    return Draft(type="feature_addition", repo=repo, repo_hash=repo_hash, seed=seed, title=meta["title"],
                 baseline_full={**files, **bundle["stub"], **tests},
                 reference_full={**files, **bundle["reference"], **tests},
                 targets=meta["targets"], meta={"feature_id": meta["id"]},
                 presplit={"visible": bundle["visible"], "hidden": bundle["hidden"]}, feature=meta)


# ---------------------------------------------------------------------------------- hidden-test split
def parse_test_id(test_id: str, files: Files):
    """'tests.test_x.test_name[param]' -> ('tests/test_x.py', 'test_name') if it is a top-level test function."""
    head = test_id.split("[", 1)[0]
    if "." not in head:
        return None
    module, func = head.rsplit(".", 1)
    path = module.replace(".", "/") + ".py"
    if path not in files:
        return None
    tree = ast.parse(files[path])
    if any(isinstance(n, ast.FunctionDef) and n.name == func for n in tree.body):
        return path, func
    return None


def hide_test_functions(src: str, names: set) -> str:
    tree = ast.parse(src)
    lines = src.split("\n")
    spans = []
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name in names:
            start = min([n.lineno] + [d.lineno for d in n.decorator_list])
            spans.append((start, n.end_lineno))
    for start, end in sorted(spans, reverse=True):
        del lines[start - 1:end]
        # collapse blank lines left behind
    out = "\n".join(lines)
    while "\n\n\n\n" in out:
        out = out.replace("\n\n\n\n", "\n\n\n")
    return out


def split_tests(draft: Draft, f2p_ids: List[str], seed_key: str) -> None:
    """Hide about half of the fail-to-pass tests from the solver (kept for evaluation)."""
    if draft.presplit is not None:  # feature addition: bundle already separates visible/hidden test files
        base_no_hidden = {p: c for p, c in draft.baseline_full.items() if p not in draft.presplit["hidden"]}
        draft.solver_view = base_no_hidden
        draft.hidden_overlay = dict(draft.presplit["hidden"])
        hidden_paths = set(draft.presplit["hidden"])
        draft.hidden_ids = sorted(t for t in f2p_ids if _path_of(t) in hidden_paths)
        draft.visible_ids = sorted(set(f2p_ids) - set(draft.hidden_ids))
        return
    by_func = {}
    for tid in f2p_ids:
        parsed = parse_test_id(tid, draft.reference_full)
        if parsed:
            by_func.setdefault(parsed, []).append(tid)
    funcs = sorted(by_func)
    n_hide = max(1, len(funcs) // 2) if len(funcs) >= 2 else 0
    rng = random.Random(seed_key)
    chosen = set(rng.sample(funcs, n_hide)) if n_hide else set()
    hide_by_file = {}
    for path, func in chosen:
        hide_by_file.setdefault(path, set()).add(func)
    view = dict(draft.baseline_full)
    overlay = {}
    for path, names in hide_by_file.items():
        view[path] = hide_test_functions(draft.baseline_full[path], names)
        overlay[path] = draft.reference_full[path]
    draft.solver_view, draft.hidden_overlay = view, overlay
    draft.hidden_ids = sorted(t for k in chosen for t in by_func[k])
    draft.visible_ids = sorted(set(f2p_ids) - set(draft.hidden_ids))


def _path_of(test_id: str) -> str:
    return test_id.split("[", 1)[0].rsplit(".", 1)[0].replace(".", "/") + ".py"
