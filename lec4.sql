(1)查询选修C++课程的成绩比姓名为ZNKOO的学生高的所有学生的编号和姓名;
SELECT sid, sname
FROM students
WHERE EXISTS(
				SELECT *
				FROM choices
				WHERE cid = (SELECT cid FROM courses WHERE cname = 'C++') AND choices.sid = students.sid
					AND score > (SELECT score FROM choices 
											WHERE sid = (SELECT sid FROM students WHERE sname = 'ZNKOO')
												AND cid =(SELECT cid FROM courses WHERE cname = 'c++')
										   )
			)

(2)找出和学生883794999或学生850955252的年级一样的学生的姓名;SELECT snameFROM studentsWHERE grade IN (SELECT grade FROM students								WHERE sid = 883794999 OR sid = 850955252								)(3)查询没有选修Java的学生名称;SELECT snameFROM studentsWHERE sid != ALL(SELECT sid FROM choices								WHERE cid = (SELECT cid FROM courses WHERE cname = 'JAVA')								)SELECT sname
FROM students s
WHERE NOT EXISTS (
    SELECT 1
    FROM choices c
    WHERE c.sid = s.sid
      AND c.cid = (
          SELECT cid
          FROM courses
          WHERE cname = 'JAVA'
      )
);(4)找出课时最少的课程的详细信息;SELECT * FROM coursesWHERE [hour] <= ALL(SELECT [hour] FROM courses)SELECT * FROM coursesWHERE [hour] = (SELECT min([hour]) FROM courses)(5)查询工资最高的教师的编号和开设的课程号; SELECT teachers.tid, cid FROM teachers, choices WHERE salary = (SELECT MAX(salary) FROM teachers)	AND teachers.tid = choices.tid(6)找出选修课程ERP成绩最高的学生编号;WITH x AS  (SELECT sid AS sid, score AS b FROM choices WHERE cid = (SELECT cid FROM courses WHERE cname = 'ERP'))SELECT sidFROM  xWHERE b= (SELECT MAX(b) FROM x)(7)查询没有学生选修的课程名称;SELECT cnameFROM coursesWHERE NOT EXISTS(									SELECT *									FROM choices									WHERE courses.cid = choices.cid									)(8)查询讲授课程UML的教师所讲授的所有课程名称;SELECT cnameFROM coursesWHERE cid IN (SELECT cid FROM choices 						WHERE tid IN (												SELECT tid FROM choices 												WHERE cid = (																		SELECT cid FROM courses WHERE cname = 'UML')												)						)(9)使用集合交运算，查询既选修了database又选修了UML课程的学生编号;SELECT sidFROM choicesWHERE choices.cid = (SELECT cid FROM courses WHERE cname = 'database')INTERSECTSELECT sidFROM choicesWHERE cid = (SELECT cid FROM courses WHERE cname = 'UML')(10)使用集合减运算，查询选修了database却没有选修UML课程的学生编号;SELECT sidFROM choicesWHERE choices.cid = (SELECT cid FROM courses WHERE cname = 'database')EXCEPTSELECT sidFROM choicesWHERE cid = (SELECT cid FROM courses WHERE cname = 'UML')