USE school;
GO

-- 1. 创建奖学金登记表
CREATE TABLE Scholarship (
	award_id CHAR(8) PRIMARY KEY,
	sid CHAR(10) NOT NULL UNIQUE REFERENCES students(sid),
	award_name VARCHAR(20) NOT NULL,
	award_grade CHAR(1) NOT NULL
);

-- 2. 扩大奖学金名称长度，保留非空约束
ALTER TABLE scholarship ALTER COLUMN award_name VARCHAR(50) NOT NULL;

-- 3. 按奖学金名称升序建立索引
CREATE INDEX IX_award_name ON scholarship(award_name ASC);

-- 4. 课程名包含 data
SELECT cid, cname, [hour] FROM courses
WHERE cname LIKE '%data%'
ORDER BY [hour] DESC;

-- 5. 课时高于所有课程的平均课时
SELECT cid, cname, [hour] FROM courses
WHERE [hour] > (SELECT AVG(CAST([hour] AS DECIMAL(10, 2))) FROM courses);

-- 6. 选课记录数和不同课程数
SELECT COUNT(*) AS choice_count, COUNT(DISTINCT cid) AS course_count
FROM choices WHERE sid = '800006941';

-- 7. 既有不及格成绩又有至少 90 分成绩的学生
SELECT sid FROM choices WHERE score < 60
INTERSECT
SELECT sid FROM choices WHERE score >= 90;

-- 8. 从未出现不及格成绩的教师
SELECT tid, tname FROM teachers AS t
WHERE NOT EXISTS (
	SELECT 1 FROM choices AS c
	WHERE t.tid = c.tid AND c.score < 60
);

-- 9. 指定学生的课程、教师及成绩
SELECT c.cname, t.tname, ch.score
FROM choices AS ch
JOIN courses AS c ON ch.cid = c.cid
JOIN teachers AS t ON ch.tid = t.tid
WHERE ch.sid = '850955252'
ORDER BY ch.score DESC;

-- 10. 至少有 30 名不同学生选修的教师及全部选课记录的平均成绩
SELECT t.tid, t.tname, COUNT(DISTINCT c.sid) AS student_count,
	AVG(CAST(c.score AS DECIMAL(10, 2))) AS avg_score
FROM teachers AS t JOIN choices AS c ON t.tid = c.tid
GROUP BY t.tid, t.tname
HAVING COUNT(DISTINCT c.sid) >= 30;

-- 11. 只统计与目标学生相同的课程，允许其他学生额外选课
SELECT sid, sname FROM students
WHERE sid IN (
	SELECT sid FROM choices
	WHERE cid IN (SELECT cid FROM choices WHERE sid = '800010666')
		AND sid <> '800010666'
	GROUP BY sid
	HAVING COUNT(DISTINCT cid) = (
		SELECT COUNT(DISTINCT cid) FROM choices WHERE sid = '800010666'
	)
);
GO

-- 12. 学生成绩统计视图
CREATE VIEW V_RESULT AS
SELECT c.sid, s.sname,
	MAX(c.score) AS max_score,
	AVG(CAST(c.score AS DECIMAL(10, 2))) AS avg_score
FROM choices AS c JOIN students AS s ON c.sid = s.sid
GROUP BY c.sid, s.sname;
GO

-- 13. 最高成绩至少 90 分且平均成绩低于 75 分
SELECT sid, sname FROM V_RESULT
WHERE max_score >= 90 AND avg_score < 75;
GO

-- 14. 不能直接将 850955252 的 avg_score 更新为 85。
-- avg_score 是分组聚合值，无法由目标均分确定应修改哪些选课记录及其分数。

-- 15. 创建并绑定奖学金等级规则
CREATE RULE R_GRADE AS @grade IN ('A', 'B', 'C');
GO
EXEC sp_bindrule 'R_GRADE', 'scholarship.award_grade';
GO

-- 16. 插入合法记录，再尝试改为 D（预期违反规则）
INSERT INTO scholarship (award_id, sid, award_name, award_grade)
VALUES ('A0000001', '800001216', 'Merit', 'B');
UPDATE scholarship SET award_grade = 'D' WHERE award_id = 'A0000001';
GO

-- 17. 解绑后重试
EXEC sp_unbindrule 'scholarship.award_grade';
UPDATE scholarship SET award_grade = 'D' WHERE award_id = 'A0000001';
SELECT * FROM scholarship WHERE award_id = 'A0000001';
GO

-- 18. 禁止更新学号
CREATE TRIGGER T_LOCK_SID ON choices FOR UPDATE
AS
BEGIN
	IF UPDATE(sid)
	BEGIN
		PRINT 'Not allowed to change SID!';
		ROLLBACK TRAN;
		RETURN;
	END
END;
GO

-- 19. 触发器回滚时会中止当前批次，另起批次验证
UPDATE choices SET sid = '800001216' WHERE no = 500000058;
GO
SELECT * FROM choices WHERE no = 500000058;
GO

-- 20. 预期 10001 已存在，90001 尚未使用。内层主键冲突时回滚整个事务。
SELECT * FROM courses WHERE cid = '90001';
SET XACT_ABORT ON;
BEGIN TRAN;
	INSERT INTO courses (cid, cname, [hour]) VALUES ('90001', 'Data Ethics', 32);
	SELECT * FROM courses WHERE cid = '90001';
	BEGIN TRAN;
		UPDATE courses SET cid = '10001' WHERE cid = '90001';
	COMMIT;
COMMIT;
GO
SET XACT_ABORT OFF;
SELECT * FROM courses WHERE cid = '90001';
GO
