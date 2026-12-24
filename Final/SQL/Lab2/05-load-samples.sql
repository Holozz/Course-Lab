-- 在 gsql 中运行，04 已创建三张样例表。
\set ON_ERROR_STOP on
BEGIN;
\ir client.sql
\ir bank_card.sql
\ir insurance.sql
COMMIT;
