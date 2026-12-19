CREATE TABLE Stu_Union
(sno CHAR(5) NOT NULL UNIQUE,
 sname CHAR(8),
 ssex CHAR(1),
 sage INT,
 sdept CHAR(20),
 CONSTRAINT PK_Stu_Union PRIMARY KEY (sno) );

 CREATE TABLE Course
 (cno CHAR(4) NOT NULL UNIQUE,
  cname VARCHAR(50) NOT NULL,
  cpoints INT,
  CONSTRAINT PK PRIMARY KEY (cno));

  CREATE TABLE SC
  (sno CHAR(5) REFERENCES Stu_Union (sno) ON DELETE CASCADE,
   cno CHAR(4) REFERENCES Course(cno) ON DELETE CASCADE,
   grade INT,
   CONSTRAINT PK_SC PRIMARY KEY(sno, cno) );

INSERT INTO Stu_Union VALUES ('10001', '李勇', '0', 24, 'EE');
INSERT INTO Stu_Union VALUES ('95002', '王敏', '1', 23, 'CS');
INSERT INTO Stu_Union VALUES ('95003', '王浩', '0', 25, 'EE');
INSERT INTO Stu_Union VALUES ('95005', '王杰', '0', 25, 'EE');
INSERT INTO Stu_Union VALUES ('95009', '李勇', '0', 25, 'EE');
INSERT INTO Course VALUES ('0001', 'ComputerNetworks', 2);
INSERT INTO Course VALUES ('0002', 'Databsae', 3);
INSERT INTO SC VALUES ('95002', '0001', 2);
INSERT INTO SC VALUES ('95002', '0002', 2);

SELECT * FROM Stu_Union
-- (1) 将 SC 中引用 Stu_Union 的外键改为 ON DELETE NO ACTION

ALTER TABLE dbo.SC DROP CONSTRAINT FK__SC__sno__3864608B;

ALTER TABLE dbo.SC ADD CONSTRAINT FK_SC_Stu_Union
									FOREIGN KEY (sno) REFERENCES Stu_Union(sno)
									ON DELETE NO ACTION;

INSERT INTO SC VALUES ('10001', '0001', 2);
INSERT INTO SC VALUES ('10001', '0002', 2);
DELETE FROM Stu_Union WHERE sno = '10001';
SELECT * FROM Stu_Union WHERE sno = '10001';
SELECT * FROM SC WHERE sno = '10001';
GO


-- (2) 将该外键改为 ON DELETE SET NULL

ALTER TABLE dbo.SC DROP CONSTRAINT FK_SC_Stu_Union;
ALTER TABLE dbo.SC ADD CONSTRAINT FK_SC_Stu_Union
									FOREIGN KEY (sno) REFERENCES Stu_Union(sno)
									ON DELETE SET NULL;

ALTER TABLE SC DROP CONSTRAINT FK__SC__cno__395884C4;
ALTER TABLE SC DROP CONSTRAINT PK_SC;

ALTER TABLE SC ALTER COLUMN sno CHAR(5) NULL;
ALTER TABLE SC ALTER COLUMN cno CHAR(4) NULL;

-- 重新建立两个外键，设置删除时置空
ALTER TABLE SC ADD CONSTRAINT FK_SC_Stu_Union
    FOREIGN KEY (sno) REFERENCES Stu_Union(sno)
    ON DELETE SET NULL;

ALTER TABLE SC ADD CONSTRAINT FK_SC_Course
    FOREIGN KEY (cno) REFERENCES Course(cno)
    ON DELETE SET NULL;

DELETE FROM Stu_Union WHERE sno = '10001';
SELECT * FROM Stu_Union
SELECT * FROM SC



-- (3) 在事务 T3 中将 ICBC_Card 的外键改为 SET NULL 并尝试删除学生的一条记录

CREATE TABLE Stu_Card (
    card_id CHAR(14),
    stu_id CHAR(10) REFERENCES students(sid) ON DELETE CASCADE,
    remained_money DECIMAL(10, 2),
    CONSTRAINT PK_stu_card PRIMARY KEY (card_id)
);

INSERT INTO Stu_Card VALUES ('05212567', '800001216', 100.25);
INSERT INTO Stu_Card VALUES ('05212222', '800005753', 200.50);

SELECT * FROM Stu_Card;

CREATE TABLE ICBC_Card (
    bank_id CHAR(20),
    stu_card_id CHAR(14)
        REFERENCES Stu_Card(card_id) ON DELETE CASCADE,
    restored_money DECIMAL(10, 2),
    CONSTRAINT PK_Icbc_card PRIMARY KEY (bank_id)
);

INSERT INTO ICBC_Card VALUES ('955884402312', '05212567', 15000.1);
INSERT INTO ICBC_Card VALUES ('9558844023645', '05212222', 50000.3);

SELECT * FROM ICBC_Card;



SET XACT_ABORT ON;
BEGIN TRANSACTION T3;
ALTER TABLE ICBC_Card DROP CONSTRAINT [FK__ICBC_Card__stu_c__42E1EEFE];

ALTER TABLE dbo.ICBC_Card ADD CONSTRAINT FK_ICBC_StuCard
												FOREIGN KEY (stu_card_id) REFERENCES dbo.Stu_Card(card_id)
												ON DELETE SET NULL;
DELETE FROM dbo.students WHERE sid = '800005753'
COMMIT TRANSACTION T3;

SELECT * FROM dbo.Stu_Card WHERE stu_id = '800005753';


SET XACT_ABORT OFF;

-- (4) 班级学生互助表：每人有且仅有一个帮助对象，对象必须在本表
CREATE TABLE ClassHelp (
    student_id varchar(10) NOT NULL PRIMARY KEY,
    student_name varchar(20) NOT NULL,
    help_id varchar(10) NOT NULL,
    CONSTRAINT FK_ClassHelp_Target 
							FOREIGN KEY (help_id)
							REFERENCES ClassHelp(student_id)
);



-- (5) 学生会部门及部员互参照：部门指定一名评测部员，部员归属部门。
CREATE TABLE Lead_Department (
    department_id varchar(10) NOT NULL UNIQUE,
    department_name varchar(20) NOT NULL,
    leader_id varchar(10) NOT NULL PRIMARY KEY,
    reviewer_id varchar(10) NULL,
	CONSTRAINT UQ_Lead_Department_Leader
							UNIQUE (department_id, leader_id)
);

CREATE TABLE DeptMember (
    member_id varchar(10) NOT NULL PRIMARY KEY,
    member_name varchar(20) NOT NULL,
    department_id varchar(10) NOT NULL,
	leader_id varchar(10) NOT NULL,
    CONSTRAINT UQ_DeptMember_Member
							UNIQUE (department_id, member_id),

    CONSTRAINT FK_Leader
							FOREIGN KEY (department_id, leader_id)
							REFERENCES Lead_Department(department_id, leader_id)
);
ALTER TABLE Lead_Department
ADD CONSTRAINT FK_Reviewer
			FOREIGN KEY (department_id, reviewer_id)
			REFERENCES DeptMember(department_id, member_id);
