-- (1) 加入约束 U3
ALTER TABLE worker
ADD CONSTRAINT U3 CHECK (Sage >= 0);


-- (2) 插入违反 U3 的记录
INSERT INTO Worker (Number, Name, Sex, Sage, Department)
VALUES ('00004', '赵明', 'M', -1, '测试部');


-- (3) 插入不违反 U3 的记录
INSERT INTO Worker (Number, Name, Sex, Sage, Department)
VALUES ('00005', '玩机器', 'F', 0, '财务部');

SELECT * FROM Worker;


-- (4) 加入约束 U4
ALTER TABLE Worker
ADD CONSTRAINT U4 CHECK (Sage < 0);


-- (5) 创建规则 R2
CREATE RULE R2 AS @value BETWEEN 1 AND 100
GO
EXEC sp_bindrule R2,  'Worker.Sage';

-- (6) 插入违反 R2 的记录，取 101
INSERT INTO Worker (Number, Name, Sex, Sage, Department)
VALUES ('00006', '刘洋', 'M', 101, '市场部');


-- (7) 解除 R2 绑定，重复 (6) 
EXEC sp_unbindrule 'Worker.Sage';

INSERT INTO dbo.worker (Number, Name, Sex, Sage, Department)
VALUES ('00006', '刘洋', 'M', 101, '市场部');

SELECT * FROM Worker WHERE Number = '00006';


-- (8) 加入 R3，令 Sage > 50
CREATE RULE R3 AS @value > 50;
GO

EXEC sp_bindrule R3, 'dbo.worker.Sage';

SELECT * FROM Worker;
