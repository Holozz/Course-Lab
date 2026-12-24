-- 来源：《GaussDB案例》2.2、Lab2/step1。使用空的 GaussDB A 兼容练习库。
\set ON_ERROR_STOP on

CREATE TABLE int_type_t1 (it_col1 TINYINT);
INSERT INTO int_type_t1 VALUES (10);
SELECT * FROM int_type_t1;

CREATE TABLE decimal_type_t1 (dt_col1 DECIMAL(10,4));
INSERT INTO decimal_type_t1 VALUES (123456.122331);
SELECT * FROM decimal_type_t1;

CREATE TABLE smallserial_type_tab (a SMALLSERIAL);
INSERT INTO smallserial_type_tab VALUES (DEFAULT);
INSERT INTO smallserial_type_tab VALUES (DEFAULT);
SELECT * FROM smallserial_type_tab;

CREATE TABLE float_type_t2 (
    ft_col1 INTEGER,
    ft_col2 FLOAT4,
    ft_col3 FLOAT8,
    ft_col4 FLOAT(3),
    ft_col5 BINARY_DOUBLE,
    ft_col6 DECIMAL(10,4),
    ft_col7 INTEGER(6,3)
);
INSERT INTO float_type_t2
VALUES (10, 10.365456, 123456.1234, 10.3214, 321.321, 123.123654, 123.123654);
SELECT * FROM float_type_t2;

CREATE TABLE char_type_t1 (ct_col1 CHARACTER(4));
INSERT INTO char_type_t1 VALUES ('ok');
SELECT ct_col1, char_length(ct_col1) FROM char_type_t1;

CREATE TABLE date_type_tab (coll DATE);
SHOW DateStyle;
-- 截图 173315 中的格式错误（单独演示）
-- INSERT INTO date_type_tab VALUES (DATE '12-10-2010');
INSERT INTO date_type_tab VALUES (TO_DATE('12-10-2010', 'DD-MM-YYYY'));
SELECT * FROM date_type_tab;

CREATE TABLE blob_type_t1 (
    bt_col1 INTEGER, bt_col2 BLOB, bt_col3 RAW, bt_col4 BYTEA
);
INSERT INTO blob_type_t1 VALUES (10, EMPTY_BLOB(), HEXTORAW('DEADBEEF'), E'\\xDEADBEEF');
SELECT * FROM blob_type_t1;
