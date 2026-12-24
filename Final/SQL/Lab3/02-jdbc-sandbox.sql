-- 来源：Lab3/step3–step7，沙箱 db_test、schema_test。
-- test_table 名称见 DAS 截图。下列 DDL 类型、UPDATE 字段与造数为等价复现实例，
-- 原 Java 源文件没有本地留存。CRUD 字段及 ID 2 的查询值由原图核对。
\set ON_ERROR_STOP on
SELECT current_database(), current_user, current_schema();
SHOW transaction_read_only;
CREATE SCHEMA IF NOT EXISTS schema_test;

BEGIN;
CREATE TABLE schema_test.test_table (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100),
    destination VARCHAR(100),
    uuid VARCHAR(36)
);
INSERT INTO schema_test.test_table (id, name, destination, uuid)
VALUES (2, 'zhangsan', 'hangzhou', '123456789');
SELECT id, name, destination, uuid FROM schema_test.test_table WHERE id = 2;
UPDATE schema_test.test_table SET destination = 'hangzhou' WHERE id = 2;
DELETE FROM schema_test.test_table WHERE id = 2;

-- 保留实测的两个 1000 行批次及分页编号。UUID 列在这里生成演示值。
-- 这两条 INSERT 是供 SQL 客户端复现数据规模的等价写法，不用于复现 JDBC 计时。
INSERT INTO schema_test.test_table (id, name, destination, uuid)
SELECT i, 'name-' || i, 'destination-' || i, md5('lab3-' || i)
FROM generate_series(1, 1000) AS series(i);
INSERT INTO schema_test.test_table (id, name, destination, uuid)
SELECT i, 'name-' || i, 'destination-' || i, md5('lab3-' || i)
FROM generate_series(1001, 2000) AS series(i);

-- 可滚动结果集的位置与 isBeforeFirst 等状态由 JDBC API 检验。
SELECT id, name, destination, uuid FROM schema_test.test_table ORDER BY id;
SELECT id, name, destination, uuid
FROM schema_test.test_table ORDER BY id LIMIT 10 OFFSET 990;
ROLLBACK;
