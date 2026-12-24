-- 目标 finance_perf。前后对照均使用下列同一条查询。
-- 本次在建索引前和建索引后各执行三次。
\set ON_ERROR_STOP on
DO $$
BEGIN
    IF current_database() <> 'finance_perf' THEN
        RAISE EXCEPTION '本文件的目标数据库是 finance_perf';
    END IF;
END;
$$;

EXPLAIN (ANALYZE, BUFFERS)
SELECT a_id, a_client_id, a_product_id, a_type, a_status,
       a_quantity, a_income, a_purchase_time
FROM finance.financial_asset
WHERE a_client_id = 42
ORDER BY a_id;
