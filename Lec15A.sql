-- Lecture 15 锁冲突与死锁（SQL Server / SSMS）窗口 A
-- 在另一个查询窗口打开 Lec15B.sql，两个窗口分别执行初始化，确认 SPID 不同。
-- 按编号选中对应批次执行。每组结束后确认两个窗口都已退出事务。
USE school;
GO
SET IMPLICIT_TRANSACTIONS OFF;
SET XACT_ABORT OFF;
SET LOCK_TIMEOUT -1;
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
SELECT @@SPID AS spid;
GO

-- 核对实验数据，每条查询应各返回一行。学号 1000 沿用 Lec13、Lec14。
-- 若学号 1000 不存在，两份脚本统一改成同一个已有学号。
SELECT * FROM courses WHERE cid = '10001';
SELECT * FROM teachers WHERE tid = '200003125';
SELECT sid, sname FROM students WHERE sid = '1000';
GO

-- 示例 1（第 5 页）先在 A 执行，保留未提交的更新，再执行 B 的示例 1①。
set transaction isolation level repeatable read

begin tran
update courses set hour=80 where cid='10001'
GO

-- 示例 1（第 6 页）B 查询等待时，在 A 查看 B 的 spid 行，blk 应为 A 的 SPID。
exec sp_who
GO

-- 示例 1 收尾。先回滚以释放锁，等 B 的示例 1①完成。
-- 再重跑 A 的更新，执行 B 的示例 1②验证超时，超时后回到 A 再回滚一次。
IF @@TRANCOUNT > 0
    ROLLBACK TRAN;
GO

-- 示例 2（第 8–9 页）先执行 A，在 5 秒内执行 B 的同一段。
-- 两边都先读到教师记录时，预期一个窗口报 1205，另一个提交并将工资改为 4000。
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ
BEGIN TRAN
    SELECT * FROM TEACHERS WHERE TID='200003125'
    WAITFOR DELAY '00:00:05'
    UPDATE TEACHERS SET SALARY=4000 WHERE TID='200003125'
COMMIT TRAN
    SELECT * FROM TEACHERS WHERE TID='200003125'
GO







-- 1先在 A 更新学生姓名，再运行 B
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
BEGIN TRAN;
    UPDATE students SET sname = 'Lab15' WHERE sid = '1000';
GO

-- 检查其 spid 行的 blk
EXEC sp_who;
GO

-- 回滚
ROLLBACK TRAN;


-- 练习 2 在 A、B 都执行此步骤，两个窗口读到同一学生
SET LOCK_TIMEOUT -1;
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
BEGIN TRAN;
    SELECT sid, sname FROM students WHERE sid = '1000';
GO


--  A先执行，等待时执行 B，有一方会死锁报错
	WAITFOR DELAY '00:00:05'
    UPDATE students SET sname = 'Lab15A' WHERE sid = '1000';
COMMIT TRAN
SELECT N'事务更新后' AS stage, sid, sname FROM students WHERE sid = '1000';



-- 练习 3 如何避免和处理死锁
-- 多个事务按相同顺序访问多条记录，缩短事务，尽快提交或回滚。
-- 对本题的同一行先读后写，可在读时用 UPDLOCK，使第二个事务在读取时等待。
-- 捕获 1205 后，SQL Server 已回滚牺牲事务。应用可稍作随机退避后重新执行整笔事务，限制重试次数。
-- 1222 结束的是等待中的语句。放弃操作时，应用应检查并回滚仍然打开的事务。
