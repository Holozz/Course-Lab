-- 来源：Lab5 本地安装及连接记录。管理员连接本地开发容器的 postgres。
-- 在 gsql 中设置 vladi_password 后执行。首次搭建且目标库未存在时才使用。
\set ON_ERROR_STOP on
CREATE DATABASE finance WITH ENCODING = 'UTF8';
\c finance
CREATE USER vladi IDENTIFIED BY :'vladi_password';
CREATE SCHEMA finance AUTHORIZATION vladi;
ALTER USER vladi SET search_path TO finance, public;
\dn
