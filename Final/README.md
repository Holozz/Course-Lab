# 期末大作业总说明

Lab1～Lab4 在华为云 GaussDB 实验沙箱完成。Lab5 在 Windows 本地运行 openGauss，包含 Java 控制台、Spring Boot 接口和 Vue 工作台。

## 提交包目录

压缩包解压后的根目录按下面的结构组织。

```text
README.md （本文件）
实验报告.pdf （实验报告）
SQL/ （sql 脚本）
├── README.md
├── Lab1/
├── Lab2/
├── Lab3/
├── Lab4/
└── Lab5/
Lab5/ （Java 项目代码）
└── finance-system/
    ├── README.md
    ├── pom.xml
    ├── db.properties.example
    ├── src/
    │   ├── main/
    │   └── test/
    ├── sql/
    └── frontend/
```

`src/` 包含 Java 源码和验证程序，`frontend/` 包含 Vue 源码及依赖锁文件。项目内的 [Lab5 README](Lab5/finance-system/README.md) 提供业务入口和运行细节，[SQL README](SQL/README.md) 提供各实验的脚本索引、目标库和证据来源。

提交包使用 `db.properties.example`。实际 `db.properties`、构建产物 `target/` 和 `dist/`、依赖目录 `node_modules/`、数据库备份归档和 Docker 数据卷保留在本地。

## 依赖版本

| 用途        | 实验环境或依赖版本                                                                                                                                      |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Lab1～Lab4  | 华为云 GaussDB 集中式实例和沙箱 Linux ECS，gsql 客户端 GaussDB Kernel V500R001C20 以及沙箱中的 OpenJDK 11.0.10、openGauss JDBC 503.2.T35、MyBatis 3.5.9 |
| Lab5 数据库 | openGauss 7.0.0-RC3，通过 Docker Desktop 的 Linux 容器运行                                                                                              |
| Lab5 Java   | JDK 21（实测 21.0.11）、Maven 3.9.16、Spring Boot 3.5.7、openGauss JDBC 7.0.0-og                                                                        |
| Lab5 前端   | Node.js 24.15.0、npm 11.12.1、Vue 3.5.22、Vite 7.2.2。锁定的 Vite 接受 Node.js `^20.19.0` 或 `>=22.12.0`                                            |

Maven 从 `pom.xml` 解析 Java 依赖。前端使用 `npm ci` 按 `package-lock.json` 安装。下文使用 Windows PowerShell 7。

## Lab5 数据库与应用配置

### 启动 openGauss

已有本项目使用的容器时运行 `docker start opengauss`。新环境从提交包根目录执行以下命令，按提示设置 openGauss 容器的管理员口令。

```powershell
$env:GS_PASSWORD = Read-Host -MaskInput '设置 openGauss 容器管理员口令'
try {
    docker run -d --name opengauss --privileged=true `
        -p 127.0.0.1:8888:5432 -e GS_PASSWORD `
        -v lab5-finance-data:/var/lib/opengauss/data `
        opengauss/opengauss-server:latest
} finally {
    Remove-Item Env:GS_PASSWORD
}
docker logs --tail 30 opengauss
```

本实验使用的镜像在 `SELECT version();` 中返回 openGauss 7.0.0-RC3。宿主机连接地址为 `127.0.0.1:8888`，容器内 gsql 连接 5432。

### 执行 SQL 的顺序

Lab1～Lab4 对应沙箱实验，具体细节按 [SQL README](SQL/README.md) 各节使用。前四个实验的脚本按课程手册和截图整理，其中 Lab3 区分手册示例与沙箱记录。从零运行 Lab5 的 Java 项目可以参考下面的顺序。

1. 在提交包根目录执行 `docker cp .\SQL\Lab5 opengauss:/tmp/`，将初始化和项目脚本复制到容器的 `/tmp/Lab5`。
2. 用管理员连接容器内的 `postgres`，在 gsql 中设置本地的 `vladi` 口令并执行 `00-create-finance.sql`，新建开发库、用户和模式。已有环境从其尚未完成的步骤接续。

   ```powershell
   docker exec -it opengauss su - omm -c 'gsql -v ON_ERROR_STOP=1 -d postgres -p 5432'
   ```

   ```sql
   \set vladi_password '替换成自设的应用用户口令'
   \i /tmp/Lab5/init/00-create-finance.sql
   \q
   ```
3. 改用 `vladi` 连接 `finance`，按顺序建表、导入样例、迁移转账结构及创建联合索引。下面的 01、02 初始化脚本也可以用 Java 的 `InitTable` 和 `InitData` 替代。转账迁移在同一数据库执行一次。演示卡脚本可在转账验证前执行一次。

   ```powershell
   docker exec -it opengauss su - omm -c 'gsql -v ON_ERROR_STOP=1 -h 127.0.0.1 -U vladi -d finance -p 5432'
   ```

   ```sql
   \i /tmp/Lab5/init/01-init-table.sql
   \i /tmp/Lab5/init/02-init-data.sql

   BEGIN;
   \i /tmp/Lab5/project/01-transfer-schema.sql
   COMMIT;

   \i /tmp/Lab5/project/02-asset-client-index.sql
   -- 转账演示需要带余额的样例卡时执行
   \i /tmp/Lab5/project/03-demo-transfer-cards.sql
   ```
4. 主备、恢复、系统目录、授权和性能试验脚本见 [Lab5 实测 SQL](SQL/README.md#实测-sql)。性能对照在独立的 `finance_perf` 中执行。开发库的索引迁移与性能库的加索引对照分别运行。

### 配置 JDBC

在 `Lab5/finance-system` 目录中创建本地配置。已有配置文件时继续使用原文件并核对连接参数。

```powershell
Set-Location .\Lab5\finance-system
if (-not (Test-Path -LiteralPath '.\src\main\resources\db.properties')) {
    New-Item -ItemType Directory -Force '.\src\main\resources' | Out-Null
    Copy-Item -LiteralPath '.\db.properties.example' -Destination '.\src\main\resources\db.properties'
}
```

编辑 `src/main/resources/db.properties`，填写步骤 2 为 `vladi` 设置的实际口令。

```properties
driver=org.opengauss.Driver
url=jdbc:opengauss://127.0.0.1:8888/finance
username=vladi
password=替换成自设的应用用户口令
```

## 编译与启动

### 网页工作台

在 `Lab5/finance-system` 目录编译并启动后端。

```powershell
mvn "-DskipTests" package
mvn spring-boot:run
```

另开一个终端，从提交包根目录启动前端。

```powershell
Set-Location .\Lab5\finance-system\frontend
npm.cmd ci
npm.cmd run dev
```

打开 [本地工作台](http://127.0.0.1:5173/)。后端监听 `127.0.0.1:8090`，Vite 将 `/api` 请求代理到后端。完成前端依赖安装后，`npm.cmd run build` 可以生成 `frontend/dist`，开发演示使用上述 dev 命令。

### 控制台和回归验证程序

在 `Lab5/finance-system` 打包并从构建产物中提取运行依赖。以下两条 Java 命令分别启动控制台和转账回归程序，可按需要单独执行。

```powershell
mvn "-DskipTests" package
New-Item -ItemType Directory -Force '.\target\console-runtime' | Out-Null
Push-Location '.\target\console-runtime'
try {
    jar -xf '..\finance-system-1.0-SNAPSHOT.jar' BOOT-INF/lib
} finally {
    Pop-Location
}
$runtimeClasspath = 'target/console-runtime/BOOT-INF/lib/*'

java -cp "target/classes;$runtimeClasspath" org.example.Main
java -cp "target/test-classes;target/classes;$runtimeClasspath" org.example.service.TransferServiceCheck
```

## 主要功能验证

这里只给出本地的 Lab5 验证

### Lab5 工作台与数据库

| 功能             | 验证操作                                                                                    | 预期结果                                                                                                             |
| ---------------- | ------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| 接口与初始化     | 后端启动后访问 [概览接口](http://127.0.0.1:8090/api/overview)，也可打开网页的业务概览        | 新库初始化后有客户 10、银行卡 10、产品 4、资产 4，添加演示卡后银行卡增至 12                                          |
| 客户与银行卡     | 开一个测试客户、修改资料并查看详情，再为该客户开卡。保留卡片时尝试销户                      | 详情显示更新后的资料与名下卡片，有卡时拒绝销户                                                                       |
| 理财产品与资产   | 为测试客户申购产品，按该客户筛选资产，再赎回。超过 12 条时检查翻页                          | 申购后增加一条持有记录，赎回后该记录移除。分页时每页最多 12 条                                                       |
| 网页转账与流水   | 首次加载演示卡后，用 `LAB5-DEMO-A` 向 `LAB5-DEMO-B` 转账 66.00 元，再以卡号查流水       | 初始余额为 1000.00 和 100.00 时，两张卡分别变为 934.00 和 166.00，新增 66.00 元流水，流水编号与回执相同              |
| 异常转账与回滚   | 在网页提交负金额或超过付款卡余额的金额。额外运行 `TransferServiceCheck`                   | 网页拒绝请求。回归程序验证正常转账、余额不足、入账溢出回滚和有余额销卡限制，测试数据随外层事务回滚                   |
| 联合索引优化     | 在独立 `finance_perf` 中按 11 → 12 → 13 → 14 → 13 的顺序对照，13 在索引前后各运行三次 | 同一条查询都返回客户 42 的 30 行。报告中扫描方式由顺序扫描变为位图扫描，仍保留排序                                   |
| 备份、权限和主备 | 按实测脚本说明单独执行恢复对账与授权查询；主备操作使用独立实验实例                          | 恢复校验比较四表行数、字段及对象定义；权限测试依次出现模式拒绝、表拒绝、授权后查询成功；切回后备机可读到三条探针记录 |

演示卡脚本重复执行时保留已有余额，因此重复演示以页面显示的当前余额作为起点。资产申购与赎回在基础实验中维护持有记录，卡间转账才修改银行卡账面余额。
