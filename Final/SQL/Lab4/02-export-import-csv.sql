-- 来源：Lab4 截图 221545、221647，《GaussDB案例》4.4–4.5。
-- 适用沙箱 ECS 的 gsql，运行前确认 /tmp/test_table_export.csv 可用于本实验。
\set ON_ERROR_STOP on
CREATE TABLE test_table (id SERIAL PRIMARY KEY, name VARCHAR(100), age INTEGER);
INSERT INTO test_table (name, age) VALUES ('Alice', 25), ('Bob', 30), ('Charlie', 28);

\copy test_table TO '/tmp/test_table_export.csv' WITH CSV HEADER
-- 截图在 ECS Shell 执行 cat /tmp/test_table_export.csv 查看导出文件。
TRUNCATE TABLE test_table;
\copy test_table FROM '/tmp/test_table_export.csv' WITH CSV HEADER
SELECT * FROM test_table;
