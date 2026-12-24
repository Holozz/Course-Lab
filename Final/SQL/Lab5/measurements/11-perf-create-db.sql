-- 起始连接：本地实例的 postgres。保留独立 finance_perf 库。
\set ON_ERROR_STOP on
CREATE DATABASE finance_perf WITH ENCODING = 'UTF8';
