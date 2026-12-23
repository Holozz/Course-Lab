$ErrorActionPreference = 'Stop'
$lab5Log = Join-Path $PSScriptRoot 'finance-weekend.log'
$lab5Stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$lab5Name = "finance-weekend-$lab5Stamp"
$lab5ContainerFile = "/tmp/$lab5Name.dump"
$lab5PartialFile = Join-Path $PSScriptRoot "$lab5Name.partial"
$lab5BackupFile = Join-Path $PSScriptRoot "$lab5Name.dump"
$lab5RetentionDays = 5

function Write-Lab5BackupLog {
    param([string]$Message)
    $lab5LogLine = "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')  $Message"
    Add-Content -LiteralPath $lab5Log -Value $lab5LogLine -Encoding UTF8
    Write-Output $lab5LogLine
}

try {
    docker.exe exec opengauss su - omm -c "gs_dump -p 5432 -n finance -F c --dont-overwrite-file -f $lab5ContainerFile finance"
    if ($LASTEXITCODE -ne 0) { throw 'gs_dump failed' }

    docker.exe cp "opengauss:${lab5ContainerFile}" $lab5PartialFile
    if ($LASTEXITCODE -ne 0 -or (Get-Item -LiteralPath $lab5PartialFile).Length -eq 0) {
        throw 'Could not copy a nonempty archive to Windows'
    }
    Move-Item -LiteralPath $lab5PartialFile -Destination $lab5BackupFile
    Write-Lab5BackupLog "BACKUP OK  $lab5BackupFile"

    docker.exe exec opengauss unlink $lab5ContainerFile
    if ($LASTEXITCODE -ne 0) {
        Write-Lab5BackupLog "Temporary archive could not be removed from the container: $lab5ContainerFile"
    }

    # Apply retention only after a new backup has been saved successfully.
    $lab5Cutoff = (Get-Date).ToUniversalTime().AddDays(-$lab5RetentionDays)
    $lab5Expired = @(Get-ChildItem -LiteralPath $PSScriptRoot -File -Filter 'finance-weekend-*.dump' |
        Where-Object { $_.Name -match '^finance-weekend-\d{8}-\d{6}-\d{3}\.dump$' -and $_.LastWriteTimeUtc -lt $lab5Cutoff })
    foreach ($lab5File in $lab5Expired) {
        Remove-Item -LiteralPath $lab5File.FullName
    }
    Write-Lab5BackupLog "RETENTION $lab5RetentionDays days  Removed $($lab5Expired.Count) expired automated archives"
} catch {
    Write-Lab5BackupLog "FAILED  $($_.Exception.Message)"
    throw
}
