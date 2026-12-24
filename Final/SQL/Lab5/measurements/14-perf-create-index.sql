-- 目标 finance_perf。保存基线执行计划后运行。
-- 来源：建索引后复跑.png。随后重新运行 13 取得同查询的对照计划。
\set ON_ERROR_STOP on
DO $$
BEGIN
    IF current_database() <> 'finance_perf' THEN
        RAISE EXCEPTION '本文件的目标数据库是 finance_perf';
    END IF;
END;
$$;

CREATE INDEX idx_asset_client_id_asset_id
ON finance.financial_asset (a_client_id, a_id);
ANALYZE finance.financial_asset;
