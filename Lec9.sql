-- (1)
CREATE TABLE class (
    class_id varchar(4) NOT NULL,
    name varchar(10),
    department varchar(20),
    CONSTRAINT PK_class PRIMARY KEY (class_id)
);
-- (2) 创建事务 T3嵌套 T4
SET XACT_ABORT OFF;

BEGIN TRANSACTION T3;
INSERT INTO class (class_id, name, department)
VALUES ('0001', '01CSC', 'CS');

BEGIN TRANSACTION T4;
INSERT INTO class (class_id, name, department)
VALUES ('0001', '01CSC', 'CS');

COMMIT TRANSACTION T4;
COMMIT TRANSACTION T3;


SELECT * FROM class;



-- (3) class_id 更新为 NULL。
UPDATE class
SET class_id = NULL
WHERE name = '01CSC';





-- (4) 插入两条 class_id 都为 '0002' 的记录。
INSERT INTO class (class_id, name, department)
VALUES ('0002', '01CSC', 'CS');

INSERT INTO class (class_id, name, department)
VALUES ('0002', '03CSC', 'CS');



SELECT * FROM class;


-- (5) 创建事务并开启回滚
SET XACT_ABORT ON;

BEGIN TRANSACTION T5;
INSERT INTO class (class_id, name, department)
VALUES ('0003', '03CSC', 'CS');

INSERT INTO class (class_id, name, department)
VALUES ('0001', '03CSC', 'CS');

COMMIT TRANSACTION T5;


SELECT * FROM class;
SELECT COUNT(*)  FROM class;


-- (6) 尝试将 name 设置为主键。
BEGIN TRANSACTION T6;

ALTER TABLE class DROP CONSTRAINT PK_class;
ALTER TABLE class ALTER COLUMN name varchar(10) NOT NULL;
ALTER TABLE class ADD CONSTRAINT PK_class_name PRIMARY KEY (name);

COMMIT TRANSACTION T6;

SELECT * FROM class;
