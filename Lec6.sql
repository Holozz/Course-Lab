CREATE VIEW viewc AS
SELECT choices.*, cname
FROM choices, courses
WHERE choices.cid = courses.cid;

CREATE VIEW views AS
SELECT sname, choices.*
FROM students, choices
WHERE students.sid = choices.sid

CREATE VIEW s1 AS
SELECT sid, sname, grade
FROM students
WHERE grade < 1998

SELECT *
FROM views
WHERE sname = 'uxjof'

SELECT students.sid, score
FROM students, choices
WHERE students.sid = choices.sid
	AND choices.cid = (SELECT cid FROM courses WHERE cname = 'UML')

INSERT INTO s1
VALUES ('60000001', 'Lily', 2001)

ALTER VIEW s1 AS
SELECT sid, sname, grade
FROM students
WHERE grade < 1998
WITH CHECK OPTION

INSERT INTO s1
VALUES ('60000001', 'Lily', 1997)

DELETE
FROM s1
WHERE grade = 1999

SELECT *
FROM views
WHERE sname = 'uxjof'

UPDATE views
set score = score+5
WHERE sname='uxjof'

DROP VIEW  s1
DROP VIEW viewc
DROP VIEW views