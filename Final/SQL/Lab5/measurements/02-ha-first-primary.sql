-- 测试容器：初始主节点 master，容器端口 5432，数据库 postgres。
-- 来源：5.7.1 主备实测及当时终端命令。先确认当前节点为 Primary。
\set ON_ERROR_STOP on
CREATE TABLE public.lab5_ha_probe (id INT PRIMARY KEY, message VARCHAR(80) NOT NULL);
INSERT INTO public.lab5_ha_probe VALUES (1, 'before_switchover_master');
