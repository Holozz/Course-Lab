-- 来源：《GaussDB案例》2.3、截图 173632 和 174006。
-- 在空练习库执行。本文件只创建和清理本文件所用的练习对象。
\set ON_ERROR_STOP on

CREATE TABLE bank_card (
    b_number NCHAR(30) PRIMARY KEY, b_type NCHAR(20), b_c_id INT NOT NULL
);
CREATE TEMPORARY TABLE bank_card2 (
    b_number NCHAR(30) PRIMARY KEY, b_type NCHAR(20), b_c_id INT NOT NULL
);
ALTER TABLE bank_card RENAME TO bank_card1;
ALTER TABLE bank_card1 ADD full_masks INTEGER;
ALTER TABLE bank_card1 ADD CONSTRAINT ck_bank_card CHECK (b_c_id > 0);
ALTER TABLE bank_card1 ADD CONSTRAINT uk_bank_card UNIQUE (full_masks);
ALTER TABLE bank_card1 DROP full_masks;
-- 此条预期被 ck_bank_card 拒绝
\set ON_ERROR_STOP off
INSERT INTO bank_card1 VALUES ('6222021302020000001', 'Credit Card', 0);
\set ON_ERROR_STOP on
DROP TABLE bank_card1;

CREATE TABLE bank_card (
    b_number NCHAR(30) PRIMARY KEY, b_type NCHAR(20), b_c_id INT NOT NULL
);
CREATE VIEW v_bank_card AS SELECT b_number, b_c_id FROM bank_card;
SELECT * FROM v_bank_card;
ALTER VIEW v_bank_card RENAME TO v_bank_card_new;
DROP VIEW v_bank_card_new;

CREATE INDEX idx_b_type ON bank_card (b_type);
\di idx_b_type
ALTER INDEX idx_b_type RENAME TO idx_b_type_new;
DROP INDEX idx_b_type_new;

-- 归档时补充的清理步骤，便于下一组练习创建同名样例表
DROP TABLE bank_card;
