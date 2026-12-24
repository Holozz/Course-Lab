-- 数据库 finance。来源：参数修改.png、系统表查询.png。
\set ON_ERROR_STOP on
SHOW autoanalyze;
BEGIN;
SET LOCAL autoanalyze TO on;
SHOW autoanalyze;
ROLLBACK;
SHOW autoanalyze;

\dt finance.*
SELECT c.relname AS object_name,
       CASE c.relkind WHEN 'r' THEN 'table' WHEN 'i' THEN 'index' END AS object_type
FROM pg_class c
JOIN pg_namespace n ON c.relnamespace = n.oid
WHERE n.nspname = 'finance' AND c.relkind IN ('r', 'i')
ORDER BY object_type DESC, object_name;
