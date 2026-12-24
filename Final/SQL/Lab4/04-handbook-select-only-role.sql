-- 《GaussDB案例》4.2 的对照演示，实际沙箱授权对象以 01 为准。
-- 依赖手册 Lab3 的 labdb/course_lab.student。起始用户需能建角色和授权。
\set ON_ERROR_STOP on
CREATE ROLE lab_reader;
CREATE USER student_view PASSWORD :'student_view_password';
GRANT CONNECT ON DATABASE labdb TO student_view;
GRANT USAGE ON SCHEMA course_lab TO lab_reader;
GRANT SELECT ON TABLE course_lab.student TO lab_reader;
GRANT lab_reader TO student_view;

-- 在 student_view 的独立会话运行，UPDATE 预期失败：
-- SELECT * FROM course_lab.student;
-- UPDATE course_lab.student SET score = 90 WHERE student_id = 1001;
-- 管理会话撤销授权的手册示例：
-- REVOKE SELECT ON TABLE course_lab.student FROM lab_reader;
-- 手册 4.3 的会话观察：
-- SELECT datname, usename, state FROM pg_catalog.pg_stat_activity;
