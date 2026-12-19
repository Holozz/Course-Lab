-- Lecture 13：事务（SQL Server / SSMS）
-- 示例和练习可以分段执行。每段从无未提交事务的查询窗口开始。
-- 练习只需要 school 的基础数据，不依赖本讲示例的执行结果。
USE school;
GO

-- 实验示例：课件第 4–11 页
-- 课件截图中的批处理边界以 GO 分隔。
SET IMPLICIT_TRANSACTIONS OFF;
SET XACT_ABORT OFF;
GO

-- 示例 1（第 4 页）：银行卡转账 100 元至校园卡。
-- 需要 ICBC_Card、Stu_Card 中都有校园卡号 05212222 对应的记录。
-- 若 Lec10 已删除关联学生 800005753，需先核对并准备这些记录。
use school
go
begin tran
update icbc_card
set restored_money=restored_money-100
where stu_card_id='05212222'

update stu_card
set remained_money =remained_money+100
where card_id='05212222'
commit tran
go

-- 示例 2（第 5 页）：批处理中插入重复主键失败，课时仍被更新。
select * from courses where cid='10002'
go

Update courses set hour=90 where cid='10002'
Insert teachers values('1234567895','MY','MY@ZSU.EDU.CN',3000)
go

select * from courses where cid='10002'
go

-- 第 5 页建议自行验证的事务对照：用 91 区分本次更新与批处理已写入的 90。
BEGIN TRY
    BEGIN TRAN;
    UPDATE courses SET hour = 91 WHERE cid = '10002';
    INSERT teachers VALUES ('1234567895', 'MY', 'MY@ZSU.EDU.CN', 3000);
    COMMIT TRAN;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0
        ROLLBACK TRAN;
    PRINT ERROR_MESSAGE();
END CATCH;

SELECT * FROM courses WHERE cid = '10002';
GO

-- 示例 3（第 6 页）：观察嵌套事务计数 0 → 1 → 2 → 1 → 0。
SELECT 'BEFORE TRANSACTION:' AS HINT,@@TRANCOUNT AS TRANACTIONCOUNT
BEGIN TRAN
SELECT 'THE FIRST TRANSACTION STARTS:' AS HINT,@@TRANCOUNT AS TRANACTIONCOUNT
    SELECT TOP 1 * FROM CHOICES
    BEGIN TRAN
        SELECT 'THE SECOND TRANSACTION STARTS:' AS HINT,@@TRANCOUNT AS TRANACTIONCOUNT
    COMMIT TRAN
    SELECT 'THE SECOND TRANSACTION COMMITS' AS HINT,@@TRANCOUNT AS TRANACTIONCOUNT
ROLLBACK TRAN
    SELECT 'THE FIRST TRANSACTION ROLL BACK' AS HINT,@@TRANCOUNT AS TRANACTIONCOUNT
GO

-- 示例 4（第 7 页）：删除触发器中的事务计数。
CREATE TRIGGER TD_COURSE ON COURSES
    FOR DELETE
AS
    DECLARE @INFO VARCHAR(255)
    SELECT @INFO='触发器中的事务数据为： '+CONVERT(VARCHAR(2),@@TRANCOUNT)
    PRINT @INFO
RETURN
GO

print '删除操作以前触发器中事务数为:' + convert(varchar(2), @@TRANCOUNT);

delete from COURSES
where cid='10052'

print '删除操作之后触发器中事务数为:' + convert(varchar(2), @@TRANCOUNT);
GO

-- 示例 5（第 8 页）：在存储过程中插入课程。
-- 保留课件原样：成功分支 COMMIT 后会继续执行 ONERROR 下的语句。
-- 首次成功插入 10051 时，课件也显示了重复打印和无对应事务可回滚的错误。
CREATE PROCEDURE INSERTCOURSEINFO
    @courseid char(10),
    @coursename varchar(30),
    @hour int,
    @returnString varchar(100) out
AS
BEGIN TRAN
    IF EXISTS( SELECT CID FROM COURSES WHERE CID=@COURSEID)
        BEGIN
            SELECT @returnString='课程信息已经存在'
            GOTO ONERROR
        END
    --新增课程信息
    INSERT INTO COURSES VALUES(@courseid,@courseName,@hour)
    IF @@ERROR<>0
        BEGIN
            SELECT @returnString='新增课程信息失败'
            GOTO ONERROR
        END
---------错误处理
    SELECT @returnString='新增课程信息成功'
    PRINT @returnString
    COMMIT TRAN
ONERROR:
    PRINT @returnString
    ROLLBACK TRAN
GO

declare @courseid char(10)
declare @coursename varchar(30)
declare @hour int
declare @returnString varchar(100)
exec INSERTCOURSEINFO '10001','english',90,@returnString out
GO

declare @courseid char(10)
declare @coursename varchar(30)
declare @hour int
declare @returnString varchar(100)
exec INSERTCOURSEINFO '10051','english',90,@returnString out
GO

-- 示例 6（第 9 页）：命名事务，插入重复教师编号。
-- 课件使用的回滚名称找不到对应的外层事务或保存点，会报 6401。
BEGIN TRAN tran_upd_courses
    update courses
    set hour=60
    where cid='10001'
    BEGIN TRAN tran_upd_teachers
        insert into teachers
        values('1234567890','zs','my@zsu.edu.cn',3000)
    IF @@ERROR!=0
        BEGIN
        -------撤消事务
        ROLLBACK TRAN tran_upd_teacher
        PRINT '更新教师表失败'
        RETURN
        END
    --提交内层事务
    COMMIT TRAN tran_upd_teachers
    ----提交外层事务
    COMMIT TRAN tran_upd_courses
GO

-- 补充收尾：在运行第 9 页代码的同一窗口回滚它遗留的事务。
IF @@TRANCOUNT > 0
    ROLLBACK TRAN tran_upd_courses;
GO

-- 示例 6（第 10 页）：插入课件中尚不存在的教师编号。
BEGIN TRAN tran_upd_courses
    update courses
    set hour=60
    where cid='10001'
    BEGIN TRAN tran_upd_teachers
        insert into teachers
        values('1234567899','zs','my@zsu.edu.cn',3000)
    IF @@ERROR!=0
        BEGIN
        -------撤消事务
        ROLLBACK TRAN tran_upd_teacher
        PRINT '更新教师表失败'
        RETURN
        END
    --提交内层事务
    COMMIT TRAN tran_upd_teachers
    ----提交外层事务
    COMMIT TRAN tran_upd_courses
GO

-- 补充收尾：如果重复演示导致插入失败，结束本段遗留的事务。
IF @@TRANCOUNT > 0
    ROLLBACK TRAN tran_upd_courses;
GO

-- 示例 7（第 11 页）：回滚至保存点，保留更新课程课时的操作。
select * from COURSES
where cid='10001'

BEGIN TRAN tran_upd_courses
    update courses
    set hour=46
    where cid='10001'
-----设置事务保存点
    SAVE TRAN tran_upd_teachers_done
    insert into teachers
    values('1234567890','zs','my@zsu.edu.cn',3000)
    IF @@ERROR!=0 OR @@ROWCOUNT>1
        BEGIN
        -----撤消事务
        ROLLBACK TRAN tran_upd_teachers_done
        PRINT '更新教师表信息失败!'
        RETURN
        END
    ---提交事务
COMMIT TRAN tran_upd_courses
go

select * from COURSES
where cid='10001'
GO

-- 补充收尾：插入失败时，课件中的 RETURN 跳过了 COMMIT。
-- 上面的查询可读到当前会话尚未提交的 46，在这里提交保存点前的更新。
IF XACT_STATE() = 1
    COMMIT TRAN tran_upd_courses;
ELSE IF XACT_STATE() = -1
    ROLLBACK TRAN tran_upd_courses;
GO

-- 实验练习：课件第 12 页
USE school;
GO
SET IMPLICIT_TRANSACTIONS OFF;
SET XACT_ABORT OFF;
GO

-- 1：内层插入重复教，外层回滚

SELECT N'更新前' AS stage, sid, sname FROM students WHERE sid = '1000';

SELECT 'BEFORE TRANSACTION:' AS HINT,@@TRANCOUNT AS TRANACTIONCOUNT
BEGIN TRAN tran_upd_students;

			SELECT 'The 1st TRANSACTION starts:' AS HINT,@@TRANCOUNT AS TRANACTIONCOUNT
			UPDATE students
							SET sname = 'Jojo'
							WHERE sid = '1000';

			SELECT N'事务内更新后' AS stage, sid, sname FROM students WHERE sid = '1000';

			BEGIN TRAN tran_ins_teachers;

						SELECT 'The 2nd TRANSACTION starts:' AS HINT,@@TRANCOUNT AS TRANACTIONCOUNT
						INSERT INTO teachers
												SELECT TOP (1) tid, 'zs', 'my@zsu.edu.cn', 3000
												FROM teachers
												ORDER BY tid;
						IF @@ERROR != 0
								BEGIN
											ROLLBACK TRAN tran_upd_students;
											PRINT N'插入教师失败，全部回滚';
											RETURN;
						END

			COMMIT TRAN tran_ins_teachers;
COMMIT TRAN tran_upd_students;
GO


SELECT N'事务结束后' AS stage, sid, sname FROM students WHERE sid = '1000';
GO

-- 2：内层事务插入失败后回滚到保存点
SELECT MIN(tid) FROM teachers;

SELECT N'更新前' AS stage, *
			FROM teachers
			WHERE tid = 200003125;

BEGIN TRAN tran_upd_teachers;
			UPDATE teachers
			SET salary = 6657
			WHERE tid = 200003125 ;
			-- 保存点
			SAVE TRAN tran_upd_teachers_done;

			-- 插入原表的第一行
			INSERT INTO courses (cid, cname, [hour])
						SELECT TOP (1) cid, cname, [hour]
						FROM courses
						ORDER BY cid;

			IF @@ERROR != 0 OR @@ROWCOUNT > 1
			BEGIN
					-- 撤销事务
					ROLLBACK TRAN tran_upd_teachers_done;
					PRINT N'插入课程失败，回滚到保存点';
			END;

		-- 回滚后，提交工资修改。
COMMIT TRAN tran_upd_teachers;
GO

SELECT N'事务结束后' AS stage, *
FROM teachers
WHERE tid = 200003125;
GO

-- 3：在存储中使用事务
CREATE PROCEDURE UPDATECOURSEHOUR
    @courseid CHAR(10),
    @hour INT,
	@returnString VARCHAR(50) out
AS
BEGIN TRAN tran_upd_course_hour;
			IF NOT EXISTS (SELECT 1 FROM courses WHERE cid = @courseid)
			BEGIN
				SET @returnString = N'课程信息不存在';
				GOTO ONERROR;
			END;

			UPDATE courses
			SET [hour] = @hour
			WHERE cid = @courseid;

			IF @@ERROR <> 0
			BEGIN
				SET @returnString = N'修改课时失败';
				GOTO ONERROR;
			END;

			COMMIT TRAN tran_upd_course_hour;
			SET @returnString = N'课时修改成功';
			PRINT @returnString;
			RETURN;

ONERROR:
    ROLLBACK TRAN tran_upd_course_hour;
    PRINT @returnString;
GO

-- 使用课程号 10002，成功
SELECT N'更新前' AS stage, cid, [hour] FROM courses WHERE cid = '10002';
DECLARE @returnString VARCHAR(50);
EXEC UPDATECOURSEHOUR '10002', 95, @returnString OUT;
SELECT N'更新后' AS stage, cid, [hour] FROM courses WHERE cid = '10002';
GO

-- 使用不存在的课程号，失败
DECLARE @returnString VARCHAR(50);
EXEC UPDATECOURSEHOUR 'NOCOURSE13', 95, @returnString OUT;
GO
