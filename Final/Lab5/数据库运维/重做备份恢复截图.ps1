$ErrorActionPreference = 'Stop'

function Invoke-Lab5ScreenshotSql {
    param([string]$Database, [string]$Sql)
    $Sql | docker exec -i opengauss su - omm -c "gsql -v ON_ERROR_STOP=1 -P pager=off -d $Database -p 5432"
    if ($LASTEXITCODE -ne 0) { throw "数据库 $Database 的 SQL 执行失败。" }
}

function Wait-Lab5Screenshot {
    param([string]$Caption)
    Write-Host ""
    Write-Host $Caption -ForegroundColor Green
    Read-Host '截图后按回车继续' | Out-Null
}

Write-Host 'Lab5 5.7.2 手动备份和恢复截图'
Write-Host '每一步执行后都会暂停。恢复使用一个独立的截图演示库。'
Read-Host '准备好后按回车开始' | Out-Null

$lab5Stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$lab5ArchiveName = "finance-screenshot-$lab5Stamp.dump"
$lab5LinuxArchive = "/tmp/$lab5ArchiveName"
$lab5WindowsArchive = Join-Path $PSScriptRoot "备份\$lab5ArchiveName"
$lab5Database = 'finance_restore_shot_' + ($lab5Stamp -replace '-', '_')

Clear-Host
Write-Host '第 1 张  手动备份成功'
Write-Host 'gs_dump -p 5432 -n finance -F c -f <归档文件> finance'
docker exec opengauss su - omm -c "gs_dump -p 5432 -n finance -F c --dont-overwrite-file -f $lab5LinuxArchive finance"
if ($LASTEXITCODE -ne 0) { throw '备份失败。' }
docker cp "opengauss:${lab5LinuxArchive}" $lab5WindowsArchive
if ($LASTEXITCODE -ne 0) { throw '归档复制失败。' }
$lab5File = Get-Item -LiteralPath $lab5WindowsArchive
Write-Host "归档路径  $($lab5File.FullName)"
Write-Host "文件大小  $($lab5File.Length) 字节"
Wait-Lab5Screenshot '截图范围  备份成功消息和归档路径'

Clear-Host
Write-Host '第 2 张  恢复到独立数据库'
Write-Host "目标数据库  $lab5Database"
Invoke-Lab5ScreenshotSql postgres "CREATE DATABASE $lab5Database WITH ENCODING = 'UTF8';"
docker exec opengauss su - omm -c "gs_restore -p 5432 -d $lab5Database -1 -e $lab5LinuxArchive"
if ($LASTEXITCODE -ne 0) { throw "恢复失败。目标库为 $lab5Database。" }
Invoke-Lab5ScreenshotSql $lab5Database "\conninfo`n\dt finance.*"
Wait-Lab5Screenshot '截图范围  restore operation successful、目标库连接信息和四张表'

Clear-Host
Write-Host '第 3 张  原库与恢复库行数对账'
$lab5CountSql = @'
SELECT current_database() AS database,
       (SELECT count(*) FROM finance.client) AS clients,
       (SELECT count(*) FROM finance.bank_card) AS cards,
       (SELECT count(*) FROM finance.financial_product) AS products,
       (SELECT count(*) FROM finance.financial_asset) AS assets;
'@
Invoke-Lab5ScreenshotSql finance $lab5CountSql
Invoke-Lab5ScreenshotSql $lab5Database $lab5CountSql
Wait-Lab5Screenshot '截图范围  数据库名和两边的四项计数'

$lab5Cleanup = Read-Host "输入 YES 删除本次截图演示库 $lab5Database，直接回车则保留"
if ($lab5Cleanup -ceq 'YES') {
    Invoke-Lab5ScreenshotSql postgres "DROP DATABASE $lab5Database;"
}
Write-Host '截图流程结束。'
