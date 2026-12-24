# 期末项目 SQL 脚本

本目录按实验归档，包含《GaussDB案例》与原始截图整理稿、Lab5 项目原文件、Java 初始化 SQL 和实测命令。课程样例数据来自手册或原项目。脚本为 UTF-8，含 `\c`、`\copy` 等元命令的文件在 gsql 中运行。同组文件按编号使用，数据库由各小节指定。

## Lab1 · 部署与连接

| 顺序 | 文件 | 目标会话 |
| --- | --- | --- |
| 1 | [创建 devdb](Lab1/01-create-devdb.sql) | 沙箱管理员连接 `postgres` |
| 2 | [创建 hccdp](Lab1/02-create-hccdp.sql) | 沙箱管理员连接 `devdb` |
| 3 | [连接验证](Lab1/03-verify-connection.sql) | 以 `hccdp` 连接 `devdb` |

原始操作中的 SSH、工具解压、控制台建实例属于 Shell 或界面步骤。设置 `hccdp_password` 变量后执行第 2 项。真实口令只在本机 gsql 会话中设置。

## Lab2 · 常规 SQL

使用空的 GaussDB A 兼容练习库。依次执行 01 数据类型、02 表与约束、视图和索引、03 函数、04 三张样例表 DDL、05 样例数据、06 查询、07 插入更新和删除。05 会以相对路径引用 `client.sql`、`bank_card.sql` 和 `insurance.sql`。02 中约束拒绝是预期输出，07 最后回滚，防止演示删除破坏种子数据。

初始样本为 4 名客户、5 张银行卡和 5 份保单。内、左、右、全连接预期分别为 2、4、5、7 行。

## Lab3 · JDBC 与 MyBatis

| 文件 | 用途 |
| --- | --- |
| [00-create-db-test.sql](Lab3/00-create-db-test.sql) | 将 DAS 的库和模式创建整理为等价 SQL |
| [01-jdbc-manual-student.sql](Lab3/01-jdbc-manual-student.sql) | 课程手册 `labdb.course_lab.student` 示例 |
| [02-jdbc-sandbox.sql](Lab3/02-jdbc-sandbox.sql) | 沙箱 `db_test.schema_test` 中建表、增删改查、批处理数据规模与第 100 页的 SQL 等价复现 |
| [03-mybatis-goods.sql](Lab3/03-mybatis-goods.sql) | 沙箱 DAS 商品表、7 条记录和 Mapper 的两种查询 |

02 和 03 使用 `db_test`，01 用手册的 `labdb`，两组示例分开。02 的字段类型、更新赋值和批次 UUID 是为重放整理的字段值；实际 JDBC 游标、逐条与批量耗时来自原 Java 终端截图。03 的前两条商品日期在留图中不可辨，脚本记为 NULL，其他展示字段按运行结果核对。

## Lab4 · 管理与运维

01 在沙箱 `postgres` 执行，脚本分管理员和 `joe` 两个登录身份。需要在起始 gsql 会话设置 `joe_password`、`tpcds_manager_password`、`manager_password` 和 `senior_manager_password`。首次查询预期权限拒绝。02 在 ECS 上的 gsql 执行，CSV 路径为 `/tmp/test_table_export.csv`。03 对应系统目录查询。04 为手册中 `lab_reader` 只读授权的独立对照，需要手册中的 `labdb.course_lab.student` 与 `student_view_password` 变量。

云端备份策略及恢复确认属于控制台操作。报告记录到 `backup-01` 恢复到当前实例的确认界面。

## Lab5 · 本地 openGauss

### 开发库初始化及项目脚本

- `Lab5/init/00-create-finance.sql` 用于新环境建库、建用户和模式。管理员设置 `vladi_password` 后连接 `postgres` 执行。
- `Lab5/init/01-init-table.sql` 与 `Lab5/init/02-init-data.sql` 以 `vladi` 在 `finance` 中执行。四条 DDL 及四组种子 INSERT 取自 `InitTable.java`、`InitData.java`。种子文件保留了四表全空才导入的条件。SQL 初始化与 Java 初始化任选一套。
- `Lab5/project/01-transfer-schema.sql`、`02-asset-client-index.sql`、`03-demo-transfer-cards.sql` 是项目 `finance-system/sql` 中的原文件。依次执行。01 在一个事务内应用一次，02 独立运行其 `ANALYZE`，03 为可选演示卡。

### 实测 SQL

| 文件编号 | 操作 | 目标 |
| --- | --- | --- |
| 01 | JDBC、表定义、四表行数及资产联查 | 开发库 `finance` |
| 02–05 | 主备探针建表、三阶段写入及备机读取 | 独立 `master`、`slave` 容器的 `postgres` |
| 06–07 | 创建独立恢复库、逐表逐字段及对象定义核对 | `postgres`、`finance`、`finance_restore` |
| 08–09 | 参数作用域、系统目录、模式及表权限 | 开发库 `finance` 的管理员会话 |
| 10、15 | 转账迁移对照、Java 回归测试中的参数化 SQL | 已迁移的开发库或独立恢复库 |
| 11–14 | 建性能库、造 30 万行、同查询执行计划、创建试验索引 | `postgres` 建库，之后切换独立 `finance_perf` |
| 16 | 网页分页、演示卡余额及流水只读核对 | 开发库 `finance` |

主备脚本的顺序为 02 写初始主库、05 读备库，完成角色切换后 03 写新主库、05 读新备库，再切回后 04 写主库、05 读备库。节点角色由 Shell 中的 `gs_ctl query` 核对，计划内切换使用 `gs_ctl switchover`，均不属于 SQL。

备份恢复使用容器 Shell 命令 `gs_dump -p 5432 -n finance -F c -f <归档路径> finance` 和 `gs_restore -p 5432 -d finance_restore -1 -e <归档路径>`。执行 07 时分别连接原库和恢复库。全字段行数据和对象定义的比较使用 `gsql -At` 输出，不比较两库的数据库名称列。

性能顺序为 11 → 12 → 13（基线三次）→ 14 → 13（加索引后三次）。数据规模为 30 万条资产、1 万名模拟客户、目标客户 42 的记录 30 条。`finance` 的项目索引与 `finance_perf` 的对照索引各在自己的库中操作。

授权脚本预期有两次拒绝，第三次返回 10 行，测试角色及授权最终回滚。15 只定义回归测试用到的参数化语句，转账用例由 Java `TransferServiceCheck` 驱动。定时备份调度由原 PowerShell 脚本管理。

## 本次校验

在 openGauss 7.0.0-RC3 的隔离事务中检查了 Lab2 样例与连接查询、Lab3 分页及商品数据、Lab5 建表和初始化、项目迁移 DDL、演示卡、预编译查询及三级授权。校验用临时模式和角色已回滚。另只读核对了现有性能库的数据量。沙箱原环境已结束，云端专属步骤以手册、截图和实测记录为依据。
