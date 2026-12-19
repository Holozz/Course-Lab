# Lecture 8：空值处理练习答案

来源：`Lecture 8_空值处理.pptx` 第 16 页，共 6 题。SQL 见同目录的 [Lec8.sql](Lec8.sql)。以下为 2026-10-21 对本机 SQL Server `School` 数据库的查询结果；数据库数据变化后，统计值也可能变化。

## 1. C++ 的选课人数与 NULL 的含义

以 60 分为及格线。当前数据存在同一学生多条 C++ 选课记录，需区分两个统计口径：

| 口径 | 总数 | 成绩及格 | 成绩不及格 | 成绩为 NULL |
| --- | ---: | ---: | ---: | ---: |
| 选课记录数（课件示例的统计口径） | 6031 | 4817 | 724 | 490 |
| 按学号去重的学生人数 | 5876 | 4715 | 722 | 487 |

记录数满足 `6031 = 4817 + 724 + 490`。`NULL` 表示成绩未知或缺失，不等于 0，也不能直接断言为缺考。与其进行 `>= 60`、`< 60` 比较，结果均为 `UNKNOWN`，故不计入这两种比较筛选的结果。判断空值应使用 `IS NULL`。

按学号去重时，47 名学生有不同成绩类别的选课记录，类别间存在交集，所以不能把三类人数直接相加。题目未规定重复记录应选哪一次作为最终成绩，因此这里统计“至少有一条该类记录的学生人数”。

## 2. ORDER BY 对 NULL 的处理

查询 `sid, score`，按 `score ASC` 排序，得到 **6031 行**，其中 **490 行成绩为 NULL**。NULL 行仍出现在结果中，并排在所有非 NULL 成绩之前；如果改为 `DESC`，则排在最后。

SQL 中另外以 `sid` 排序，使同分记录便于查看。

## 3. 加入 DISTINCT 的效果

`SELECT DISTINCT sid, score` 对“学号、成绩”组合去重，结果由 **6031 行减少为 6024 行**，删除了 7 行重复组合。

同一学生的相同成绩会合并；同一学生的多条 NULL 成绩也会合并。不同学生即使成绩都是 NULL，因学号不同，仍保留不同的行。因此，在本题查询中，不能把效果表述为“所有 NULL 合并成一行”。只有单独执行 `SELECT DISTINCT score` 时，NULL 才至多保留一行。

## 4. 按年级分组

实际得到 **15 组**：1991—2004 年各一组，共 14 个已知年级，另有一个 NULL 组。

| 年级 | 学生人数 |
| --- | ---: |
| NULL | 6686 |
| 1991 | 6700 |
| 1992 | 6595 |
| 1993 | 6615 |
| 1994 | 6725 |
| 1995 | 6593 |
| 1996 | 6754 |
| 1997 | 6618 |
| 1998 | 6622 |
| 1999 | 6664 |
| 2000 | 6671 |
| 2001 | 6755 |
| 2002 | 6659 |
| 2003 | 6628 |
| 2004 | 6716 |

`GROUP BY` 把所有年级为 NULL 的学生放在一组。这组表示“年级未知”，并不表示这些学生现实中属于同一个年级。`COUNT(DISTINCT grade)` 忽略 NULL，只返回 14；要统计包括 NULL 组的组数，应对分组结果再执行 `COUNT(*)`。

## 5. 每门课程的集合函数统计

脚本第 (5) 题按 `cid, cname` 分组，返回每门课程的平均分、选课记录数、非空成绩数、空成绩数、最高分及最低分。当前共返回 **50 门课程**。以 C++（10005）为例：

| 平均分 | 选课记录数 | 非空成绩数 | 空成绩数 | 最高分 | 最低分 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 76.017144 | 6031 | 5541 | 490 | 99 | 50 |

`COUNT(*)` 统计全部记录；`COUNT(score)` 只统计非 NULL 成绩。`AVG(score)`、`MAX(score)`、`MIN(score)` 忽略 NULL，因此平均分的分母是 5541，而非 6031，不能将未知成绩当作 0。

若某门课有选课记录但所有成绩均为 NULL，则 `COUNT(*) > 0`、`COUNT(score) = 0`，平均分、最高分、最低分均为 NULL。对没有分组的空输入执行聚合时，`COUNT(*)` 和 `COUNT(score)` 都返回 0，`AVG`、`MAX`、`MIN` 返回 NULL；课件第 13 页“除了 COUNT(*)，其他均返回 NULL”的说法应补上 `COUNT(列名)` 这个例外。

本题将整数成绩转为 `decimal` 再计算平均分，以保留小数。查询使用内连接，仅统计有选课记录的课程；已核对当前全部 50 门课程均有选课记录。

## 6. 使用 ALL 查询最晚入学年级

年级表示入学年份，数值越大，入学越晚。直接使用以下查询，当前数据下返回空集：

```sql
SELECT DISTINCT s.grade
FROM students AS s
WHERE s.grade >= ALL (SELECT grade FROM students);
```

原因是子查询含 NULL。对已知年级，若它小于某个已知值，`ALL` 为 FALSE；若它不小于所有已知值，与 NULL 的比较仍为 UNKNOWN，`ALL` 为 UNKNOWN。外层年级为 NULL 时，与非空子查询的比较也为 UNKNOWN。`WHERE` 只接受 TRUE，故没有结果。

排除未知年级后查询：

```sql
SELECT DISTINCT s.grade AS latest_known_grade
FROM students AS s
WHERE s.grade IS NOT NULL
  AND s.grade >= ALL (
      SELECT grade
      FROM students
      WHERE grade IS NOT NULL
  );
```

实际返回 **2004**，即已知年级中最晚为 2004 级。

若没有 NULL，原查询就能返回最大年级。若全为 NULL，改进查询返回空集，表示没有已知年级可供判断。虽然 `ALL(空集)` 为 TRUE，外层的 `IS NOT NULL` 仍会排除所有未知年级；若学生表本身为空，则外层没有行，结果也为空。

这里确定的是“已知年级中的最晚值”，不能据此判断年级未知的学生是否更晚入学。

## 核对依据

课件定义了本实验的表结构、题目及 SQL Server 环境。另核对了 Microsoft 的 [COUNT 文档](https://learn.microsoft.com/en-us/sql/t-sql/functions/count-transact-sql)、[NULL 与 UNKNOWN 文档](https://learn.microsoft.com/en-us/sql/t-sql/language-elements/null-and-unknown-transact-sql)及[子查询文档](https://learn.microsoft.com/en-us/sql/relational-databases/performance/subqueries)。
