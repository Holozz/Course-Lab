-- 来源：DAS 截图 204621、204659，Mapper 截图 210421，Java 输出 212354。
-- 在空的 db_test.schema_test 下执行。前两条的 deliveryTime 在留存图中不可辨，置 NULL。
\set ON_ERROR_STOP on
CREATE SCHEMA IF NOT EXISTS schema_test;
SET search_path TO schema_test;

CREATE TABLE goods (
    userid INTEGER PRIMARY KEY,
    goodsid INTEGER,
    deliveryTime DATE,
    title VARCHAR(100),
    description VARCHAR(100),
    category VARCHAR(20),
    originalPrice FLOAT(3),
    price FLOAT(3)
);
INSERT INTO goods (goodsid, userid, deliveryTime, title, description, category, originalPrice, price) VALUES
    (1, 1, NULL, '手机', '华为手机', '电子产品', 5000, 6000),
    (2, 2, NULL, '手机', '小米手机', '电子产品', 1000, 2000),
    (3, 3, DATE '2024-06-22', '热水器', '美的热水器', '电器', 3000, 4000),
    (4, 4, DATE '2024-06-26', '苹果', '红苹果', '水果', 5, 10),
    (5, 5, DATE '2024-06-28', '桃子', '水蜜桃', '水果', 10, 15),
    (6, 6, DATE '2024-06-29', '杯子', '水杯', '日用品', 15, 30),
    (7, 7, DATE '2024-06-30', '空调', '格力空调', '电器', 3000, 5000);

-- Mapper 中 userid = #{userid} 的客户端等价查询
SELECT * FROM goods WHERE userid = 1;
SELECT * FROM goods;
