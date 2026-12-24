-- 来源：Lab4 截图 220619、220912、221119、221142、221335。
-- 起始会话：沙箱管理员连接 postgres。四个口令变量在 gsql 中设置。
\set ON_ERROR_STOP on

CREATE USER joe PASSWORD :'joe_password';
ALTER USER joe WITH SYSADMIN;
\du
ALTER USER joe WITH NOSYSADMIN;

CREATE SCHEMA tpcds;
CREATE TABLE tpcds.reason (
    r_reason_sk INTEGER,
    r_reason_id CHAR(16),
    r_reason_desc VARCHAR(20)
);

-- 此次切换连接用于代替原实验的两个并行会话。
\c postgres joe
\set ON_ERROR_STOP off
SELECT * FROM tpcds.reason;
\set ON_ERROR_STOP on

\c postgres root
GRANT USAGE ON SCHEMA tpcds TO joe;
GRANT ALL PRIVILEGES ON tpcds.reason TO joe;
GRANT CREATE, CONNECT ON DATABASE postgres TO joe WITH GRANT OPTION;

CREATE ROLE tpcds_manager PASSWORD :'tpcds_manager_password';
\du
CREATE ROLE manager PASSWORD :'manager_password';
GRANT joe TO manager WITH ADMIN OPTION;
CREATE USER senior_manager PASSWORD :'senior_manager_password';
GRANT manager TO senior_manager;
\du

\c postgres joe
SELECT * FROM tpcds.reason;
SELECT r_reason_sk, r_reason_id, r_reason_desc FROM tpcds.reason;
UPDATE tpcds.reason SET r_reason_desc = 'test';
