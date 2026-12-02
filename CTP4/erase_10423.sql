BEGIN;

SET LOCAL lock_timeout = '5s';

CREATE SCHEMA IF NOT EXISTS governance;

CREATE TABLE IF NOT EXISTS governance.erasure_log (
    audit_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    request_ref text NOT NULL,
    table_name text NOT NULL,
    action text NOT NULL,
    rows_affected bigint NOT NULL CHECK (rows_affected >= 0),
    executed_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    executed_by text NOT NULL DEFAULT current_user
);

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM raw.customers WHERE customer_id = '10423'
    ) THEN
        RAISE EXCEPTION 'Anchor account 10423 was not found; no erasure was performed';
    END IF;
END
$$;

CREATE TEMP TABLE erasure_targets ON COMMIT DROP AS
WITH anchor AS (
    SELECT lower(btrim(email)) AS normalized_email
    FROM raw.customers
    WHERE customer_id = '10423'
)
SELECT DISTINCT c.customer_id, lower(btrim(c.email)) AS normalized_email
FROM raw.customers AS c
JOIN anchor AS a
  ON lower(btrim(c.email)) = a.normalized_email
WHERE c.customer_id IS NOT NULL;

CREATE TEMP TABLE erasure_orders ON COMMIT DROP AS
SELECT DISTINCT o.order_id
FROM raw.orders AS o
JOIN erasure_targets AS t ON t.customer_id = o.customer_id
WHERE o.order_id IS NOT NULL;

WITH changed AS (
    DELETE FROM raw.marketing_campaign_export AS m
    WHERE m.customer_id IN (SELECT customer_id FROM erasure_targets)
       OR lower(btrim(m.email)) IN (SELECT normalized_email FROM erasure_targets)
    RETURNING 1
)
INSERT INTO governance.erasure_log (request_ref, table_name, action, rows_affected)
SELECT 'DSAR-2026-014', 'raw.marketing_campaign_export', 'DELETE', count(*)
FROM changed;

WITH changed AS (
    DELETE FROM raw.support_tickets AS s
    WHERE s.customer_id IN (SELECT customer_id FROM erasure_targets)
    RETURNING 1
)
INSERT INTO governance.erasure_log (request_ref, table_name, action, rows_affected)
SELECT 'DSAR-2026-014', 'raw.support_tickets', 'DELETE', count(*)
FROM changed;

WITH changed AS (
    UPDATE raw.orders AS o
    SET customer_id = NULL
    WHERE o.customer_id::text IN (SELECT customer_id FROM erasure_targets)
    RETURNING 1
)
INSERT INTO governance.erasure_log (request_ref, table_name, action, rows_affected)
SELECT 'DSAR-2026-014', 'raw.orders', 'ANONYMISE_CUSTOMER_LINK', count(*)
FROM changed;

WITH changed AS (
    UPDATE raw.payments AS p
    SET card_last4 = NULL
    WHERE p.order_id IN (SELECT order_id FROM erasure_orders)
      AND p.card_last4 IS NOT NULL
    RETURNING 1
)
INSERT INTO governance.erasure_log (request_ref, table_name, action, rows_affected)
SELECT 'DSAR-2026-014', 'raw.payments', 'REMOVE_CARD_SUFFIX', count(*)
FROM changed;

WITH changed AS (
    UPDATE analytics.orders AS o
    SET customer_id = NULL
        WHERE o.customer_id::text IN (SELECT customer_id FROM erasure_targets)
    RETURNING 1
)
INSERT INTO governance.erasure_log (request_ref, table_name, action, rows_affected)
SELECT 'DSAR-2026-014', 'analytics.orders', 'ANONYMISE_CUSTOMER_LINK', count(*)
FROM changed;

WITH changed AS (
    DELETE FROM analytics.customers AS c
    WHERE c.customer_id::text IN (SELECT customer_id FROM erasure_targets)
    RETURNING 1
)
INSERT INTO governance.erasure_log (request_ref, table_name, action, rows_affected)
SELECT 'DSAR-2026-014', 'analytics.customers', 'DELETE', count(*)
FROM changed;

WITH changed AS (
    DELETE FROM raw.customers AS c
    WHERE c.customer_id IN (SELECT customer_id FROM erasure_targets)
    RETURNING 1
)
INSERT INTO governance.erasure_log (request_ref, table_name, action, rows_affected)
SELECT 'DSAR-2026-014', 'raw.customers', 'DELETE', count(*)
FROM changed;

DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM raw.customers
        WHERE customer_id::text IN (SELECT customer_id FROM erasure_targets)
    ) OR EXISTS (
        SELECT 1 FROM analytics.customers
        WHERE customer_id::text IN (SELECT customer_id FROM erasure_targets)
    ) OR EXISTS (
        SELECT 1 FROM raw.orders
        WHERE customer_id IN (SELECT customer_id FROM erasure_targets)
    ) OR EXISTS (
        SELECT 1 FROM analytics.orders
        WHERE customer_id::text IN (SELECT customer_id FROM erasure_targets)
    ) OR EXISTS (
        SELECT 1 FROM raw.support_tickets
        WHERE customer_id IN (SELECT customer_id FROM erasure_targets)
    ) OR EXISTS (
        SELECT 1 FROM raw.marketing_campaign_export
        WHERE customer_id IN (SELECT customer_id FROM erasure_targets)
           OR lower(btrim(email)) IN (SELECT normalized_email FROM erasure_targets)
    ) OR EXISTS (
        SELECT 1
        FROM raw.payments AS p
        JOIN erasure_orders AS o ON o.order_id = p.order_id
        WHERE p.card_last4 IS NOT NULL
    ) THEN
        RAISE EXCEPTION 'Erasure verification failed; transaction rolled back';
    END IF;
END
$$;

COMMIT;
