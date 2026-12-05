# Evidence report - `shop@a4de32c2` (seed 1337)

- Accepted **7/8** tasks (1 rejected by gates, 0 unbuildable)
- Flaky rate on accepted tasks: **0.0**; mean mutation score **0.939**; diversity score **0.783**; distinct target files **5**
- By type: {'feature_addition': 1, 'feature_removal': 4, 'bug_injection': 2}; by difficulty: {'hard': 1, 'medium': 4, 'easy': 2}; manifest hash `eefebd21a5633ec9`

## Acceptance funnel

| Stage | Survivors |
|---|---|
| planned | 8 |
| buildable | 8 |
| sandbox_safety | 8 |
| fail_to_pass | 7 |
| pass_to_pass | 7 |
| determinism | 7 |
| leak_check | 7 |
| spec_alignment | 7 |
| anti_trivial | 7 |
| alt_solution | 7 |
| mutation | 7 |

## Rejected candidates

| Candidate | Gate | Why |
|---|---|---|
| bug:luhn_check | fail_to_pass | {"fail_to_pass": 0, "baseline_failing": 0, "reason": "no test distinguishes baseline from reference"} |

## Accepted tasks

| ID | Type | Difficulty | Mutation | Leak | Alignment |
|---|---|---|---|---|---|
| shop-add-discountregistry-register-0c42c1 | feature_addition | hard | 1.0 | 0.0 | 1.0 |
| shop-rm-calculate-tax-1a0aea | feature_removal | medium | 1.0 | 0.0 | 1.0 |
| shop-rm-order-summary-eeadd9 | feature_removal | medium | 1.0 | 0.0 | 1.0 |
| shop-rm-cart-add-751598 | feature_removal | medium | 0.857 | 0.0 | 1.0 |
| shop-rm-loyalty-points-e49994 | feature_removal | easy | 1.0 | 0.0 | 1.0 |
| shop-bug-inventory-release-af0b54 | bug_injection | easy | 0.714 | 0.022 | 1.0 |
| shop-bug-apply-percentage-da659c | bug_injection | medium | 1.0 | 0.0 | 1.0 |
