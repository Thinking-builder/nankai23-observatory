<?php
/** Local CLI command for creating or rotating an administrator credential. */
declare(strict_types=1);
if (PHP_SAPI !== 'cli') {
    http_response_code(404);
    exit;
}
require dirname(__DIR__) . '/app/Database.php';
$username = $argv[1] ?? '';
$password = getenv('OBS_ADMIN_PASSWORD');
if (!preg_match('/^[A-Za-z0-9_.-]{3,40}$/D', $username) || !is_string($password) || strlen($password) < 12 || strlen($password) > 72) {
    fwrite(STDERR, "Pass a 3–40 character username and set OBS_ADMIN_PASSWORD to a 12–72 byte password.\n");
    exit(1);
}
$db = Database::open();
$db->prepare('INSERT INTO obs_admin_users(username,password_hash) VALUES(?,?) ON CONFLICT(username) DO UPDATE SET password_hash=excluded.password_hash')->execute([$username,password_hash($password,PASSWORD_DEFAULT)]);
echo "Administrator ready: $username\n";
