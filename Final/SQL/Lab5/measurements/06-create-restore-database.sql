-- 管理员接入开发容器的 postgres，本脚本仅创建独立目标库。
-- 来源：5.7.2-备份恢复实测.txt。
\set ON_ERROR_STOP on
SELECT count(*) FROM pg_database WHERE datname = 'finance_restore';
CREATE DATABASE finance_restore WITH ENCODING = 'UTF8';
-- gs_dump、gs_restore、文件校验属于 Shell 步骤，参数见 README。
