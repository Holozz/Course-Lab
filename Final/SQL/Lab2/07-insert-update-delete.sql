-- 来源：《GaussDB案例》2.5.3、截图 180649、180701 和 180708。
-- 只对 04、05 建立的练习表执行。归档脚本用事务回滚保留初始 5 张卡。
\set ON_ERROR_STOP on
BEGIN;

INSERT INTO bank_card (b_number, b_type, b_c_id) VALUES
    ('6222021302020000030', 'Savings Card', 30),
    ('6222021302020000031', 'Savings Card', 31),
    ('6222021302020000032', 'Savings Card', 32);

CREATE TABLE bank_card1 (b_number NCHAR(30) PRIMARY KEY, b_type NCHAR(20), b_c_id INT NOT NULL);
INSERT INTO bank_card1 SELECT * FROM bank_card;

INSERT INTO bank_card VALUES ('6222021302020000001', 'Credit Card', 1)
    ON DUPLICATE KEY UPDATE b_type = 'Savings Card';
SELECT * FROM bank_card;

UPDATE bank_card SET b_type = 'Credit Card' WHERE b_c_id = 1;
SELECT * FROM bank_card;
DELETE FROM bank_card WHERE b_type = 'Credit Card' AND b_c_id = 1;
SELECT * FROM bank_card;

DELETE FROM bank_card;
SELECT * FROM bank_card;

ROLLBACK;
