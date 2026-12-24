-- 来源：InitData.java。四个 INSERT 原样提取，空表检查以 DO 块复现 Java 的批次逻辑。
-- 连接 finance，以 vladi 在执行 01 后运行。与运行 Java InitData 二选一。
\set ON_ERROR_STOP on
BEGIN;

DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM finance.client)
            OR EXISTS (SELECT 1 FROM finance.bank_card)
            OR EXISTS (SELECT 1 FROM finance.financial_product)
            OR EXISTS (SELECT 1 FROM finance.financial_asset) THEN
        RAISE NOTICE '已有业务数据，跳过整批初始化';
    ELSE
        INSERT INTO finance.client (c_id, c_name, c_mail, c_id_card, c_phone)
        VALUES
            (1,'左晓婷', 'zuoxiaoting@huawei.com', '340211199301010001', '18815650001'),
            (2,'虞成刚', 'yuchenggang@huawei.com', '340211199301010002', '18815650002'),
            (3,'朱长刚', 'zhuchanggang@huawei.com', '340211199301010003', '18815650003'),
            (4,'任高峰', 'rengaofeng@huawei.com', '340211199301010004', '18815650004'),
            (5,'安艳芳', 'anyanfang@huawei.com', '340211199301010005', '18815650005'),
            (6,'滕长丽', 'tengchangli@huawei.com', '340211199301010006', '18815650006'),
            (7,'傅小芳', 'fuxiaofang@huawei.com', '340211199301010007', '18815650007'),
            (8,'卞兰娟', 'bianlanjuan@huawei.com', '340211199301010008', '18815650008'),
            (9,'邵小婷', 'shaoxiaoting@huawei.com', '340211199301010009', '18815650009'),
            (10,'章晓峰', 'zhangxiaofeng@huawei.com', '340211199301010010', '18815650010');

        INSERT INTO finance.bank_card (b_number, b_type, b_client_id)
        VALUES
            ('6222021302020000001', '信用卡',1),
            ('6222021302020000002', '信用卡',2),
            ('6222021302020000003', '信用卡',3),
            ('6222021302020000004', '信用卡',4),
            ('6222021302020000005', '储蓄卡',5),
            ('6222021302020000006', '储蓄卡',6),
            ('6222021302020000007', '储蓄卡',7),
            ('6222021302020000008', '储蓄卡',8),
            ('6222021302020000009', '储蓄卡',9),
            ('6222021302020000010', '储蓄卡',10);

        INSERT INTO finance.financial_product (p_name, p_id, p_description, p_amount, p_year)
        VALUES
            ('债券',1,'以国 债、金融央行票据企业为主要投资方向的银理财产品。',50000,6),
            ('信贷资产',2,'一般指银行作为委托人将通过发理财产品募集资金给信公司，成立计划产购买理财品发售银行或第三方信贷资。',50000,6),
            ('股票',3,'与股票 挂钩的理财产品。目前市场上主要以港股居多',50000,6),
            ('大宗商品',4,'与 大宗商品期货挂钩的理财产。 目前市场上主要以挂钩黄金、石油农产品的理财居多。',50000,6);

        INSERT INTO finance.financial_asset (a_id, a_client_id, a_product_id, a_type, a_status, a_quantity, a_income, a_purchase_time)
        VALUES
            (1, 1, 1, 1, '可用', 4, 8001, TO_DATE('2018-07-01','YYYY-MM-DD')),
            (2, 2, 2, 1, '可用', 3, 8002, TO_DATE('2018-07-02','YYYY-MM-DD')),
            (3, 3, 3, 1, '可用', 2, 8003, TO_DATE('2018-07-03','YYYY-MM-DD')),
            (4, 4, 4, 1, '冻结', 1, 8004, TO_DATE('2018-07-04','YYYY-MM-DD'));
    END IF;
END;
$$;

COMMIT;
