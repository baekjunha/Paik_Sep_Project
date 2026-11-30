[CmdletBinding()]
param(
    [string]$ProjectPath = 'C:\VPSync\Paik_Sep_Project',
    [string]$WebAppPath = 'C:\Program Files\Epic Games\UE_5.7\Engine\Plugins\VirtualProduction\RemoteControlWebInterface\WebApp',
    [ValidateRange(10, 3600)]
    [int]$BuildTimeoutSeconds = 1200
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Assert-ExistingPath {
    param(
        [Parameter(Mandatory)]
        [string]$LiteralPath,
        [Parameter(Mandatory)]
        [string]$Description
    )

    if (-not (Test-Path -LiteralPath $LiteralPath)) {
        throw "$Description 경로를 찾을 수 없습니다: $LiteralPath"
    }
}

$projectPathResolved = [System.IO.Path]::GetFullPath($ProjectPath)
$webAppPathResolved = [System.IO.Path]::GetFullPath($WebAppPath)
$sourceAppTs = Join-Path $projectPathResolved 'bak\App.ts'
$sourceReviewPad = Join-Path $projectPathResolved 'bak\vpsync_review_pad.html'
$startBat = Join-Path $webAppPathResolved 'Start.bat'
$serverSourceDir = Join-Path $webAppPathResolved 'Server\src'
$targetAppTs = Join-Path $serverSourceDir 'App.ts'
$publicDir = Join-Path $webAppPathResolved 'Server\public'
$targetReviewPad = Join-Path $publicDir 'vpsync_review_pad.html'

Assert-ExistingPath -LiteralPath $projectPathResolved -Description 'Unreal 프로젝트'
Assert-ExistingPath -LiteralPath $webAppPathResolved -Description 'Remote Control WebApp'
Assert-ExistingPath -LiteralPath $sourceAppTs -Description '백업 App.ts'
Assert-ExistingPath -LiteralPath $sourceReviewPad -Description '백업 ReviewPad HTML'
Assert-ExistingPath -LiteralPath $startBat -Description 'WebApp Start.bat'
Assert-ExistingPath -LiteralPath $serverSourceDir -Description 'WebApp Server 소스 폴더'

$programFilesRoot = [System.IO.Path]::GetFullPath($env:ProgramFiles).TrimEnd('\')
if ($webAppPathResolved.StartsWith($programFilesRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [Security.Principal.WindowsPrincipal]::new($identity)
    if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
        throw 'Program Files 아래 WebApp을 수정하려면 PowerShell을 관리자 권한으로 실행해야 합니다.'
    }
}

$logDir = Join-Path $projectPathResolved 'Saved\VPSyncTransfer'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$stamp = Get-Date -Format 'yyyyMMdd_HHmmss'
$stdoutLog = Join-Path $logDir "WebAppBuild_$stamp.log"
$stderrLog = Join-Path $logDir "WebAppBuild_$stamp.err.log"

$publicBackup = $null
if (Test-Path -LiteralPath $publicDir) {
    $publicBackup = "$publicDir`_backup_$stamp"
    if (Test-Path -LiteralPath $publicBackup) {
        $publicBackup = "$publicBackup`_$([guid]::NewGuid().ToString('N').Substring(0, 8))"
    }
    Move-Item -LiteralPath $publicDir -Destination $publicBackup
    Write-Host "기존 public 보존: $publicBackup"
}

Copy-Item -LiteralPath $sourceAppTs -Destination $targetAppTs -Force
Write-Host "App.ts 배치 완료: $targetAppTs"

$process = Start-Process `
    -FilePath 'cmd.exe' `
    -ArgumentList @('/d', '/c', 'call Start.bat --build') `
    -WorkingDirectory $webAppPathResolved `
    -RedirectStandardOutput $stdoutLog `
    -RedirectStandardError $stderrLog `
    -WindowStyle Hidden `
    -PassThru

$requiredOutputs = @(
    (Join-Path $webAppPathResolved 'Server\build\Server\src\App.js'),
    (Join-Path $publicDir 'index.html'),
    (Join-Path $publicDir 'version.json')
)
$deadline = (Get-Date).AddSeconds($BuildTimeoutSeconds)

while ($true) {
    $missingOutputs = @($requiredOutputs | Where-Object { -not (Test-Path -LiteralPath $_) })
    if ($missingOutputs.Count -eq 0) {
        break
    }

    $process.Refresh()
    if ($process.HasExited) {
        $logTail = if (Test-Path -LiteralPath $stdoutLog) {
            (Get-Content -LiteralPath $stdoutLog -Tail 20) -join [Environment]::NewLine
        } else {
            '(표준 출력 로그 없음)'
        }
        throw "WebApp 빌드가 필요한 파일을 만들기 전에 종료됐습니다. ExitCode=$($process.ExitCode)`n누락: $($missingOutputs -join ', ')`n로그: $stdoutLog`n$logTail"
    }

    if ((Get-Date) -ge $deadline) {
        throw "WebApp 빌드가 제한 시간 ${BuildTimeoutSeconds}초 안에 완료되지 않았습니다. 로그를 확인하세요: $stdoutLog"
    }

    Start-Sleep -Milliseconds 250
}

Copy-Item -LiteralPath $sourceReviewPad -Destination $targetReviewPad -Force

Write-Host ''
Write-Host 'VPSync WebApp 복구 완료' -ForegroundColor Green
Write-Host "ReviewPad: $targetReviewPad"
Write-Host "빌드 로그: $stdoutLog"
if ($publicBackup) {
    Write-Host "이전 public 백업: $publicBackup"
}
Write-Host '참고: Unreal Editor가 꺼져 있으면 로그의 ECONNREFUSED 127.0.0.1:30020은 빌드 실패가 아닙니다.'
