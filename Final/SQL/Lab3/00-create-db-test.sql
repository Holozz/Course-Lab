-- 来源：Lab3 截图 181522。原数据库与模式通过 DAS 准备。
-- 以下是 SQL 等价操作。仅在新环境执行，需管理员权限。
\set ON_ERROR_STOP on
CREATE DATABASE db_test WITH ENCODING = 'UTF8';
\c db_test
CREATE SCHEMA schema_test;
