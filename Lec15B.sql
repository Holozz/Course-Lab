-- Lecture 15 锁冲突与死锁（SQL Server / SSMS）窗口 B
-- 在另一个查询窗口打开 Lec15A.sql，两个窗口分别执行初始化，确认 SPID 不同。
-- 按编号选中对应批次执行。每组结束后确认两个窗口都已退出事务。
USE school;
GO
SET IMPLICIT_TRANSACTIONS OFF;
SET XACT_ABORT OFF;
SET LOCK_TIMEOUT -1;
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
SELECT @@SPID AS spid;
GO

-- 示例 1①（第 6 页）A 更新课程后执行。查询会等到 A 回滚，期间在 A 运行 sp_who。
set transaction isolation level repeatable read
begin tran
  select * from courses where cid='10001'
commit tran
GO

-- 示例 1②（第 7 页）A 再次更新并保留事务后执行，约 2 秒后报 1222。
set transaction isolation level repeatable read
set lock_timeout 2000
begin tran
  select * from courses where cid='10001'
commit tran
GO

-- 示例 1② 收尾。超时后单独执行，清理可能残留的事务并恢复默认锁等待时间。
IF @@TRANCOUNT > 0
    ROLLBACK TRAN;
SET LOCK_TIMEOUT -1;
GO

-- 示例 2（第 8–9 页）在 A 的 5 秒延时内执行。预期有一个窗口报 1205。
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ
BEGIN TRAN
    SELECT * FROM TEACHERS WHERE TID='200003125'
    WAITFOR DELAY '00:00:05'
    UPDATE TEACHERS SET SALARY=4000 WHERE TID='200003125'
COMMIT TRAN
    SELECT * FROM TEACHERS WHERE TID='200003125'
GO


-- B 被阻塞。A 回滚后，查询返回原名。
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
SELECT sid, sname FROM students WHERE sid = '1000';
GO


-- A 再次执行更新后运行本段。预计等待约 2 秒并报 1222。
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
SET LOCK_TIMEOUT 2000;
SELECT sid, sname FROM students WHERE sid = '1000';
GO


-- 练习 2
SET LOCK_TIMEOUT -1;
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
BEGIN TRAN;
    SELECT sid, sname FROM students WHERE sid = '1000';
GO



-- A 更新开始等待后执行

	WAITFOR DELAY '00:00:05';
    UPDATE students SET sname = 'Lab15B' WHERE sid = '1000';
COMMIT TRAN
SELECT N'事务更新后' AS stage, sid, sname FROM students WHERE sid = '1000';




