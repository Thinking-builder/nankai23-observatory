param([int]$Port = 8080, [string]$Php = '')
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
if (-not $Php) {
    $Php = if (Test-Path runtime/php/php.exe) { (Resolve-Path runtime/php/php.exe).Path } else { (Get-Command php -ErrorAction Stop).Source }
}
$ext = Join-Path (Split-Path -Parent $Php) 'ext'
$options = if (Test-Path (Join-Path $ext 'php_pdo_sqlite.dll')) { @('-d', "extension_dir=$ext", '-d', 'extension=pdo_sqlite', '-d', 'extension=mbstring') } else { @() }
& $Php @options -S "127.0.0.1:$Port" -t public public/router.php
exit $LASTEXITCODE
