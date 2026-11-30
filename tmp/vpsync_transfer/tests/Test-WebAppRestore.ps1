$ErrorActionPreference = 'Stop'

$scriptPath = Join-Path $PSScriptRoot '..\WebApp_복구.ps1'
$fixtureRoot = Join-Path $PSScriptRoot 'fixture'
$projectPath = Join-Path $fixtureRoot 'Paik_Sep_Project'
$webAppPath = Join-Path $fixtureRoot 'WebApp'

if (Test-Path -LiteralPath $fixtureRoot) {
    Remove-Item -LiteralPath $fixtureRoot -Recurse -Force
}

New-Item -ItemType Directory -Force -Path (Join-Path $projectPath 'bak') | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $webAppPath 'Server\src') | Out-Null

Set-Content -LiteralPath (Join-Path $projectPath 'bak\App.ts') -Encoding UTF8 -Value '// restored App.ts'
Set-Content -LiteralPath (Join-Path $projectPath 'bak\vpsync_review_pad.html') -Encoding UTF8 -Value '<html>review pad</html>'

$fakeBuild = @'
@echo off
mkdir "%~dp0Server\build\Server\src" 2>nul
mkdir "%~dp0Server\public" 2>nul
echo // compiled App.js>"%~dp0Server\build\Server\src\App.js"
echo ^<html^>index^</html^>>"%~dp0Server\public\index.html"
echo {"version":"test"}>"%~dp0Server\public\version.json"
exit /b 0
'@
Set-Content -LiteralPath (Join-Path $webAppPath 'Start.bat') -Encoding ASCII -Value $fakeBuild

try {
    & $scriptPath -ProjectPath $projectPath -WebAppPath $webAppPath -BuildTimeoutSeconds 10

    $restoredSource = Get-Content -Raw (Join-Path $webAppPath 'Server\src\App.ts')
    if ($restoredSource -notmatch 'restored App.ts') {
        throw 'App.ts was not restored before the build.'
    }

    $reviewPad = Get-Content -Raw (Join-Path $webAppPath 'Server\public\vpsync_review_pad.html')
    if ($reviewPad -notmatch 'review pad') {
        throw 'ReviewPad HTML was not copied after public was generated.'
    }

    foreach ($relativePath in @(
        'Server\build\Server\src\App.js',
        'Server\public\index.html',
        'Server\public\version.json'
    )) {
        if (-not (Test-Path -LiteralPath (Join-Path $webAppPath $relativePath))) {
            throw "Required build output is missing: $relativePath"
        }
    }

    Write-Output 'PASS: missing build/public folders were generated and ReviewPad was restored.'
}
finally {
    if (Test-Path -LiteralPath $fixtureRoot) {
        Remove-Item -LiteralPath $fixtureRoot -Recurse -Force
    }
}
