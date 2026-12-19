---
cssclasses:
---

<div class="cover">
  <h1>2024级本科生《数据库系统实验》实验报告</h1>
  <h2>Lecture 13</h2>
  <div class="info">
    <p>班级：计科1班</p>
    <p>姓名：韩宇</p>
    <p style="margin-bottom: 400px;">学号：24319050</p>
    <p class="date" style="font-size: 1em">日期：2026/11/25</p>
  </div>
</div>

<div style="page-break-after: always;"></div>

---

## 一、实验目的

熟悉SQL Server的事务控制语言，能够熟练使用事务控制语言来编写事务处理程序。

## 二、实验内容

在 SQL Server 的 `school` 数据库中通过 SSMS 完成以下操作。

- 编写嵌套事务，在内层插入教师记录失败时回滚外层对学生姓名的修改。
- 在教师工资更新后设置保存点，课程插入失败时回滚到保存点，再提交工资更新。
- 编写带事务的存储过程 `UPDATECOURSEHOUR`，分别使用已有课程号和不存在的课程号测试更新结果。

## 三、实验结果

### （1）编写一个嵌套事务。外层修改students表某记录，内层在teachers表插入一条记录。演示内层插入操作失败后，外层修改操作回滚

外层事务将 `students` 表中学号为 `1000` 的学生姓名改为 `Jojo`，内层事务从 `teachers` 表取最小的已有 `tid`，并用这个编号插入教师记录。插入后用 `@@ERROR` 判断是否出错，失败时回滚到外层事务的起点，并用 `RETURN` 跳过两条提交语句。

```sql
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
```

消息窗口报错 2627，重复的教师编号为 `200003125`，违反了主键约束 `PK_TEACHERS`。随后脚本输出“插入教师失败，全部回滚”。

![[Pasted image 20261125123059.png|626]]

结果窗口显示，学号 `1000` 的学生原名为 `Tom`，事务内更新后为 `Jojo`。开启外层、内层事务时，`@@TRANCOUNT` 依次从 `0` 增加到 `1` 和 `2`。脚本在下一批次查询事务结束后的姓名，现有截图记录了更新前、事务内更新后和回滚提示。

![[Pasted image 20261125123130.png|583]]

### （2）编写一个带有保存点的事务。更新teachers表中数据后，设置事务保存点，然后在表courses中插入数据，如果courses插入数据失败，则回滚到事务保存点。演示courses插入失败，但teachers表更新成功的操作

先查询编号 `200003125` 的教师工资，在事务中将其设为 `6657`，随后设置保存点 `tran_upd_teachers_done`。通过 `INSERT INTO ... SELECT` 取出课程号最小的一行并尝试插回 `courses` 表。发生主键冲突后，回滚到保存点，再提交保存点之前的工资修改。

```sql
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
```

更新前查询显示，教师 `200003125` 的工资为 `3928`。

![[Pasted image 20261125125752.png|602]]

插入课程 `10001` 时违反主键约束 `PK_COURSES`，SQL Server 报错 2627，脚本输出“插入课程失败，回滚到保存点”。

![[Pasted image 20261125125833.png|610]]

事务提交后再次查询，教师 `200003125` 的工资为 `6657`。

![[Pasted image 20261125125849.png|612]]

### （3）编写一个包含事务的存储过程，用于更新courses表的课时。如果更新记录的cid不存在，则输出“课程信息不存在”，其他错误输出“修改课时失败”，如果执行成功，则输出“课时修改成功”。调用该存储过程，演示更新成功与更新失败的操作

创建存储过程 `UPDATECOURSEHOUR`，传入课程号和新课时，由输出参数 `@returnString` 返回提示。事务开始后先检查课程号，找不到记录时将提示设为“课程信息不存在”。若 `UPDATE` 执行后 `@@ERROR` 非零，将提示设为“修改课时失败”。两种情况都通过 `GOTO ONERROR` 跳到同一处回滚并打印提示。更新成功时提交事务，打印“课时修改成功”，再用 `RETURN` 结束过程。

```sql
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
```

SSMS 消息窗口显示存储过程创建成功。

![[Pasted image 20261125131549.png|612]]

```sql
-- 使用课程号 10002，成功
SELECT N'更新前' AS stage, cid, [hour] FROM courses WHERE cid = '10002';
DECLARE @returnString VARCHAR(50);
EXEC UPDATECOURSEHOUR '10002', 95, @returnString OUT;
SELECT N'更新后' AS stage, cid, [hour] FROM courses WHERE cid = '10002';
GO
```

用课程号 `10002` 调用存储过程，结果窗口显示课时由 `88` 改为 `95`。

![[Pasted image 20261125131725.png|617]]

```sql
-- 使用不存在的课程号，失败
DECLARE @returnString VARCHAR(50);
EXEC UPDATECOURSEHOUR 'NOCOURSE13', 95, @returnString OUT;
GO
```

用不存在的课程号调用，消息窗口输出“课程信息不存在”，过程进入回滚分支。现有截图覆盖了更新成功和课程不存在两种情况。

![[Pasted image 20261125131716.png|624]]

## 四、问题&总结

- 前两题都用已有主键构造插入失败。第一题回滚整个外层事务，会撤销学生姓名更新。第二题将保存点设在工资更新之后，回滚到保存点后仍能提交工资修改。
- 检查 `@@ERROR` 时，判断语句要紧跟被检查的 SQL 语句。本次在 `SET XACT_ABORT OFF` 下演示，主键冲突终止了插入语句，脚本仍执行了后续的回滚分支。
- 存储过程可以将不同失败原因写入同一个输出参数，再跳到同一处执行回滚。成功分支需要在 `ONERROR:` 之前执行 `RETURN`，避免提交以后继续执行回滚语句。
