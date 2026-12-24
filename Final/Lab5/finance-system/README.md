# Lab5 银行业务工作台

前端使用 Vue 和 Vite，后端使用 Spring Boot、现有 JDBC 业务层及 openGauss。控制台入口仍是 `org.example.Main`。

## 准备数据库

启动 `opengauss`，在新环境运行 `InitTable` 和 `InitData`，再以 `finance` Schema 的所有者依次执行 `sql/01-transfer-schema.sql` 和 `sql/02-asset-client-index.sql`。转账结构迁移只执行一次。

在 `src/main/resources/db.properties` 填写本地连接参数。密码填写自己设置的值，该配置文件已排除在 Git 之外。

```properties
driver=org.opengauss.Driver
url=jdbc:opengauss://127.0.0.1:8888/finance
username=vladi
password=替换为本地密码
```

## 启动工作台

从项目根目录启动 Java 接口。

```powershell
mvn spring-boot:run
```

在另一个终端启动 Vue。

```powershell
Set-Location frontend
npm ci
npm run dev
```

打开 [本地工作台](http://127.0.0.1:5173/)。前端通过 Vite 将 `/api` 转发到 `127.0.0.1:8090`。两个服务均绑定回环地址，供本机课程演示使用。

## 验证业务

- 客户管理可开户、查看详情、修改、销户。名下有银行卡或资产时会提示先处理对应业务。
- 银行卡页可开卡、销卡。余额不为零时拒绝销卡。
- 理财产品和资产页可查询、申购、赎回。资产列表按客户筛选，每页 12 条，使用上一页和下一页导航。
- 转账页提交后可查回执和资金流水。新办卡的默认余额为零。可以选择执行 `sql/03-demo-transfer-cards.sql`，给课程样例客户新增两张带演示余额的卡，然后使用 `LAB5-DEMO-A` 向 `LAB5-DEMO-B` 转账。重跑不会重置现有演示卡的余额。

当前申购与赎回沿用基础实验的资产登记规则。转账使用银行卡真实账面余额，并在同一个事务内执行扣款、入账和流水写入。

如需在页面上跑一笔有余额的转账，在项目根目录运行下面的 PowerShell 命令。随后刷新转账页即可选择演示卡。

```powershell
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
Get-Content -Raw -Encoding UTF8 .\sql\03-demo-transfer-cards.sql |
    docker exec -i opengauss su - omm -c "gsql -v ON_ERROR_STOP=1 -d finance -p 5432"
```
