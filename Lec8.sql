-- Lecture 8：空值处理
-- SQL Server；各题只有 SELECT 查询，不修改数据库
USE School;
GO
SET NOCOUNT ON;

-- (1) 选修 C++ 的人数、及格人数、不及格人数及空成绩人数
SELECT COUNT(DISTINCT ch.sid) AS total_students,
       COUNT(DISTINCT CASE WHEN ch.score >= 60 THEN ch.sid END) AS passed_students,
       COUNT(DISTINCT CASE WHEN ch.score < 60 THEN ch.sid END) AS failed_students,
       COUNT(DISTINCT CASE WHEN ch.score IS NULL THEN ch.sid END) AS null_score_students
FROM choices AS ch
JOIN courses AS c ON ch.cid = c.cid
WHERE c.cname = 'C++';

SELECT COUNT(*) AS total_records,
       COUNT(CASE WHEN ch.score >= 60 THEN 1 END) AS passed_records,
       COUNT(CASE WHEN ch.score < 60 THEN 1 END) AS failed_records,
       COUNT(CASE WHEN ch.score IS NULL THEN 1 END) AS null_score_records
FROM choices AS ch
JOIN courses AS c ON ch.cid = c.cid
WHERE c.cname = 'C++';


-- (2) 查询学号、成绩，按成绩升序排列
SELECT ch.sid, ch.score
FROM choices AS ch
JOIN courses AS c ON ch.cid = c.cid
WHERE c.cname = 'C++'
ORDER BY ch.score ASC, ch.sid ASC;


-- (3) 在(2) 使用 DISTINCT
SELECT DISTINCT ch.sid, ch.score
FROM choices AS ch
JOIN courses AS c ON ch.cid = c.cid
WHERE c.cname = 'C++'
ORDER BY ch.score ASC, ch.sid ASC;



-- (4) 按年级分组，并统计实际组数。
SELECT grade, COUNT(*)
FROM students
GROUP BY grade
ORDER BY grade ASC;



-- (5) 按课程统计平均分、选课记录数、最高分、最低分。
SELECT  c.cname,
       AVG(CAST(ch.score AS decimal)) AS avgScore,
       COUNT(*) AS totalRecords,
       COUNT(ch.score) AS scoredRecords,
       COUNT(*) - COUNT(ch.score) AS nullRecords,
       MAX(ch.score) AS maxScore,
       MIN(ch.score) AS minScore
FROM choices AS ch
JOIN courses AS c ON ch.cid = c.cid
GROUP BY  c.cname


-- (6) 查询最晚入学的学生年级

SELECT DISTINCT grade FROM students
WHERE grade >= ALL (
    SELECT grade
    FROM students
);

SELECT DISTINCT grade FROM students
WHERE grade IS NOT NULL
  AND grade >= ALL (
      SELECT grade
      FROM students
      WHERE grade IS NOT NULL
  );


-- 年级按课件表示入学年份，因此数值越大，入学越晚。
-- ALL 要求每次比较都为 TRUE。子查询含 NULL 时：
-- 1. 候选值比某个已知年级小：至少一次 FALSE，整体为 FALSE。
-- 2. 候选值不小于所有已知年级：与 NULL 比较为 UNKNOWN，整体为 UNKNOWN。
-- 3. 外层 grade 为 NULL 且子查询非空：比较为 UNKNOWN。
-- 以上情况均不能通过 WHERE，所以未过滤 NULL 的写法返回空集。
-- 若没有 NULL，原写法能返回最大年级；若学生表为空，外层没有行，返回空集。
-- ALL(空集) 为 TRUE；改进写法仍用外层 IS NOT NULL 排除未知年级。
-- 若所有年级均为 NULL，改进写法返回空集，表示没有已知的最晚年级。
-- 查询结果只代表已知年级的最大值，无法据此确定未知年级学生的入学时间。
