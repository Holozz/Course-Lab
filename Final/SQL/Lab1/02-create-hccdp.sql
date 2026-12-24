-- 来源：Lab1 截图 172223。以管理员连接 devdb。
-- 在 gsql 会话中设置 hccdp_password 变量后运行，变量不随文件提交。
\set ON_ERROR_STOP on
CREATE USER hccdp SYSADMIN IDENTIFIED BY :'hccdp_password';
