param([int]$Port = 0, [string]$Source = $PSScriptRoot)
$ErrorActionPreference = 'Stop'
$Source = (Resolve-Path -LiteralPath $Source).Path
$metadata = Join-Path $Source 'site.json'
$site = if (Test-Path -LiteralPath $metadata) { Get-Content -LiteralPath $metadata -Raw -Encoding UTF8 | ConvertFrom-Json } else { $null }
if ($Port -eq 0) { $Port = if ($site) { $site.port } else { 8081 } }
$themeName = if ($site) { $site.theme } else { 'hour-angle' }
$wp = if ($site) { "runtime/wordpress-$themeName" } else { 'runtime/wordpress' }
$root = Join-Path $PSScriptRoot '../../../..'
if (-not (Test-Path (Join-Path $root 'frontend/web/assets/img/deep-field.jpg'))) { $root = $PSScriptRoot }
Set-Location -LiteralPath $root
$php = if (Test-Path runtime/php/php.exe) { (Resolve-Path runtime/php/php.exe).Path } else { (Get-Command php -ErrorAction Stop).Source }
$ext = Join-Path (Split-Path -Parent $php) 'ext'
$options = if (Test-Path (Join-Path $ext 'php_pdo_sqlite.dll')) { @('-d',"extension_dir=$ext",'-d','extension=pdo_sqlite','-d','extension=sqlite3','-d','extension=mbstring','-d','extension=openssl') } else { @() }
New-Item -ItemType Directory -Force runtime | Out-Null
if (-not (Test-Path "$wp/wp-load.php")) {
    if (-not (Test-Path runtime/wp-course.zip)) {
        Invoke-WebRequest -Uri https://downloads.wordpress.org/release/wordpress-6.9.4.zip -OutFile runtime/wp-course.zip -UseBasicParsing
    }
    $staging = Join-Path 'runtime' ([guid]::NewGuid().ToString('N'))
    try {
        Expand-Archive -LiteralPath runtime/wp-course.zip -DestinationPath $staging
        Move-Item -LiteralPath (Join-Path $staging 'wordpress') -Destination $wp
    } finally {
        if (Test-Path -LiteralPath $staging) { Remove-Item -LiteralPath $staging -Recurse -Force }
    }
}
$plugins = "$wp/wp-content/plugins"
if (-not (Test-Path "$plugins/sqlite-database-integration/load.php")) {
    if (-not (Test-Path runtime/sqlite-database-integration/load.php)) {
        Invoke-WebRequest -Uri https://downloads.wordpress.org/plugin/sqlite-database-integration.2.2.19.zip -OutFile runtime/sqlite-wp.zip -UseBasicParsing
        Expand-Archive -LiteralPath runtime/sqlite-wp.zip -DestinationPath runtime -Force
    }
    Copy-Item -LiteralPath runtime/sqlite-database-integration -Destination $plugins -Recurse
}
Copy-Item -LiteralPath "$plugins/sqlite-database-integration/db.copy" -Destination "$wp/wp-content/db.php" -Force
$theme = "$wp/wp-content/themes/$themeName"
New-Item -ItemType Directory -Force $theme | Out-Null
Copy-Item -Path "$Source/theme/*" -Destination $theme -Force
if ($themeName -eq 'hour-angle' -and (Test-Path frontend/web/assets/img/deep-field.jpg)) {
    Copy-Item -LiteralPath frontend/web/assets/img/deep-field.jpg -Destination $theme -Force
}
if (-not (Test-Path "$wp/wp-config.php")) {
    Copy-Item -LiteralPath "$wp/wp-config-sample.php" -Destination "$wp/wp-config.php"
    $config = Get-Content -LiteralPath "$wp/wp-config.php" -Raw
    $config = $config.Replace('put your unique phrase here', [guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N'))
    $config = $config.Replace("define( 'DB_NAME', 'database_name_here' );", "define( 'DB_NAME', 'wordpress' );" + [Environment]::NewLine + "define( 'DISALLOW_FILE_EDIT', true );")
    [IO.File]::WriteAllText((Resolve-Path "$wp/wp-config.php").Path, $config)
}
$prompted = -not $env:WP_DEMO_PASSWORD
if ($prompted) {
    $secret = Read-Host 'WordPress journal administrator password' -AsSecureString
    $env:WP_DEMO_PASSWORD = [System.Net.NetworkCredential]::new('', $secret).Password
}
try {
    & $php @options "$PSScriptRoot/install-content.php" (Resolve-Path $wp).Path $Port $Source
    if ($LASTEXITCODE -ne 0) { throw 'WordPress installation failed.' }
} finally {
    if ($prompted) { Remove-Item Env:/WP_DEMO_PASSWORD -ErrorAction SilentlyContinue }
}
& $php @options -S "127.0.0.1:$Port" -t $wp
