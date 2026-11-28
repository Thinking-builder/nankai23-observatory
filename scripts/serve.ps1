param([int]$Port = 8080, [int]$BackendPort = 8083, [string]$Php = '')
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
if (-not $Php) {
    $Php = if (Test-Path runtime/php/php.exe) { (Resolve-Path runtime/php/php.exe).Path } else { (Get-Command php -ErrorAction Stop).Source }
}
$ext = Join-Path (Split-Path -Parent $Php) 'ext'
$options = if (Test-Path (Join-Path $ext 'php_pdo_sqlite.dll')) { @('-d', "extension_dir=$ext", '-d', 'extension=pdo_sqlite', '-d', 'extension=mbstring') } else { @() }
$env:OBS_BACKEND_URL = "http://127.0.0.1:$BackendPort/admin"
$env:OBS_FRONTEND_URL = "http://127.0.0.1:$Port/"
$backendArgs = $options + @('-S', "127.0.0.1:$BackendPort", '-t', 'backend/web', 'backend/web/router.php')
# Start-Process joins its argument list, so protect option values containing spaces.
$quoted = $backendArgs | ForEach-Object { '"' + $_.Replace('"', '\"') + '"' }
$backend = Start-Process -FilePath $Php -ArgumentList $quoted -WorkingDirectory (Get-Location).Path -PassThru -NoNewWindow
try {
    & $Php @options -S "127.0.0.1:$Port" -t frontend/web frontend/web/router.php
} finally {
    if (-not $backend.HasExited) { Stop-Process -Id $backend.Id }
}
