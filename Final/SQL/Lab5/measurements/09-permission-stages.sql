-- 数据库 finance，管理员运行。来源：权限拒绝、仍然缺权限、授予权限后成功。
-- 在同一 gsql 会话设置 reader_password。两个预期失败用保存点处理。
\set ON_ERROR_STOP on
BEGIN;
CREATE USER lab5_reader IDENTIFIED BY :'reader_password';

SAVEPOINT before_schema_grant;
SET ROLE lab5_reader PASSWORD :'reader_password';
\set ON_ERROR_STOP off
SELECT COUNT(*) FROM finance.client;
\set ON_ERROR_STOP on
ROLLBACK TO SAVEPOINT before_schema_grant;

GRANT USAGE ON SCHEMA finance TO lab5_reader;
SAVEPOINT before_table_grant;
SET ROLE lab5_reader PASSWORD :'reader_password';
\set ON_ERROR_STOP off
SELECT COUNT(*) FROM finance.client;
\set ON_ERROR_STOP on
ROLLBACK TO SAVEPOINT before_table_grant;

GRANT SELECT ON TABLE finance.client TO lab5_reader;
SET ROLE lab5_reader PASSWORD :'reader_password';
SELECT COUNT(*) FROM finance.client;
RESET ROLE;
ROLLBACK;
