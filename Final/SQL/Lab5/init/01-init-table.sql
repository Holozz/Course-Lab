-- 来源：InitTable.java。连接 finance 库并以 finance 模式所有者 vladi 执行。
\set ON_ERROR_STOP on
BEGIN;

CREATE TABLE IF NOT EXISTS finance.client (
    c_id INT PRIMARY KEY,
    c_name VARCHAR(100) NOT NULL,
    c_id_card CHAR(20) UNIQUE NOT NULL,
    c_phone CHAR(20) UNIQUE NOT NULL,
    c_mail CHAR(30) UNIQUE
);

CREATE TABLE IF NOT EXISTS finance.bank_card (
    b_number CHAR(30) PRIMARY KEY,
    b_type CHAR(20) NOT NULL,
    b_client_id INT NOT NULL
);

CREATE TABLE IF NOT EXISTS finance.financial_product (
    p_id INT PRIMARY KEY,
    p_name VARCHAR(100) NOT NULL,
    p_description VARCHAR(1000),
    p_amount INT,
    p_year INT
);

CREATE TABLE IF NOT EXISTS finance.financial_asset (
    a_id INT PRIMARY KEY,
    a_client_id INT NOT NULL,
    a_product_id INT NOT NULL,
    a_type INT NOT NULL,
    a_status CHAR(20),
    a_quantity INT,
    a_income INT,
    a_purchase_time DATE
);

COMMIT;
