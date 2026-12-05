# Evidence report - `shop@a4de32c2` (seed 1337)

- Accepted **14/15** tasks (1 rejected by gates, 0 unbuildable)
- Flaky rate on accepted tasks: **0.0**; mean mutation score **0.945**; diversity score **0.773**; distinct target files **6**
- By type: {'feature_addition': 1, 'feature_removal': 8, 'bug_injection': 5}; by difficulty: {'hard': 1, 'medium': 8, 'easy': 5}; manifest hash `8cf5c29ed5f79470`

## Acceptance funnel

| Stage | Survivors |
|---|---|
| planned | 15 |
| buildable | 15 |
| sandbox_safety | 15 |
| fail_to_pass | 15 |
| pass_to_pass | 15 |
| determinism | 15 |
| leak_check | 15 |
| spec_alignment | 15 |
| anti_trivial | 15 |
| alt_solution | 15 |
| mutation | 14 |

## Rejected candidates

| Candidate | Gate | Why |
|---|---|---|
| bug:format_price | mutation | mutation score 0.625 < 0.7 (5/8 killed); e.g. survivor ['format_price: integer constant: `0`'] |

## Accepted tasks

| ID | Type | Difficulty | Mutation | Leak | Alignment |
|---|---|---|---|---|---|
| shop-add-discountregistry-register-0c42c1 | feature_addition | hard | 1.0 | 0.0 | 1.0 |
| shop-rm-calculate-tax-1a0aea | feature_removal | medium | 1.0 | 0.0 | 1.0 |
| shop-rm-order-summary-eeadd9 | feature_removal | medium | 1.0 | 0.0 | 1.0 |
| shop-rm-cart-add-751598 | feature_removal | medium | 0.857 | 0.0 | 1.0 |
| shop-rm-loyalty-points-e49994 | feature_removal | easy | 1.0 | 0.0 | 1.0 |
| shop-rm-inventory-release-3ae106 | feature_removal | easy | 0.714 | 0.0 | 1.0 |
| shop-rm-validate-postal-code-0d9201 | feature_removal | easy | 1.0 | 0.0 | 1.0 |
| shop-rm-cart-remove-4b4fdf | feature_removal | easy | 1.0 | 0.0 | 1.0 |
| shop-rm-luhn-check-250f9d | feature_removal | medium | 1.0 | 0.0 | 1.0 |
| shop-bug-shipping-cost-9cfb65 | bug_injection | medium | 1.0 | 0.0 | 1.0 |
| shop-bug-inventory-add-stock-b52322 | bug_injection | medium | 0.8 | 0.031 | 1.0 |
| shop-bug-inventory-reserve-e5aeed | bug_injection | easy | 0.857 | 0.0 | 1.0 |
| shop-bug-bulk-discount-f00034 | bug_injection | medium | 1.0 | 0.07 | 1.0 |
| shop-bug-apply-percentage-da659c | bug_injection | medium | 1.0 | 0.0 | 1.0 |
