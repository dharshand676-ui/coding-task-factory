# Demo narration (about 2 minutes, matches demo.mp4 scene by scene)

Record this over `demo.mp4` (or re-render it with `python scripts/make_demo_video.py demo.mp4`).

1. **Title (0:00)** "This is Coding Task Factory: it generates real-world coding challenges from any codebase, and proves every one of them is valid."
2. **Problem (0:09)** "Most task generators stop at 'an LLM wrote a task'. But is the reference solution correct? Are the tests flaky or too weak? Does the spec leak the answer? Can you regenerate the same benchmark tomorrow? We answer all of that automatically."
3. **Pipeline (0:25)** "A repo goes through an analyzer, a seeded diversity-aware planner, and three generators: feature removal, bug injection, and feature addition. Everything then goes through nine validation gates, gets a difficulty estimate, and is packaged with evidence."
4. **Generate (0:42)** "One command on a demo shop app. Fifteen candidates, each validated. Fourteen accepted, one rejected."
5. **Task (0:50)** "Here's a generated bug-injection task: spec, interface, requirements, and the failing visible tests. Hidden tests stay with the grader."
6. **Reference fix (1:00)** "The reference fix is exactly one token, the injected bug. We normalise formatting so nothing reveals where the bug is."
7. **Gates (1:09)** "Nine gates: sandbox safety, fail-to-pass, pass-to-pass, determinism across shuffled runs, a leak check, spec-to-test alignment, an anti-trivial check, an alternative-solution check, and a mutation score of at least 70 percent."
8. **Funnel (1:24)** "The funnel shows where candidates drop out. Our format_price task was rejected: it has a single weak test, so mutants of the reference survive. Rejection is a feature."
9. **Evaluate (1:41)** "Any solution, human or AI, can be graded on the hidden tests: the unsolved repo scores zero of eleven; the reference solution scores eleven of eleven."
10. **Repeatability (1:52)** "Same seed twice produces an identical manifest hash. A different seed produces different tasks."
11. **Second repo (2:03)** "The same pipeline on a different codebase, with no code changes: eight of nine accepted."
12. **Tests + close (2:12)** "The factory itself has 26 tests, including ones proving each gate rejects the bad task it exists for. We don't just generate tasks. We prove them."

Be upfront in Q&A: difficulty labels are a static estimate unless you run `taskfactory calibrate` with real models; the alignment gate is heuristic unless the LLM judge is enabled; the Docker backend is implemented but not exercised in CI.
