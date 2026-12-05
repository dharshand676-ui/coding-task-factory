"""Task data model."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .util import Files

TYPE_SHORT = {"feature_removal": "rm", "bug_injection": "bug", "feature_addition": "add"}


@dataclass
class Draft:
    """A candidate task before/while it goes through the validation gates."""
    type: str
    repo: str
    repo_hash: str
    seed: int
    title: str
    baseline_full: Files            # repo state the solver starts from, with ALL tests (used for validation)
    reference_full: Files           # repo with the reference solution and ALL tests
    targets: List[dict]             # [{"file": ..., "qualnames": [...]}]
    meta: dict = field(default_factory=dict)
    presplit: Optional[dict] = None  # feature_addition: {"visible": Files, "hidden": Files}
    feature: Optional[dict] = None   # feature_addition: parsed feature.json

    # filled in after the F2P/P2P gates ------------------------------------------------------
    solver_view: Optional[Files] = None
    hidden_overlay: Optional[Files] = None
    spec_md: str = ""
    requirements: List[str] = field(default_factory=list)
    interface: str = ""
    f2p: List[str] = field(default_factory=list)
    p2p: List[str] = field(default_factory=list)
    hidden_ids: List[str] = field(default_factory=list)
    visible_ids: List[str] = field(default_factory=list)

    @property
    def label(self) -> str:
        t = self.targets[0]
        return f"{TYPE_SHORT[self.type]}:{t['qualnames'][0]}"

    def changed_non_test_files(self) -> Files:
        from .util import is_test_path
        return {p: c for p, c in self.reference_full.items()
                if self.baseline_full.get(p) != c and not is_test_path(p)}
