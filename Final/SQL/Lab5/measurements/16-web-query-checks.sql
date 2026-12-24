-- 数据库 finance。等价核对图 5-45 至 5-50 对应的网页数据。
-- 资产与流水查询取自 FinanceController，并展开演示 UI 所用参数。
\set ON_ERROR_STOP on
SELECT a_id AS id, a_client_id AS client_id, a_product_id AS product_id,
       a_type AS type, trim(a_status) AS status, a_quantity AS amount,
       a_income AS income, to_char(a_purchase_time, 'YYYY-MM-DD') AS purchase_date
FROM finance.financial_asset
WHERE a_client_id = 1 AND a_id > 0
ORDER BY a_id LIMIT 13;

SELECT transfer_id::text AS id, trim(from_card_number) AS from_card,
       trim(to_card_number) AS to_card, amount::text AS amount,
       to_char(transferred_at, 'YYYY-MM-DD HH24:MI:SS') AS transferred_at
FROM finance.card_transfer
WHERE from_card_number = 'LAB5-DEMO-A' OR to_card_number = 'LAB5-DEMO-A'
ORDER BY transfer_id DESC LIMIT 100;

SELECT b_number, b_balance FROM finance.bank_card
WHERE b_number IN ('LAB5-DEMO-A', 'LAB5-DEMO-B') ORDER BY b_number;
