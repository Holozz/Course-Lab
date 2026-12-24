-- 来源：《GaussDB案例》3.2–3.9。手册示例库 labdb，预置模式 course_lab。
-- 这是手册对照脚本。沙箱实际运行的 test_table、goods 见本目录 02、03。
\set ON_ERROR_STOP on

CREATE TABLE course_lab.student (
    student_id INTEGER PRIMARY KEY,
    student_name VARCHAR(40),
    score NUMERIC(5,2)
);
INSERT INTO course_lab.student VALUES (1001, '张三', 86.50);
-- 手册 PreparedStatement 的参数取值展开
UPDATE course_lab.student SET score = 90.00 WHERE student_id = 1001;
SELECT student_id, student_name, score FROM course_lab.student ORDER BY student_id;

-- 等价种子数据。JDBC 原示例逐组 addBatch 后 executeBatch。
INSERT INTO course_lab.student
SELECT 2000 + i, '学生' || CAST(i AS VARCHAR(10)), 80.00
FROM generate_series(1, 10) AS series(i);
SELECT student_id, student_name, score
FROM course_lab.student ORDER BY student_id LIMIT 10 OFFSET 10;
