param([int]$Port = 8080)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
$php = Get-Command php -ErrorAction SilentlyContinue
if ($php) { $php = $php.Source }
elseif (Test-Path runtime/php/php.exe) { $php = (Resolve-Path runtime/php/php.exe).Path }
else {
    New-Item -ItemType Directory -Force runtime/php | Out-Null
    $base = 'https://windows.php.net/downloads/releases/'
    $page = Invoke-WebRequest -Uri $base -UseBasicParsing
    $name = [regex]::Matches($page.Content,'php-8\.4\.\d+(?:-\d+)?-nts-Win32-vs17-x64\.zip') | ForEach-Object Value | Sort-Object -Unique | Sort-Object { [int]($_.Split('.')[2].Split('-')[0]) } -Descending | Select-Object -First 1
    if (-not $name) { throw 'No current PHP 8.4 x64 release was found.' }
    Invoke-WebRequest -Uri "$base$name" -OutFile runtime/php.zip -UseBasicParsing
    Expand-Archive -LiteralPath runtime/php.zip -DestinationPath runtime/php -Force
    $php = (Resolve-Path runtime/php/php.exe).Path
}
$ext = Join-Path (Split-Path -Parent $php) 'ext'
$options = if (Test-Path (Join-Path $ext 'php_pdo_sqlite.dll')) { @('-d', "extension_dir=$ext", '-d', 'extension=pdo_sqlite', '-d', 'extension=mbstring') } else { @() }
if (-not (Test-Path vendor/autoload.php)) {
    if (-not (Test-Path runtime/composer.phar)) {
        Invoke-WebRequest -Uri 'https://getcomposer.org/download/latest-stable/composer.phar' -OutFile runtime/composer.phar -UseBasicParsing
    }
    & $php @options runtime/composer.phar install --prefer-dist --no-interaction
    if ($LASTEXITCODE -ne 0) { throw 'Composer installation failed.' }
}
& $php @options init --env=Development
if ($LASTEXITCODE -ne 0) { throw 'Yii initialization failed.' }
& $php @options yii migrate --interactive=0
if ($LASTEXITCODE -ne 0) { throw 'Yii migration failed.' }
$user = Read-Host 'Administrator username'
$secret = Read-Host 'Administrator password (12 or more characters)' -AsSecureString
$env:OBS_ADMIN_PASSWORD = [System.Net.NetworkCredential]::new('', $secret).Password
try {
    & $php @options scripts/admin.php $user
    if ($LASTEXITCODE -ne 0) { throw 'Administrator setup failed.' }
} finally {
    Remove-Item Env:/OBS_ADMIN_PASSWORD -ErrorAction SilentlyContinue
}
& "$PSScriptRoot/serve.ps1" -Port $Port -Php $php
