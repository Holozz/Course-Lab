-- 测试容器：slave 切为主之后，容器端口 6432，数据库 postgres。
\set ON_ERROR_STOP on
INSERT INTO public.lab5_ha_probe VALUES (2, 'after_switchover_slave');
