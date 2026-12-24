-- 来源：《GaussDB案例》1.3.3、Lab1 截图 172223。
-- 以沙箱管理员连接 postgres，在 gsql 中执行。
\set ON_ERROR_STOP on
SELECT version();
CREATE DATABASE devdb ENCODING 'UTF8' TEMPLATE = template0;
\l
