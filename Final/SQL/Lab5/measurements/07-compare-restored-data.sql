-- 在 finance 和 finance_restore 分别执行。来源：5.7.2 实测命令及日志。
\set ON_ERROR_STOP on
\conninfo
\dt finance.*
SELECT current_database() AS database,
       (SELECT COUNT(*) FROM finance.client) AS clients,
       (SELECT COUNT(*) FROM finance.bank_card) AS cards,
       (SELECT COUNT(*) FROM finance.financial_product) AS products,
       (SELECT COUNT(*) FROM finance.financial_asset) AS assets;

-- 对账时用 gsql -At 导出以下结果，逐行比较。数据库名称随连接对象变化。
SELECT row_to_json(t)::text FROM finance.client t ORDER BY c_id;
SELECT row_to_json(t)::text FROM finance.bank_card t ORDER BY b_number;
SELECT row_to_json(t)::text FROM finance.financial_product t ORDER BY p_id;
SELECT row_to_json(t)::text FROM finance.financial_asset t ORDER BY a_id;

SELECT 'constraint', conrelid::regclass::text, conname, pg_get_constraintdef(oid)
FROM pg_constraint
WHERE connamespace = (SELECT oid FROM pg_namespace WHERE nspname = 'finance')
UNION ALL
SELECT 'index', tablename, indexname, indexdef FROM pg_indexes WHERE schemaname = 'finance'
ORDER BY 1, 2, 3;
