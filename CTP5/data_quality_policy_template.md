# ShopFast — Data Quality Policy (1 page)

**Version** 0.1 · **Owner** Shopast Data Owner · **Approved by the Data Council on** 04/12/2026 · **Review** every 12 months

## 1. Purpose
This policy sets minimum quality expectations so ShopFast data is fit for operational and analytical use. It addresses the payments cents incident, where a unit mismatch could make refunds and revenue appear 100 times larger or smaller than their true values.

## 2. Scope
This policy covers production data from ingestion through silver and gold datasets, including data contracts and reporting feeds. Quality gates must run before data is promoted to a downstream production tier; disposable local experiments are out of scope unless their results are published or used for decisions.

## 3. Principles
- Quality rules must reflect documented business meaning, including units, currency, grain, and allowed values.
- Critical failures must be visible and must block publication or trigger a clearly communicated containment action.
- Every production dataset has an accountable owner, a steward, and a technical custodian; checks and exceptions are documented and auditable.

## 4. Standards
| Dimension | Standard | Threshold |
|---|---|---|
| Completeness | Required keys and business-critical fields are present. | 100% for critical fields; at least 99.5% for other required fields. |
| Uniqueness | Declared primary keys identify one row at the documented grain. | 0 duplicate primary keys. |
| Validity | Critical values conform to the contract, including type, format, unit, range, and permitted values. | 100% for critical rules; any exception requires approval. |
| Timeliness | Data arrives within its published service-level agreement (SLA). | Meet the contract SLA; payments are delivered daily before 06:00 Europe/Paris, with a maximum latency of 24 hours. |

## 5. Roles (RACI)
**R** = responsible, **A** = accountable, **C** = consulted, **I** = informed.

| Activity | Owner | Steward | Custodian | Data Council |
|---|---|---|---|---|
| Define business meaning and criticality | A | R | C | I |
| Define quality rules and thresholds | A | R | C | C |
| Implement and operate automated checks | A | C | R | I |
| Triage failures and coordinate remediation | A | R | R | I; C for critical incidents |
| Approve policy exceptions | C | R | C | A |

## 6. Incident handling
Classify incidents using the [CTP 2 quality scorecard](../CTP2/quality_scorecard_template.csv). The response times below are proposed defaults; confirm them against the course severity table before policy approval.

| Severity | Example | Notify and contain |
|---|---|---|
| Critical | Wrong units or materially incorrect data in a critical report; broad outage. | Stop or quarantine affected publication. Alert the owner, steward, custodian, and Data Council within 1 hour; begin mitigation immediately. |
| High | Material quality failure with limited scope or a safe workaround. | Alert the owner, steward, and custodian within 4 business hours; agree a remediation plan within 1 business day. |
| Medium | Localized issue with limited downstream impact. | Notify the steward and owner within 1 business day; assign a fix or documented workaround within 5 business days. |
| Low | Cosmetic or low-impact issue with no material decision impact. | Record in the quality backlog within 3 business days and prioritize through normal planning. |

## 7. Procedures
- Payments contract and checks: [contracts/payments.yaml](../contracts/payments.yaml).
- Pull-request lint, data test, and breaking-change gate: [data-contracts.yml](ci_example/.github/workflows/data-contracts.yml).
- Great Expectations starting suites: [payments](../CTP2/gx_payments_starter.py) and [orders](../CTP2/gx_orders_starter.py).
- Quality measurement template: [CTP 2 quality scorecard](../CTP2/quality_scorecard_template.csv).
- Payments cents migration context: [reply to the Finance team](answer_to_finance_team.md).

## 8. Exceptions and review
The data owner submits a written exception with its scope, business reason, risk, compensating controls, and expiry date. The Data Council may approve an exception for up to 90 days; it must be recorded, reviewed before expiry, and renewed explicitly if still needed. Exceptions cannot waive legal obligations or silently change a published contract; review this policy annually and after any critical incident.
