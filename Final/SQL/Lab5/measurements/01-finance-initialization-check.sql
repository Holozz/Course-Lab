-- 数据库：finance。来源：Lab5 初始化截图 175008～180350及连通测试 Main。
\conninfo
SELECT current_database(), current_user, current_schema(), version();
\l
\dt finance.*
\d finance.client
\d finance.bank_card
\d finance.financial_product
\d finance.financial_asset

SELECT (SELECT COUNT(*) FROM finance.client) AS clients,
       (SELECT COUNT(*) FROM finance.bank_card) AS cards,
       (SELECT COUNT(*) FROM finance.financial_product) AS products,
       (SELECT COUNT(*) FROM finance.financial_asset) AS assets;
SELECT * FROM finance.client ORDER BY c_id;
SELECT * FROM finance.bank_card ORDER BY b_number;
SELECT * FROM finance.financial_product ORDER BY p_id;
SELECT * FROM finance.financial_asset ORDER BY a_id;
SELECT c.c_name AS 客户姓名, b.b_type AS 银行卡类型,
       p.p_name AS 理财产品, a.a_quantity AS 持有数量,
       a.a_income AS 收益, a.a_status AS 资产状态
FROM finance.financial_asset a
JOIN finance.client c ON a.a_client_id = c.c_id
JOIN finance.bank_card b ON b.b_client_id = c.c_id
JOIN finance.financial_product p ON a.a_product_id = p.p_id
ORDER BY a.a_id;
