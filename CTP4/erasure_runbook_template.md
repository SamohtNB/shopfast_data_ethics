# Erasure runbook — request DSAR-2026-014

**Deadline:** 1 January 2027 (one month from receipt on 1 December 2026; GDPR art. 12.3)
**Owner of the decision:** Privacy owner / DPO (name and approval date to be recorded)
**DPO informed on:** To be recorded before operational use
**Executed by (custodian):** `shopfast_admin` in the local training database; execution date recorded in `governance.erasure_log`

## 1. Identify the person (all accounts!)
| System / table | How we searched | IDs found |
|---|---|---|
| raw.customers | Anchor account `10423`, then exact match on `lower(trim(email))` | `10423`, `11233` (same normalized email) |

## 2. Inventory of her data (use lineage from CTP 3 + your inventory from the CM 2 lab)
| Where | What | Action: DELETE / ANONYMISE / KEEP | Legal reason if kept | Rows |
|---|---|---|---|---|
| raw.customers | Account/profile fields for both matching accounts | DELETE | None | 2 |
| raw.orders | Nine orders; remove the customer link, keep accounting/order facts | ANONYMISE | Invoice/accounting records: retain for 10 years as required by the exercise; restrict to Finance | 9 |
| raw.order_items | Fifteen order lines, no direct customer fields | KEEP with order record | Same invoice/accounting retention; purge when the related invoice expires | 15 |
| raw.payments | Nine payments; clear `card_last4` where present (5 rows), retain minimal transaction facts linked to anonymised orders | ANONYMISE | Payment/accounting evidence: same 10-year period; no full card data is retained | 9 |
| raw.support_tickets | Two tickets, including free text and agent notes | DELETE whole tickets | None; do not retain text extracts | 2 |
| raw.marketing_campaign_export | One matching campaign row | DELETE and suppress from future campaigns | Consent withdrawn / objection recorded in campaign suppression controls without retaining campaign profile | 1 |
| analytics.customers / analytics.orders | Two customer rows and nine linked order rows | DELETE customer rows; null order customer links | Customer rows have no retention need; order facts follow the accounting schedule | 2 / 9 |
| dbt DuckDB file and rebuilt marts | `dim_customers` and `fct_orders` | Deleted 2 customer rows; nulled 9 order links | Only anonymised aggregates may remain | 2 / 9 |
| CSV files and derived exports | Local source/derived CSV copies; includes CTP2 cleaned customers and CTP4 redacted tickets/scan findings | Deleted account, ticket and campaign rows; nulled 9 order links; cleared 5 card suffixes; retained 15 order lines | Keep only minimum invoice/accounting facts under the 10-year schedule | Local copies cleaned; external exports/vendors still require verification |
| DSAR request document | Original message contained contact details and postal address | Redacted identifiers in the repository copy; retain any operational evidence under restricted access only | Accountability/legal claims; minimise to request reference and verification metadata | Repository copy redacted |
| Backups and logs | Backups may contain pre-erasure copies; the audit log records table/action/count only | Let encrypted rolling backups expire within 35 days; restrict and document any restore/replay; retain the non-PII audit log for 12 months | Backup rotation and security evidence; restore must reapply erasure before access | Verify backup inventory |

The SQL script handles the local PostgreSQL `raw` and `analytics` schemas. Local CSV copies and the dbt DuckDB tables were also cleaned. External campaign systems, other file copies, and backups require the separate operational checks above; do not report those as completed based on the local checks alone.

## 3. Execution (SQL file name, date, who)

`CTP4/erase_10423.sql` was executed once against the local training database on 2 December 2026 at 18:20 UTC by `shopfast_admin`. It discovered both accounts, removed the account, support-ticket and marketing rows, anonymised invoice/order links and cleared the five present card suffixes. The two DuckDB customer rows and nine links were also removed/anonymised; local CSV copies were cleaned. The in-transaction verification passed and the audit log contains seven table/action counts. This is a one-shot script: the source anchor was removed, so it intentionally aborts if rerun. DPO approval, backup reference and external-system results remain to be recorded before treating this as a completed operational request.

## 4. Verification (queries proving nothing is left, Presidio re-scan)

The SQL transaction checks there are no remaining target account rows in `raw.customers` or `analytics.customers`, no customer links in `raw.orders` or `analytics.orders`, no associated support or marketing rows, and no card suffix on related payments. Post-commit queries confirmed zero residual account rows, order links, tickets and campaign rows; all nine invoice orders remain and zero linked card suffixes remain. The audit log records 2 customer rows, 2 tickets, 1 campaign row, 9 raw order links, 5 card suffixes removed, 9 analytics order links and 2 analytics customer rows. The dbt DuckDB tables and local CSV copies were checked and cleaned. Presidio was rerun on the remaining support tickets; the regenerated findings and redacted output contain neither ticket `30421` nor `30422`. Verify external vendors and backups separately.

## 5. Answer to the customer (5 lines: what was deleted, what is kept and why, until when)

**Draft — do not send until external copies, marketing suppression, backups and DPO review are confirmed.**

Bonjour Camille, nous avons supprimé les deux comptes retrouvés grâce à l’adresse associée, les deux tickets de support et votre ligne de campagne marketing.
Nous avons également supprimé votre profil analytique, retiré le lien client des neuf commandes et effacé les quatre derniers chiffres de carte présents sur cinq paiements.
Les données minimales des commandes, lignes de facture et paiements restent isolées pour les obligations comptables, pendant dix ans selon la durée prévue par l’exercice, puis seront supprimées ou anonymisées.
Vos coordonnées ne seront plus utilisées pour le marketing; les copies opérationnelles, prestataires et sauvegardes sont en cours de purge/expiration et seront vérifiées séparément.
La demande est suivie sous la référence DSAR-2026-014; nous vous confirmerons la fin des vérifications externes avant la date limite du 1er janvier 2027.
