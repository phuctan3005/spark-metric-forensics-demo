## 1. Executive Conclusion (Simpson's Paradox)

The overall funded_listing_rate fell from 41.04% to 22.52% (delta -18.52 pp; relative -45.13%), but this is a Simpson's reversal: `all_nonzero_groups_opposite_to_overall` is true, and `simpson_reversal_possible` is true. The total mix effect is -21.93 pp, while total performance effect is +3.4 pp. This means the observed decline is not explained by channel-level performance alone; channel mix shifted. `reconciled` is true, and `quality_gate` is PASS. Outlier sensitivity reports `extreme_count`: 0.

- `verified_fact`: Overall rate fell 18.52 pp; relative change -45.13%; reconciliation true; quality gate PASS.
- `supported_association`: Total mix effect -21.93 pp; total performance effect +3.4 pp; Simpson reversal possible.
- `business_hypothesis`: The observed decline is a statistical decomposition result, not causal proof of a single driver.
- `insufficient_evidence`: No causal attribution can be made from these aggregate metrics alone.

## 2. Stakeholder Claim Audit (U-001 & U-002)

U-001 claims `agent_marketplaces` should decrease; observed rate rose from 5.01% to 6.25% (`delta_pp`: 1.24), so `consistent`: false.

U-002 claims `docs_microtasks` should decrease; observed rate rose from 55.05% to 60.11% (`delta_pp`: 5.06), so `consistent`: false.

- `verified_fact`: Both claims are inconsistent with observed directions.
- `supported_association`: U-001 and U-002 both show observed increase despite stated decrease.
- `business_hypothesis`: Stated directions are not supported by the deterministic audit.
- `insufficient_evidence`: No further evidence is provided to resolve the discrepancy.

## 3. Action Cards (with Stop Conditions)

### Action Card 1
- **Target channel:** `agent_marketplaces`
- **Owner role:** Channel performance owner
- **Verification metric:** `agent_marketplaces` baseline_rate_pct vs comparison_rate_pct and `rate_delta_pp`
- **Expected direction:** Decrease `rate_delta_pp` toward zero or negative
- **Stop condition:** If `rate_delta_pp` remains positive or `consistent` remains false for U-001, halt channel-level intervention.

### Action Card 2
- **Target channel:** `docs_microtasks`
- **Owner role:** Docs microtasks channel owner
- **Verification metric:** `docs_microtasks` baseline_rate_pct vs comparison_rate_pct and `rate_delta_pp`
- **Expected direction:** Decrease `rate_delta_pp` toward zero or negative
- **Stop condition:** If `rate_delta_pp` remains positive or `consistent` remains false for U-002, halt channel-level intervention.

## 4. Human Review Boundaries & Limitations

These findings are deterministic metric-forensics outputs from `metric-forensics v20260822.052744` with `data_sha256`: `945eff0bc1870487...`. They decompose observed rate change into mix and performance effects, but do not establish causation. Stakeholder claims U-001 and U-002 are audited only against observed directions; no causal inference is claimed. The final response uses only numbers from the Verified JSON.
