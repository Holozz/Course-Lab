-- Lecture 14：事务与隔离级别（SQL Server / SSMS） / 窗口 B
-- 在窗口 B 打开本文件，在窗口 A 打开 Lec14A.sql。两个窗口各先执行初始化。
-- 每次只选中当前窗口对应的一段执行。每组做完，等两个窗口都结束再开始下一组。
USE school;
GO
SET IMPLICIT_TRANSACTIONS OFF;
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
GO

-- 实验示例：课件第 5–13 页

-- 示例 1（第 6 页，代码 2，窗口 B）：在 A 等待时执行，先读到 4200，再读到更新前的原值。
use School
go

SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED
-- 模拟实现脏读
SELECT * FROM TEACHERS WHERE TID='200003125'
IF @@ROWCOUNT<>0
    BEGIN
        WAITFOR DELAY '00:00:5'
        -- PRINT 模拟实现不可重复读
        SELECT * FROM TEACHERS WHERE TID='200003125'
END
GO

-- 示例 2（第 7 页，修改后的代码 2，窗口 B）：A 重跑代码 1，再在等待期间执行本段。
-- 两次都读原值。READ_COMMITTED_SNAPSHOT 关闭时，第一次查询会等 A 回滚。
SET TRANSACTION ISOLATION LEVEL READ COMMITTED
-- 模拟实现脏读
SELECT * FROM TEACHERS WHERE TID='200003125'
IF @@ROWCOUNT<>0
    BEGIN
        WAITFOR DELAY '00:00:05'
        -- PRINT 模拟实现不可重复读
        SELECT * FROM TEACHERS WHERE TID='200003125'
END
GO

-- 示例 3（第 8 页，代码 4，窗口 B）：改为 4200，这次更新会保留。
SET TRANSACTION ISOLATION LEVEL READ COMMITTED
UPDATE TEACHERS SET SALARY=4200 WHERE TID='200003125'
GO

-- 示例 4（第 10 页，窗口 B）：在 A 等待时执行，A 回滚后才能改为 4500。
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ
UPDATE TEACHERS SET SALARY=6657 WHERE TID='200003125'
GO

-- 示例 5（第 12 页，代码 6，窗口 B）：在 A 等待时执行删除。
set transaction isolation level repeatable read
delete FROM TEACHERS WHERE TID='300000000'
GO

-- 示例 6（第 13 页，代码 8，窗口 B）：在 A 等待时执行，A 回滚后才插入并保留该行。
set transaction isolation level serializable
INSERT INTO TEACHERS VALUES('300000000','AA','BBB@163.COM',5000)
GO


-- 1
SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;
SELECT N'第一次读取' AS stage, sid, sname FROM students WHERE sid = '1000';
WAITFOR DELAY '00:00:05';
SELECT N'第二次读取' AS stage, sid, sname FROM students WHERE sid = '1000';
GO


-- 2
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
SELECT N'第一次读取' AS stage, sid, sname FROM students WHERE sid = '1000';
WAITFOR DELAY '00:00:05';
SELECT N'第二次读取' AS stage, sid, sname FROM students WHERE sid = '1000';
GO




-- 3①：REPEATABLE READ，避免脏读。
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
BEGIN TRAN;
    SELECT N'读取结果' AS stage, sid, sname FROM students WHERE sid = '1000';
	WAITFOR DELAY '00:00:05';
	SELECT N'再次读取结果' AS stage, sid, sname FROM students WHERE sid = '1000';
COMMIT TRAN;
GO



-- 3②：REPEATABLE READ，尝试在 A 开始之后修改已读取的记录。
-- 在 A 等待时执行。UPDATE 等 A 提交后完成，B 随后回滚姓名修改。
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
BEGIN TRAN;
    UPDATE students SET sname = 'Lab14' WHERE sid = '1000';
    SELECT N'更新后' AS stage, sid, sname FROM students WHERE sid = '1000';
ROLLBACK TRAN;
GO


-- 3③
-- 在 A 等待时执行
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
INSERT INTO students (sid, sname) VALUES ('9000001405', 'Lab14');
GO

-- 3③：清理本次插入的数据。
-- 确认本次插入成功且 A 已完成第二次查询后，在窗口 B 清理插入的记录。
DELETE FROM students WHERE sid = '9000001405' AND sname = 'Lab14';
GO

-- 4：SERIALIZABLE，更新 A 已读取的记录，在 A 等待时执行
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
BEGIN TRAN;
    UPDATE students SET sname = 'Lab14' WHERE sid = '1000';
    SELECT N'更新后' AS stage, sid, sname FROM students WHERE sid = '1000';
ROLLBACK TRAN;
GO
