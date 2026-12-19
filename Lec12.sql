CREATE TRIGGER T1 ON Worker
FOR INSERT, UPDATE
AS
IF (SELECT sage FROM inserted)<0
BEGIN
PRINT 'Sge must be a integer more than 0'
ROLLBACK TRANSACTION
END

GO

INSERT INTO dbo.Worker (Number, Name, Sex, Sage, Department)
VALUES ('00004', '李红', 'F', -10, '开发部');
GO

UPDATE dbo.Worker SET Sage = -7 WHERE Number = '00001';
GO
SELECT * FROM dbo.Worker;
GO

CREATE TRIGGER T2 ON dbo.Worker
FOR DELETE
AS
IF EXISTS (SELECT 1 FROM deleted WHERE Number = '00001')
BEGIN
    PRINT 'He is the CEO! Delete Fail!';
    ROLLBACK TRANSACTION;
END;
GO

DELETE FROM dbo.Worker WHERE Number = '00001';
GO
SELECT * FROM dbo.Worker WHERE Number = '00001';
GO

CREATE TRIGGER T3 ON dbo.Worker
FOR UPDATE
AS
IF UPDATE(Number)
BEGIN
    PRINT 'Every number cannot be changed!';
    ROLLBACK TRANSACTION;
END;
GO

UPDATE dbo.Worker SET Number = '00007' WHERE Sex = 'F';
GO
SELECT * FROM dbo.Worker;
GO

-- (8) INSTEAD OF INSERT：通过连接视图同时向两个基表插入数据
-- 1) 创建 scholarship（PPT 第11页）
CREATE TABLE dbo.scholarship (
    sid CHAR(10) REFERENCES dbo.Students(sid),
    sname CHAR(30),
    money INT,
    PRIMARY KEY (sid)
);
GO

-- 2) 创建连接视图（PPT 第12页）
CREATE VIEW dbo.StudentScholarship
AS
SELECT st.sid, st.sname, ss.money
FROM dbo.Students AS st
JOIN dbo.scholarship AS ss ON st.sid = ss.sid;
GO

-- 尚无 INSTEAD OF 触发器时，一次插入涉及两个基表，预期失败。
INSERT INTO dbo.StudentScholarship (sid, sname, money)
VALUES ('1000', 'Tom', 1000);
GO

-- 3) 创建触发器，将视图插入分解为两个基表插入（PPT 第13页）
-- 与课件一致：仅接受尚不存在于 Students 的新学号。
-- 使用 EXISTS 和集合插入，避免课件中标量子查询只支持单行的问题。
CREATE TRIGGER tri_ins_sc ON dbo.StudentScholarship
INSTEAD OF INSERT
AS
BEGIN
    SET NOCOUNT ON;
    IF( NOT EXISTS (
			SELECT s.sid FROM dbo.Students AS s
											JOIN inserted AS i ON s.sid = i.sid
		))
	BEGIN
		INSERT INTO students
			SELECT sid, sname ,null, null FROM inserted;

		INSERT INTO dbo.scholarship
			SELECT sid, sname, money FROM inserted;
	END

	ELSE PRINT '数据已经存在！'
END;
GO

-- 4) 再次插入，验证视图支持插入（PPT 第14页）
INSERT INTO dbo.StudentScholarship (sid, sname, money)
VALUES ('1000', 'Tom', 1000);
GO
SELECT * FROM dbo.StudentScholarship WHERE sid = '1000';
SELECT * FROM dbo.Students WHERE sid = '1000';
SELECT * FROM dbo.scholarship WHERE sid = '1000';
GO

-- (1) T4
CREATE TRIGGER T4 ON Worker
FOR INSERT
AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (
        SELECT 1 FROM inserted AS i
        WHERE i.Sage IS NULL
			   OR i.Sage <= (SELECT MAX(w.Sage) FROM Worker AS w
									   WHERE NOT EXISTS (
										   SELECT 1 FROM inserted AS n WHERE n.Number = w.Number
									   )
			   )
    )
    BEGIN
        PRINT 'New sage must be greater than the previous maximum sage!';
        ROLLBACK TRANSACTION;
        RETURN;
    END;
END;
GO

-- (2) 插入违法记录
INSERT INTO Worker (Number, Name, Sex, Sage, Department)
SELECT '00008', '测试员', 'M', MAX(Sage) - 1, '测试部'
FROM Worker
GO
SELECT * FROM Worker;
GO

-- (3) T5
CREATE TRIGGER T5 ON Worker
FOR UPDATE
AS
-- T3 已禁止更新 Number，可通过 Number 对应新旧行
IF UPDATE(Sage)
BEGIN
    IF EXISTS (
        SELECT 1 FROM inserted AS i
						 JOIN deleted AS d ON i.Number = d.Number
        WHERE i.Sage <= d.Sage
    )
    BEGIN
        PRINT 'Sage can only increase!';
        ROLLBACK TRANSACTION;
    END;
END;
GO

-- (4) 违反 T5
UPDATE Worker SET Sage = Sage - 1 WHERE Number = '00001';

-- (5) T6
CREATE TRIGGER T6 ON Worker
FOR UPDATE
AS
IF  (SELECT 1 FROM deleted WHERE Number = '00001') IS NOT NULL
BEGIN
    PRINT 'Worker 00001 cannot be modified!';
    ROLLBACK TRANSACTION;
END;
GO


-- (6)
CREATE VIEW StudentCard
AS
SELECT s.sid, s.sname, c.card_id, c.remained_money
FROM Students AS s
JOIN Stu_Card AS c ON s.sid = c.stu_id;
GO

CREATE TRIGGER T6 ON StudentCard
INSTEAD OF UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF UPDATE(sid) OR UPDATE(card_id)
    BEGIN
        PRINT '不可修改学号和卡号！'
        RETURN;
    END;

    IF UPDATE(sname)
        UPDATE s SET s.sname = i.sname
        FROM Students AS s
        JOIN inserted AS i ON s.sid = i.sid;

    IF UPDATE(remained_money)
        UPDATE c SET c.remained_money = i.remained_money
        FROM Stu_Card AS c
        JOIN inserted AS i ON c.card_id = i.card_id;
END;
GO

SELECT * FROM StudentCard WHERE card_id = '05212567';
UPDATE StudentCard
SET sname = 'Tom', remained_money = remained_money + 10
WHERE card_id = '05212567';
GO
SELECT * FROM StudentCard


SELECT * FROM StudentCard WHERE card_id = '05212567';
UPDATE StudentCard
SET card_id = '1'
WHERE card_id = '05212567';
GO

SELECT * FROM Stu_Card;