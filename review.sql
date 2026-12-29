--CREATE TABLE Person(
--	[P#] char(8) PRIMARY KEY,
--	Pname varchar(30) NOT NULL,
--	Page int CONSTRAINT CK_age CHECK(Page>18)
--);

--CREATE TABLE ROOM(
--	[R#] char(8) PRIMARY KEY,
--	Rname char(20),
--	Rarea float(10)
--);

--CREATE TABLE PR(
--	[P#] char(8) NOT NULL,
--	[R#] char(8) NOT NULL,
--	CONSTRAINT PK_PR PRIMARY KEY([P#],[R#]),
--	FOREIGN KEY([P#]) REFERENCES Person([P#]) ON DELETE CASCADE,
--	FOREIGN KEY([R#]) REFERENCES Room([R#]) ON DELETE CASCADE
--);

--ALTER TABLE Person ADD Ptype char(10), city varchar(20);
--ALTER TABLE Person DROP CONSTRAINT CK_age;
--ALTER TABLE Room ALTER COLUMN Rname char(40) NULL;
--ALTER TABLE Room DROP COLUMN Rarea;

--CREATE INDEX IX_room ON Room([R#] DESC);
--CREATE UNIQUE INDEX UX_person ON Person(Pname ASC);
--DROP INDEX IX_room ON Room;
--DROP TABLE PR;

--ALTER TABLE Person DROP CONSTRAINT PK_pname;
--ALTER TABLE Person ADD CONSTRAINT PK_p# PRIMARY KEY([P#]);

--use School;
--SELECT x.sid, c.cname, x.score, 1+(x.score-60)*0.1 AS point
--FROM choices x JOIN courses c ON c.cid = x.cid
--WHERE x.sid='800009026' AND x.score>=60
--ORDER BY x.score DESC, c.cid;

--SELECT * FROM students CROSS JOIN courses;
--SELECT * FROM students INNER JOIN choices ON students.sid = choices.sid;

--SELECT
--    ORIGINAL_LOGIN() AS original_login,
--    SUSER_SNAME() AS login_name,
--    USER_NAME() AS user_name,
--    DB_NAME() AS database_name;
--GO

--SELECT name, type_desc, is_disabled
--FROM sys.server_principals
--WHERE type IN ('S', 'U', 'G');
--GO

--SELECT name, type_desc
--FROM sys.database_principals
--WHERE type IN ('S', 'U', 'G');
--GO

--EXECUTE AS USER = '王二';
--EXECUTE AS LOGIN = '王二';
--REVERT;

--SELECT
--    sp.name AS 登录名,
--    sp.type_desc AS 登录类型,
--    dp.name AS 数据库用户名,
--    dp.type_desc AS 用户类型
--FROM sys.server_principals AS sp
--LEFT JOIN sys.database_principals AS dp
--    ON sp.sid = dp.sid
--WHERE sp.type IN ('S', 'U', 'G');
--GO

--CREATE TRIGGER T7 ON worker FOR UPDATE AS
--IF UPDATE(name)
--BEGIN
--	IF EXISTS(SELECT 1 FROM INSERTED AS i JOIN DELETED AS d
--		ON i.number = d.number
--		WHERE i.name IS NULL OR i.name = d.name)
--	BEGIN
--		PRINT '未更改！';
--		ROLLBACK TRAN;
--		RETURN;
--	END;
--END;

--ALTER TRIGGER T7 ON worker FOR UPDATE AS
--IF UPDATE(name)
--BEGIN
--	IF EXISTS(SELECT 1 FROM INSERTED AS i JOIN DELETED AS d
--		ON i.number = d.number
--		WHERE i.name IS NULL OR i.name = d.name)
--	BEGIN
--		PRINT 'Unchanged!';
--		ROLLBACK TRAN;
--		RETURN;
--	END;
--END;
--GO

--SELECT * FROM worker;
--UPDATE worker SET name = '韩' WHERE number = 7;

--SET IMPLICIT_TRANSACTIONS ON;
--SELECT * FROM worker;
--SELECT @@TRANCOUNT;
--COMMIT;

--SET IMPLICIT_TRANSACTIONS OFF;
--SET XACT_ABORT ON;
--BEGIN TRY
--	BEGIN TRAN;
--	SELECT COUNT(*) FROM students
--	WHERE grade = 2000;
--	IF @@ROWCOUNT <> -1 PRINT @@ROWCOUNT;
--	COMMIT TRAN;
--END TRY
--BEGIN CATCH
--	IF XACT_STATE() <> 0 ROLLBACK TRAN;
--	THROW;
--END CATCH;
--SET XACT_ABORT OFF;

DECLARE c CURSOR FOR
	SELECT COUNT(*) FROM students
	WHERE grade < 2000 
	GROUP BY grade ORDER BY grade ASC;
OPEN c;
FETCH NEXT FROM c;
WHILE @@FETCH_STATUS = 0
BEGIN
	FETCH NEXT FROM c;
END;
CLOSE c;
