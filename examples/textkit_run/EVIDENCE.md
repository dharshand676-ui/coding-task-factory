# Evidence report - `textkit@e3c5f530` (seed 1337)

- Accepted **8/9** tasks (1 rejected by gates, 0 unbuildable)
- Flaky rate on accepted tasks: **0.0**; mean mutation score **0.975**; diversity score **0.868**; distinct target files **3**
- By type: {'feature_addition': 1, 'feature_removal': 7}; by difficulty: {'hard': 1, 'easy': 7}; manifest hash `0883f2cfc2f845a1`

## Acceptance funnel

| Stage | Survivors |
|---|---|
| planned | 9 |
| buildable | 9 |
| sandbox_safety | 9 |
| fail_to_pass | 9 |
| pass_to_pass | 9 |
| determinism | 9 |
| leak_check | 9 |
| spec_alignment | 9 |
| anti_trivial | 9 |
| alt_solution | 9 |
| mutation | 8 |

## Rejected candidates

| Candidate | Gate | Why |
|---|---|---|
| rm:chunk | mutation | mutation score 0.667 < 0.7 (4/6 killed); e.g. survivor ['chunk: integer constant: `0`'] |

## Accepted tasks

| ID | Type | Difficulty | Mutation | Leak | Alignment |
|---|---|---|---|---|---|
| textkit-add-parse-duration-b763c6 | feature_addition | hard | 1.0 | 0.0 | 1.0 |
| textkit-rm-slugify-d3a45f | feature_removal | easy | 0.8 | 0.0 | 1.0 |
| textkit-rm-rolling-window-7cde50 | feature_removal | easy | 1.0 | 0.024 | 1.0 |
| textkit-rm-unique-ordered-2c845e | feature_removal | easy | 1.0 | 0.0 | 1.0 |
| textkit-rm-truncate-words-c2bb87 | feature_removal | easy | 1.0 | 0.0 | 1.0 |
| textkit-rm-word-frequencies-31b4b6 | feature_removal | easy | 1.0 | 0.0 | 1.0 |
| textkit-rm-flatten-25362e | feature_removal | easy | 1.0 | 0.0 | 1.0 |
| textkit-rm-snake-to-camel-17b8bd | feature_removal | easy | 1.0 | 0.0 | 1.0 |
