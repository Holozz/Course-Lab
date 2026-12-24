-- 目标 finance_perf。来源：当时的造数命令和模拟数据.png。
-- 建成后只有 a_id 主键索引。运行基线前不要执行 14。
\set ON_ERROR_STOP on
DO $$
BEGIN
    IF current_database() <> 'finance_perf' THEN
        RAISE EXCEPTION '本文件的目标数据库是 finance_perf';
    END IF;
END;
$$;

CREATE SCHEMA finance;
CREATE TABLE finance.financial_asset (
    a_id INT PRIMARY KEY,
    a_client_id INT NOT NULL,
    a_product_id INT NOT NULL,
    a_type INT NOT NULL,
    a_status CHAR(20),
    a_quantity INT,
    a_income INT,
    a_purchase_time DATE
);

INSERT INTO finance.financial_asset
SELECT i, mod(i, 10000) + 1, mod(i, 4) + 1,
       1, '可用', 1000 + mod(i, 5000), mod(i, 100), DATE '2025-01-01'
FROM generate_series(1, 300000) AS t(i);
ANALYZE finance.financial_asset;

SELECT current_database(), COUNT(*) AS total_rows,
       COUNT(DISTINCT a_client_id) AS customers,
       SUM(CASE WHEN a_client_id = 42 THEN 1 ELSE 0 END) AS customer_42_rows
FROM finance.financial_asset;
SELECT indexname, indexdef FROM pg_indexes
WHERE schemaname = 'finance' AND tablename = 'financial_asset';
