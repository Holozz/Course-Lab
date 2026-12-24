-- 测试容器：切回 master 之后，容器端口 5432，数据库 postgres。
\set ON_ERROR_STOP on
INSERT INTO public.lab5_ha_probe VALUES (3, 'after_switchback_master');
