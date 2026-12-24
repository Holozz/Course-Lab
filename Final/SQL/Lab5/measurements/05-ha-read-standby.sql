-- 在每一步写入后到当时的 Standby 容器、postgres 库执行。
-- 来源：备库记录.png 和 5.7.1-主备切换实测.txt。
SELECT id, message, pg_is_in_recovery() AS is_standby
FROM public.lab5_ha_probe ORDER BY id;
