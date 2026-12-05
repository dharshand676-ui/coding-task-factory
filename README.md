# Coding Task Factory

A reusable system that **creates, tests and validates real-world coding challenges** from an existing codebase, to evaluate AI coding ability.
Most task generators stop at "an LLM wrote a task". This one **proves** each task is valid, deterministic, non-leaky and well tested, and it shows you the tasks it rejects.

## Pipeline

```mermaid
flowchart LR
  R[Repo] --> A[Analyzer<br/>AST seams + test refs] --> S[Seeder<br/>seeded, diversity-aware]
  S --> G1[Feature removal]:::g
  S --> G2[Bug injection]:::g
  S --> G3[Feature addition]:::g
  G1 & G2 & G3 --> V{{9 validation gates}} --> C[Difficulty estimate] --> P[Package + evidence report]
  classDef g fill:#e8f0ff
```

| Mode | How the task is made | Why the reference is trustworthy |
|---|---|---|
| Feature removal | Function body replaced by a stub (signature and docstring kept) | The original code is the reference; the repo's tests are ground truth |
| Bug injection | One seeded AST mutation (whole file normalised so formatting does not reveal the bug) | The original code is the fix |
| Feature addition | Reviewed feature bundles in `.factory/features/<name>/` (spec, stub, reference, visible and hidden tests). `propose` can create bundles with Claude and repairs them from test failures | Must pass every gate before it is accepted |

## Validation gates (a task needs all nine)

1. **sandbox_safety**: static scan (no subprocess, sockets, eval, `os.system`...), then execution with rlimits, scrubbed env, timeout and a socket-blocking plugin (Docker `--network none` backend optional)
2. **fail_to_pass**: target tests fail on the baseline and pass on the reference
3. **pass_to_pass**: nothing that passed before regresses; reference is fully green
4. **determinism**: 5 shuffled runs with different hash seeds must give identical results (rejects flaky tests)
5. **leak_check**: 4-gram overlap between spec/stub and the reference body must be below 0.2
6. **spec_alignment**: tests map to the spec, requirements map to tests, every exception type a test asserts is named in the spec (heuristic; optional independent LLM judge)
7. **anti_trivial**: stub bodies like `return None` / `0` / `[]` / `True` / `False` must not pass all target tests
8. **alt_solution**: a behaviour-preserving rewrite of the reference (renamed locals, normalised formatting) must still pass, so tests are not coupled to incidental details
9. **mutation**: tests must kill at least 70% of AST mutants of the reference (built-in mutation engine)

Hidden tests: about half of the fail-to-pass tests are removed from the solver's repo and restored at grading time.

## Quick start

```bash
pip install -e .            # needs Python 3.9+, pytest
python -m taskfactory generate --repo demo_repos/shop --out out --n 15 --seed 1337
open out/report.html        # funnel, rejections, diversity map
python -m taskfactory verify out                       # re-validate every packaged task from disk
python -m taskfactory repro --repo demo_repos/shop --out out_repro --n 8   # repeatability experiment
python -m taskfactory evaluate out/tasks/<task_id> --solution <dir>        # grade any solution
python -m taskfactory generate --repo demo_repos/textkit --out out_tk      # a second repo, no code changes
```

Optional (needs `pip install anthropic` and `ANTHROPIC_API_KEY`): `--llm` (spec polish + independent judge),
`propose --repo ...` (LLM invents a feature, repaired against its own reference tests),
`calibrate out --models <weak>,<strong> --k 3` (measured pass@k per difficulty label). All LLM calls use temperature 0, are cached and logged by content hash.

## Packaged task layout

```
tasks/<id>/ TASK.md  task.json  solver_repo/  hidden_tests/  reference/  reference.diff
```
`task.json` records type, difficulty, requirements, interface, fail-to-pass / pass-to-pass ids and every gate's evidence.

## Evidence (committed in `examples/`)

| Repo | Planned | Accepted | Rejected |
|---|---|---|---|
| shop | 15 | 14 | `format_price` (bug): mutation gate, one weak test |
| textkit | 9 | 8 | `chunk` (removal): mutation gate |

- **Repeatability** (`examples/repro_shop/repro.json`): same seed twice gives identical manifest `eefebd21a5633ec9`; seed+1 gives `f721d8c7b74cb2ac`.
- **Reliability**: accepted tasks have 0 flaky runs; all re-verify from disk.
- **Generality**: two repos, same code. **Diversity**: score and map in each `report.html`.
- Demo video: <ADD YOUR YOUTUBE/DRIVE LINK HERE> (narration script: `DEMO_NARRATION.md`; the video was rendered with `python scripts/make_demo_video.py demo.mp4 --voice`, which needs `pip install kokoro-onnx soundfile` plus the Kokoro model files from the kokoro-onnx GitHub releases; without `--voice` it renders a silent subtitled video)
- 26 self-tests (`pytest`), including tests that each gate rejects the bad task it exists for.

## Honest limitations

- Difficulty labels are a static estimate (size, complexity, tests, task type) until you run `calibrate` with real models.
- Alignment is heuristic unless the LLM judge is enabled. LLM stages are tested with a fake model, not live.
- Docker backend implemented but not exercised in CI. Generators and runner support Python only; other languages need a runner adapter.
- Mutation score is sampled (12 mutants per task by default) and may count equivalent mutants as survivors.
