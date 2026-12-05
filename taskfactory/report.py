"""Evidence report: acceptance funnel, rejection reasons, diversity map, difficulty distribution (HTML + Markdown)."""
from __future__ import annotations

import html
import json
import os
import re
from collections import Counter
from typing import Dict, List

from .util import sha
from .validators import GATE_ORDER


def _tokens(o) -> set:
    d = o.draft
    t = d.targets[0]
    text = f"{d.type} {t['file']} {' '.join(t['qualnames'])} {' '.join(d.requirements)}"
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text.replace("_", " ").replace("/", " ").replace(".", " "))
    return {w[:6] for w in re.findall(r"[a-z]{3,}", text.lower())}


def _dist(a: set, b: set) -> float:
    return 1 - len(a & b) / len(a | b) if (a | b) else 0.0


def build_summary(repo, repo_hash, cfg, planned, unbuildable, outcomes, seconds) -> dict:
    from .pipeline import task_record
    acc = [o for o in outcomes if o.accepted]
    rej = [o for o in outcomes if not o.accepted]
    funnel = [("planned", planned), ("buildable", len(outcomes))]
    alive = list(outcomes)
    for gate in GATE_ORDER:
        alive = [o for o in alive if o.gate(gate) is not None and o.gate(gate).passed]
        funnel.append((gate, len(alive)))
    toks = [_tokens(o) for o in acc]
    pairs = [_dist(toks[i], toks[j]) for i in range(len(toks)) for j in range(i + 1, len(toks))]
    diversity = round(sum(pairs) / len(pairs), 3) if pairs else 0.0
    scatter = []
    if len(acc) >= 3:
        a = 0
        b = max(range(len(acc)), key=lambda i: _dist(toks[a], toks[i]))
        scatter = [{"id": acc[i].task_id, "type": acc[i].draft.type, "x": round(_dist(toks[i], toks[a]), 3),
                    "y": round(_dist(toks[i], toks[b]), 3)} for i in range(len(acc))]
    mut = [o.gate("mutation").detail["mutation_score"] for o in acc]
    manifest = sorted((o.task_id, o.content_hash) for o in acc)
    return {
        "repo": repo, "repo_hash": repo_hash, "seed": cfg.seed, "llm": cfg.use_llm, "seconds": round(seconds, 1),
        "thresholds": vars(cfg.thresholds),
        "counts": {"planned": planned, "unbuildable": unbuildable, "validated": len(outcomes),
                   "accepted": len(acc), "rejected": len(rej)},
        "funnel": funnel,
        "by_type": dict(Counter(o.draft.type for o in acc)),
        "by_difficulty": dict(Counter(o.difficulty["label"] for o in acc)),
        "distinct_files": len({o.draft.targets[0]["file"] for o in acc}),
        "diversity_score": diversity, "scatter": scatter,
        "mean_mutation_score": round(sum(mut) / len(mut), 3) if mut else 0.0,
        "flaky_rate_accepted": 0.0 if all(o.gate("determinism").detail["identical"] for o in acc) else None,
        "tasks": [{"id": o.task_id, "type": o.draft.type, "difficulty": o.difficulty["label"],
                   "difficulty_score": o.difficulty["score"], "target": o.draft.targets[0]["qualnames"][0],
                   "file": o.draft.targets[0]["file"], "f2p": len(o.draft.f2p), "hidden": len(o.draft.hidden_ids),
                   "mutation": o.gate("mutation").detail["mutation_score"],
                   "leak": o.gate("leak_check").detail["leak_score"],
                   "alignment": o.gate("spec_alignment").detail["alignment"],
                   "content_hash": o.content_hash} for o in acc],
        "rejected": [{"label": o.draft.label, "type": o.draft.type, "gate": o.failed_gate,
                      "why": _why(o)} for o in rej],
        "manifest_hash": sha(manifest),
    }


def _why(o) -> str:
    g = o.gate(o.failed_gate)
    d = g.detail
    if o.failed_gate == "mutation":
        return f"mutation score {d['mutation_score']} < {d['threshold']} ({d['killed']}/{d['mutants']} killed); e.g. survivor {d['survivors'][:1]}"
    if o.failed_gate == "leak_check":
        return f"leak score {d['leak_score']} >= {d['threshold']}"
    if o.failed_gate == "spec_alignment":
        return f"alignment {d['alignment']} (unspecified exceptions: {d['unspecified_exceptions']})"
    if o.failed_gate == "anti_trivial":
        return f"trivial body `{d['best_trivial_body']}` passes {d['best_trivial_pass_fraction']:.0%} of target tests"
    return json.dumps({k: v for k, v in d.items() if k != "name"})[:160]


# ------------------------------------------------------------------------------------------ rendering
def _bars(rows: List, width=520, color="#3b6fd4") -> str:
    mx = max([v for _, v in rows] + [1])
    h = 26
    out = [f'<svg width="{width + 190}" height="{h * len(rows) + 6}" font-family="sans-serif" font-size="13">']
    for i, (k, v) in enumerate(rows):
        w = int(width * v / mx)
        out.append(f'<text x="0" y="{i * h + 18}">{html.escape(str(k))}</text>'
                   f'<rect x="150" y="{i * h + 4}" width="{max(w, 1)}" height="18" fill="{color}" rx="3"/>'
                   f'<text x="{156 + w}" y="{i * h + 18}">{v}</text>')
    return "".join(out) + "</svg>"


def _scatter(points: List[Dict]) -> str:
    if not points:
        return "<p>Not enough tasks.</p>"
    colors = {"feature_removal": "#3b6fd4", "bug_injection": "#d4533b", "feature_addition": "#2e9e5b"}
    mx = max([max(p["x"], p["y"]) for p in points] + [0.01])
    out = ['<svg width="460" height="340" font-family="sans-serif" font-size="11"><rect width="460" height="340" fill="#fafafa" stroke="#ccc"/>']
    for p in points:
        out.append(f'<circle cx="{30 + 400 * p["x"] / mx:.0f}" cy="{310 - 280 * p["y"] / mx:.0f}" r="6" '
                   f'fill="{colors[p["type"]]}" opacity="0.8"><title>{html.escape(p["id"])}</title></circle>')
    legend = "".join(f'<circle cx="{40 + i * 130}" cy="327" r="5" fill="{c}"/><text x="{50 + i * 130}" y="331">{t}</text>'
                     for i, (t, c) in enumerate(colors.items()))
    return "".join(out) + legend + "</svg>"


def write_reports(out_dir: str, s: dict) -> None:
    with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(s, fh, indent=2, sort_keys=True)
    c = s["counts"]
    funnel_rows = [(k, v) for k, v in s["funnel"]]
    rows = "".join(
        f"<tr><td>{html.escape(t['id'])}</td><td>{t['type']}</td><td>{t['difficulty']} ({t['difficulty_score']})</td>"
        f"<td>{html.escape(t['target'])}</td><td>{t['f2p']} / {t['hidden']}</td><td>{t['mutation']}</td>"
        f"<td>{t['leak']}</td><td>{t['alignment']}</td></tr>" for t in s["tasks"])
    rej = "".join(f"<tr><td>{html.escape(r['label'])}</td><td>{r['gate']}</td><td>{html.escape(r['why'])}</td></tr>"
                  for r in s["rejected"])
    repro = ""
    p = os.path.join(out_dir, "repro.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            r = json.load(fh)
        repro = (f"<h2>Repeatability</h2><p>Same seed twice: <b>{'IDENTICAL' if r['same_seed_identical'] else 'DIFFERENT'}</b> "
                 f"(manifest {r['run_a']} vs {r['run_b']}). Different seed: <b>{'different tasks' if r['different_seed_differs'] else 'same'}</b> "
                 f"({r['run_c']}).</p>")
    calib = ""
    cp = os.path.join(out_dir, "calibration.json")
    if os.path.exists(cp):
        with open(cp, encoding="utf-8") as fh:
            rows_c = json.load(fh)
        agg = {}
        for r in rows_c:
            agg.setdefault((r["model"], r["estimated"]), []).append(r["pass_rate"])
        trs = "".join(f"<tr><td>{m}</td><td>{lab}</td><td>{sum(v) / len(v):.2f}</td><td>{len(v)}</td></tr>"
                      for (m, lab), v in sorted(agg.items()))
        calib = f"<h2>Difficulty calibration (measured pass@k)</h2><table><tr><th>Model</th><th>Label</th><th>Mean pass rate</th><th>Tasks</th></tr>{trs}</table>"
    page = f"""<!doctype html><meta charset="utf-8"><title>Coding Task Factory report</title>
<style>body{{font-family:system-ui,sans-serif;max-width:1050px;margin:2em auto;padding:0 1em;color:#222}}
table{{border-collapse:collapse;width:100%;font-size:13px}}td,th{{border:1px solid #ddd;padding:5px 8px;text-align:left}}
th{{background:#f3f3f3}}.kpi{{display:inline-block;margin:0 22px 10px 0}}.kpi b{{font-size:26px;display:block}}</style>
<h1>Coding Task Factory - evidence report</h1>
<p>Repo <code>{s['repo']}@{s['repo_hash']}</code> | seed {s['seed']} | LLM stages: {s['llm']} | {s['seconds']}s | manifest <code>{s['manifest_hash']}</code></p>
<div><span class="kpi"><b>{c['accepted']}/{c['planned']}</b>accepted</span><span class="kpi"><b>{s['flaky_rate_accepted']}</b>flaky rate (accepted)</span>
<span class="kpi"><b>{s['mean_mutation_score']}</b>mean mutation score</span><span class="kpi"><b>{s['diversity_score']}</b>diversity score</span>
<span class="kpi"><b>{s['distinct_files']}</b>distinct files</span></div>
<h2>Acceptance funnel (cumulative survivors after each gate)</h2>{_bars(funnel_rows)}
<h2>Rejected tasks (rejection is a feature)</h2><table><tr><th>Candidate</th><th>Failed gate</th><th>Why</th></tr>{rej}</table>
<h2>Diversity map (distance to two anchor tasks)</h2>{_scatter(s['scatter'])}
<p>By type: {s['by_type']} | by difficulty: {s['by_difficulty']}</p>
<h2>Accepted tasks</h2><table><tr><th>ID</th><th>Type</th><th>Difficulty</th><th>Target</th><th>Fail-to-pass tests (total / hidden)</th><th>Mutation</th><th>Leak</th><th>Alignment</th></tr>{rows}</table>
{repro}{calib}"""
    with open(os.path.join(out_dir, "report.html"), "w", encoding="utf-8") as fh:
        fh.write(page)
    md = [f"# Evidence report - `{s['repo']}@{s['repo_hash']}` (seed {s['seed']})", "",
          f"- Accepted **{c['accepted']}/{c['planned']}** tasks ({c['rejected']} rejected by gates, {c['unbuildable']} unbuildable)",
          f"- Flaky rate on accepted tasks: **{s['flaky_rate_accepted']}**; mean mutation score **{s['mean_mutation_score']}**; "
          f"diversity score **{s['diversity_score']}**; distinct target files **{s['distinct_files']}**",
          f"- By type: {s['by_type']}; by difficulty: {s['by_difficulty']}; manifest hash `{s['manifest_hash']}`", "",
          "## Acceptance funnel", "", "| Stage | Survivors |", "|---|---|"]
    md += [f"| {k} | {v} |" for k, v in s["funnel"]]
    md += ["", "## Rejected candidates", "", "| Candidate | Gate | Why |", "|---|---|---|"]
    md += [f"| {r['label']} | {r['gate']} | {r['why'].replace('|', '/')} |" for r in s["rejected"]]
    md += ["", "## Accepted tasks", "", "| ID | Type | Difficulty | Mutation | Leak | Alignment |", "|---|---|---|---|---|---|"]
    md += [f"| {t['id']} | {t['type']} | {t['difficulty']} | {t['mutation']} | {t['leak']} | {t['alignment']} |" for t in s["tasks"]]
    with open(os.path.join(out_dir, "EVIDENCE.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
