-- Lecture 16 日志以及视图操作
-- 在 SSMS 中按步骤执行。管理员和实验用户使用各自的连接。

-- 示例 1 Step1：用 sa 创建李勇的登录名和 school 数据库用户（第 5 页）。
exec sp_addlogin '李勇','123456','school','English'
go
use school
go
exec sp_grantdbaccess '李勇'
go

-- 示例 1 Step2：用 sa 创建视图（第 6 页）。
Use School
go
create view CS_View as
        select * from choices
        where cid='10010'
go

-- 示例 1 Step3：用 sa 授予查询权限（第 7 页）。
USE SCHOOL
GO
GRANT SELECT ON CS_VIEW
                to 李勇
go

-- 示例 1 Step4：切换到李勇的连接查询视图（第 8 页）。
use school
go
select * from cs_view
go

-- 示例 2 Step1：切回 sa，授予 score 列的更新权限（第 9 页）。
USE school
go
grant update on [cs_view]([score])
        to 李勇
go

-- 示例 2 Step2：切回李勇。第 8 页结果中的 500024940 对应选课号 no。
-- 若本机数据不同，选取上面查询结果中的一个选课号。
update cs_view
set score=90
where no='500024940'
go
select * from cs_view where no='500024940'
go

-- 示例 3：切回 sa，读取事务日志（第 11 页）。
DBCC log(school,4)
go
SELECT SUSER_SNAME() AS login_name;
-- 示例 4：在 SSMS 对象资源管理器中展开「管理 → SQL Server 日志」，
-- 双击「当前」或任一存档，在「消息」列查看错误详情（第 12 页）。



-- 1：创建王二和 grade2000 视图
exec sp_addlogin '王二','123456','school','English'
go
use school
go
exec sp_grantdbaccess '王二'
go

create view grade2000 as
        select * from students
        where grade=2000
go




-- 2：用 sa 授予查询权限
grant select on grade2000
        to 王二
go

use school
go
select * from grade2000
go



-- 3：授予 sname 列的更新权限。
grant update on grade2000(sname)
        to 王二
go

-- 4：查看日志

select top 1 * from grade2000 order by sid
go
DBCC log(school,4)

