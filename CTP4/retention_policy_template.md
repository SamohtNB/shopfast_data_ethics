# ShopFast — Data Retention Policy (draft)

**Version:** 0.1 (proposed) · **Owner:** Privacy owner / DPO · **Approved by DPO on:** Pending approval · **Review:** every 12 months

## 1. Purpose and scope
This policy implements GDPR Article 5(1)(e) storage limitation across the ShopFast PostgreSQL `raw` and `analytics` schemas, dbt marts, campaign exports, support tooling, logs and backups. These are proposed exercise periods, not a substitute for confirming the applicable accounting, consumer, employment or limitation-period rules with the DPO and Legal before production approval.

## 2. Retention schedule
| Data category | Example tables | Retention period | Starts from | Legal or business reason | Action at the end (delete / anonymise / archive) |
|---|---|---|---|---|---|
| Customer account | raw.customers, analytics.customers | While account is active; erase or minimise within 30 days of closure or a verified erasure request | Account closure / verified request | Contract administration; retain only records needed for a separate legal obligation | Delete identifiers and profile; document exceptions |
| Orders & invoices | raw.orders, raw.order_items, raw.payments | 10 years | Invoice issue date (confirm applicable statutory start date) | Accounting and tax obligations; GDPR Art. 6(1)(c), subject to Legal validation | Delete or irreversibly anonymise personal links; retain only required invoice/payment evidence; remove card suffix |
| Support tickets | raw.support_tickets | 3 years after ticket closure; shorter if no longer needed | Ticket closure | Customer-service follow-up and establishment/defence of legal claims; Art. 6(1)(f), documented balancing test | Delete free text and identifiers, or irreversibly anonymise |
| Marketing lists | raw.marketing_campaign_export, campaign platform | Until consent withdrawal, objection, or end of campaign; suppression record only as needed to honour opt-out | Withdrawal / objection / campaign end | Consent, Art. 6(1)(a), plus applicable electronic-marketing rules; stop processing promptly on withdrawal or objection | Delete campaign profile and export row; keep minimal suppression token only if Legal/DPO approves |
| Analytics aggregates | dbt marts, DuckDB file, analytics.orders | 24 months for identifiable/pseudonymous rows; truly anonymous aggregates may be retained and reviewed annually | Model build / last required use | Service and business analysis, subject to purpose and necessity review | Delete customer-level rows; retain only data demonstrated to be irreversibly anonymous |
| Logs & backups | governance.erasure_log, PostgreSQL logs, encrypted backups | Erasure evidence 12 months; security logs 12 months; rolling backups 35 days | Log creation / backup date | Accountability and security; evidence log contains no data-subject identifiers; backup rotation | Delete logs at expiry; expire backups automatically; if restored, reapply erasures before serving data |

## 3. Legal hold
Only a documented, valid legal obligation or claim may suspend deletion, and only for the data within its scope. Legal Counsel and the DPO approve a hold with a case reference, legal basis, systems/data in scope, start date, access restrictions, owner and review/expiry date; review at least monthly. Keep held data segregated and access-logged, continue deleting out-of-scope data, and release the hold promptly when its basis ends. Resume deletion and record the completion evidence. A hold is not a blanket retention exception.

## 4. Roles (RACI)
R = Responsible, A = Accountable, C = Consulted, I = Informed.

| Activity | Data owner (Sales / Finance) | DPO / Privacy | Data steward | IT / DB custodian | Legal |
|---|---|---|---|---|---|
| Define purpose and retention period | R | A | C | I | C |
| Approve schedule and legal holds | C | A | I | I | R |
| Inventory systems and update lineage | C | A | R | C | I |
| Run purge/anonymisation and backup expiry | I | A | C | R | I |
| Verify results and retain evidence | C | A | R | R | I |

## 5. Evidence
Record the approved schedule/version, system inventory, job/request reference, execution time, database role, table/action and row counts, verification outcome, exception/hold reference, and backup expiry or vendor confirmation. Keep `governance.erasure_log` free of names, email addresses, customer IDs, ticket contents and other direct or indirect identifiers. Restrict evidence access, review it annually, and delete it at its stated retention end.
