# SPDX-FileCopyrightText: Copyright The zephyr_hc32f4a0 Contributors
# SPDX-License-Identifier: Apache-2.0
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$projectPython = Join-Path $projectRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $projectPython)) {
    throw 'Create the repository .venv using scripts/setup_environment.py first.'
}
$shellEnvironment = & $projectPython (Join-Path $PSScriptRoot 'project_env.py') shell-env
if ($LASTEXITCODE -ne 0) { throw 'Could not resolve the project environment.' }
$values = $shellEnvironment | ConvertFrom-Json
foreach ($entry in $values.PSObject.Properties) {
    [Environment]::SetEnvironmentVariable($entry.Name, $entry.Value, 'Process')
}
foreach ($name in @('EXTRA_ZEPHYR_MODULES', 'ZEPHYR_EXTRA_MODULES', 'PYTHONPATH', 'PYTHONHOME',
                    'WEST_CONFIG_LOCAL', 'WEST_CONFIG_GLOBAL', 'WEST_CONFIG_SYSTEM')) {
    Remove-Item -LiteralPath "Env:$name" -ErrorAction SilentlyContinue
}
Set-Location -LiteralPath $projectRoot
Write-Host "Development repository: $projectRoot"
Write-Host "Zephyr source:          $env:ZEPHYR_BASE"
Write-Host "SDK:                    $env:ZEPHYR_SDK_INSTALL_DIR"
Write-Host 'Commands: python scripts/project.py doctor | check | build | test | debug'
