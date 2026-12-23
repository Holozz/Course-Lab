-- Lecture 17 游标及游标并发（SQL Server / SSMS）窗口 A
-- 先执行初始化，再按编号选中对应批次执行。练习 3 还要打开 Lec17B.sql。
USE school;
GO
SET IMPLICIT_TRANSACTIONS OFF;
SELECT @@SPID AS spid;
GO

-- 示例 1（第 8 页）：逐行读取教师工号和工资，每次 FETCH 返回一行。
DECLARE cursor_teachers CURSOR FOR
    SELECT tid, salary FROM teachers;
OPEN cursor_teachers;
FETCH NEXT FROM cursor_teachers;
WHILE @@FETCH_STATUS = 0
BEGIN
    FETCH NEXT FROM cursor_teachers;
END;
CLOSE cursor_teachers;
DEALLOCATE cursor_teachers;
GO

-- 示例 2（第 9 页）：找到教师 200003125，将工资改为 4000。
SELECT * FROM teachers WHERE tid = '200003125';
DECLARE @tid char(10), @id char(10) = '200003125';
DECLARE cursor_teachers CURSOR FOR
    SELECT tid FROM teachers;
OPEN cursor_teachers;
FETCH NEXT FROM cursor_teachers INTO @tid;
WHILE @@FETCH_STATUS = 0
BEGIN
    IF @tid = @id
    BEGIN
        UPDATE teachers SET salary = 4000 WHERE tid = @id;
    END;
    FETCH NEXT FROM cursor_teachers INTO @tid;
END;
CLOSE cursor_teachers;
DEALLOCATE cursor_teachers;
SELECT * FROM teachers WHERE tid = '200003125';
GO

-- 示例 3 准备（第 10 页）：课件使用测试教师 2023，本机缺少时可先执行此段。
IF NOT EXISTS (SELECT 1 FROM teachers WHERE tid = '2023')
BEGIN
    INSERT INTO teachers (tid, tname, email, salary)
    VALUES ('2023', 'Lec17', 'lec17@example.com', 3000);
END;
SELECT * FROM teachers WHERE tid = '2023';
GO

-- 示例 3（第 10 页）：确认 2023 是实验用记录后执行，删除后查询应为空。
SELECT * FROM teachers WHERE tid = '2023';
DECLARE @id char(10), @did char(10) = '2023';
DECLARE cursor_teachers CURSOR FOR
    SELECT tid FROM teachers;
OPEN cursor_teachers;
FETCH NEXT FROM cursor_teachers INTO @id;
WHILE @@FETCH_STATUS = 0
BEGIN
    IF @id = @did
    BEGIN
        DELETE FROM teachers WHERE tid = @did;
    END;
    FETCH NEXT FROM cursor_teachers INTO @id;
END;
CLOSE cursor_teachers;
DEALLOCATE cursor_teachers;
SELECT * FROM teachers WHERE tid = '2023';
GO

-- 示例 4（第 11 页）：按游标取出的工资分段更新。每执行一次就重新调薪一次。
DECLARE @tid char(10), @salary int;
DECLARE cursor_teachers CURSOR FOR
    SELECT tid, salary FROM teachers;
OPEN cursor_teachers;
FETCH NEXT FROM cursor_teachers INTO @tid, @salary;
WHILE @@FETCH_STATUS = 0
BEGIN
    IF @salary < 3000
        UPDATE teachers SET salary = @salary + 300 WHERE tid = @tid;
    IF @salary >= 3000 AND @salary < 4000
        UPDATE teachers SET salary = @salary + 200 WHERE tid = @tid;
    IF @salary >= 4000
        UPDATE teachers SET salary = @salary - 200 WHERE tid = @tid;
    FETCH NEXT FROM cursor_teachers INTO @tid, @salary;
END;
CLOSE cursor_teachers;
DEALLOCATE cursor_teachers;
GO


-- 练习 1
DECLARE cursor_teachers CURSOR FOR
    SELECT tid, salary FROM teachers ORDER BY salary DESC, tid;
OPEN cursor_teachers;
FETCH NEXT FROM cursor_teachers;
WHILE @@FETCH_STATUS = 0
BEGIN
    FETCH NEXT FROM cursor_teachers;
END;
CLOSE cursor_teachers;
DEALLOCATE cursor_teachers;
GO

-- 2
DECLARE @salary_demo TABLE (original_salary int, salary int);
INSERT INTO @salary_demo (original_salary, salary)
VALUES (2850, 2850), (3900, 3900), (4000, 4000);
UPDATE @salary_demo SET salary = salary + 300 WHERE salary < 3000;
UPDATE @salary_demo SET salary = salary + 200 WHERE salary >= 3000 AND salary < 4000;
UPDATE @salary_demo SET salary = salary - 200 WHERE salary >= 4000;

SELECT original_salary, salary AS salary_after_three_updates,
       CASE
           WHEN original_salary < 3000 THEN original_salary + 300
           WHEN original_salary < 4000 THEN original_salary + 200
           ELSE original_salary - 200
       END AS salary_after_cursor
FROM @salary_demo
ORDER BY original_salary;
GO


--  3A
SET NOCOUNT ON;
DECLARE @tid char(10);
DECLARE cursor_teachers CURSOR FOR
    SELECT tid FROM teachers;
OPEN cursor_teachers;
FETCH NEXT FROM cursor_teachers INTO @tid;
WHILE @@FETCH_STATUS = 0
BEGIN
    UPDATE teachers SET salary = salary + 100 WHERE tid = @tid;
    FETCH NEXT FROM cursor_teachers INTO @tid;
END;
CLOSE cursor_teachers;
DEALLOCATE cursor_teachers;
SET NOCOUNT OFF;
GO
