-- 来源：《GaussDB案例》2.5.1、Lab2/step4。
-- 客户、银行卡及保险样例表；本文件要求这些表尚不存在。
\set ON_ERROR_STOP on
CREATE TABLE client (
    c_id INT PRIMARY KEY,
    c_name NVARCHAR2(100) NOT NULL,
    c_mail NCHAR(30) UNIQUE,
    c_id_card NCHAR(20) UNIQUE NOT NULL,
    c_phone NCHAR(20) UNIQUE NOT NULL,
    c_password NCHAR(20) NOT NULL
);
CREATE TABLE bank_card (
    b_number NCHAR(30) PRIMARY KEY,
    b_type NCHAR(20),
    b_c_id INT NOT NULL
);
CREATE TABLE insurance (
    i_name NVARCHAR2(100) NOT NULL,
    i_id INT PRIMARY KEY,
    i_amount INT,
    i_person NCHAR(20),
    i_year INT,
    i_project NVARCHAR2(200)
);
