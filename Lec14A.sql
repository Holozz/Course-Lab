-- Lecture 14：事务与隔离级别（SQL Server / SSMS） / 窗口 A
-- 在窗口 A 打开本文件，在窗口 B 打开 Lec14B.sql。两个窗口各先执行初始化。
-- 每次只选中当前窗口对应的一段执行。每组做完，等两个窗口都结束再开始下一组。
USE school;
GO
SET IMPLICIT_TRANSACTIONS OFF;
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
GO

-- 实验示例：课件第 5–13 页

-- 示例 1（第 5 页，代码 1，窗口 A）：先执行，更新后等待 20 秒再回滚。
use School
go

BEGIN TRAN
 UPDATE TEACHERS SET SALARY=4200 WHERE TID='200003125'
 WAITFOR DELAY '00:00:05' --延时20秒
 SELECT * FROM TEACHERS WHERE TID='200003125'
ROLLBACK TRAN
 SELECT * FROM TEACHERS WHERE TID='200003125'
GO

-- 示例 2：重跑上面的示例 1（代码 1），然后在窗口 B 运行对应的示例 2。

-- 示例 3（第 9 页，代码 3，窗口 A）：先执行本段，在等待期间执行代码 4。
-- 两次读取要有差异，开始时 200003125 的工资须与 4200 不同。
SET TRANSACTION ISOLATION LEVEL READ COMMITTED
-- 初始状态
BEGIN TRAN
SELECT * FROM TEACHERS WHERE TID='200003125'
IF @@ROWCOUNT<>0
    BEGIN
        WAITFOR DELAY '00:00:05'
        -- PRINT 模拟实现不可重复读
        SELECT * FROM TEACHERS WHERE TID='200003125'
    END
ROLLBACK TRAN
GO

-- 示例 4（第 11 页，修改后的代码 3，窗口 A）：先执行，两次查询结果相同。
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ
-- 初始状态
BEGIN TRAN
SELECT * FROM TEACHERS WHERE TID='200003125'
IF @@ROWCOUNT<>0
    BEGIN
        WAITFOR DELAY '00:00:05'
        -- PRINT 模拟实现不可重复读
        SELECT * FROM TEACHERS WHERE TID='200003125'
    END
ROLLBACK TRAN
GO

-- 示例 5（第 12 页，代码 5，窗口 A）：先执行，教师号 300000000 须尚未使用。
-- 两次都查到同一行。代码 6 要等 A 回滚才删除成功，这里观察到的是删除被阻塞。
insert into teachers values('300000000','AA','BBB@163.COM',5000)
set transaction isolation level repeatable read
BEGIN TRAN
SELECT * FROM TEACHERS WHERE TID='300000000 '
IF @@ROWCOUNT<>0
    BEGIN
        WAITFOR DELAY '00:00:05'
        SELECT * FROM TEACHERS WHERE TID='300000000'
    END
ROLLBACK TRAN
GO

-- 示例 6（第 13 页，代码 7，窗口 A）：等代码 6 删除后先执行本段，两次查询均为空。
set transaction isolation level serializable
BEGIN TRAN
SELECT * FROM TEACHERS WHERE TID='300000000'
WAITFOR DELAY '00:00:05'
SELECT * FROM TEACHERS WHERE TID='300000000'
ROLLBACK TRAN
GO

-- 实验练习：使用实验 13 的学号 1000。先确认该行
SELECT sid, sname FROM students WHERE sid = '1000';

-- 1：读未提交，演示脏读
SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;
BEGIN TRAN;
    UPDATE students SET sname = 'Lab14' WHERE sid = '1000';
    WAITFOR DELAY '00:00:05';
ROLLBACK TRAN;


-- 2：读已提交，避免脏读
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
BEGIN TRAN;
    UPDATE students SET sname = 'Lab14' WHERE sid = '1000';
    WAITFOR DELAY '00:00:05';
ROLLBACK TRAN;
GO

-- 3①
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
BEGIN TRAN;
    UPDATE students SET sname = 'Lab14' WHERE sid = '1000';
    WAITFOR DELAY '00:00:05';
ROLLBACK TRAN;
GO



-- 3②：REPEATABLE READ，避免不可重复读。
-- 窗口 A 先执行。预期在同一事务中的两次查询都读到原名。
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
BEGIN TRAN;
    SELECT N'第一次读取' AS stage, sid, sname FROM students WHERE sid = '1000';
    WAITFOR DELAY '00:00:05';
    SELECT N'第二次读取' AS stage, sid, sname FROM students WHERE sid = '1000';
COMMIT TRAN;
GO

-- 3③：REPEATABLE READ，幻读
-- 窗口 A 先执行，预期第二次多出窗口 B 插入的行
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
BEGIN TRAN;
    SELECT N'第一次读取' AS stage, sid, sname
				FROM students WITH (FORCESEEK, ROWLOCK)
				WHERE sid BETWEEN '9000001401' AND '9000001409';
    WAITFOR DELAY '00:00:05';
    SELECT N'第二次读取' AS stage, sid, sname
				FROM students WITH (FORCESEEK, ROWLOCK)
				WHERE sid BETWEEN '9000001401' AND '9000001409';
COMMIT TRAN;
GO

-- 4：SERIALIZABLE，阻止幻读
-- 这里先执行，等待期间运行窗口 B 的更新
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
BEGIN TRAN;
    SELECT N'第一次读取' AS stage, sid, sname FROM students WHERE sid = '1000';
    WAITFOR DELAY '00:00:05';
    SELECT N'第二次读取' AS stage, sid, sname FROM students WHERE sid = '1000';
COMMIT TRAN;
GO
