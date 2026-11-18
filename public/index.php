<?php
/** Front controller mapping HTTP routes to MVC controllers. */
declare(strict_types=1);

require dirname(__DIR__) . '/app/helpers.php';
require dirname(__DIR__) . '/app/Database.php';
require dirname(__DIR__) . '/app/models/Portal.php';
require dirname(__DIR__) . '/app/models/Admin.php';
require dirname(__DIR__) . '/app/controllers/PortalController.php';
require dirname(__DIR__) . '/app/controllers/AdminController.php';

header('X-Content-Type-Options: nosniff');
header('Referrer-Policy: same-origin');
session_set_cookie_params(['httponly' => true, 'secure' => !empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off', 'samesite' => 'Lax']);
session_start();
$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
$method = $_SERVER['REQUEST_METHOD'];

try {
    $db = Database::open();
    $portal = new PortalController(new Portal($db));
    $admin = new AdminController(new Admin($db));
    if ($path === '/admin') {
        $admin->handle($method);
    } elseif ($path === '/api/atlas' && $method === 'GET') {
        $portal->atlas();
    } elseif ($path === '/lab/api' && in_array($method, ['GET', 'POST'], true)) {
        $portal->labApi($method);
    } elseif ($path === '/lab' && $method === 'GET') {
        $portal->lab();
    } elseif ($path === '/downloads' && $method === 'GET') {
        $portal->downloads();
    } elseif ($path === '/download' && $method === 'GET') {
        $portal->download();
    } elseif ($path === '/message' && $method === 'POST') {
        $portal->message();
    } elseif (preg_match('~^/notes/([1-9][0-9]*)$~D', $path, $match) && $method === 'GET') {
        $portal->note((int)$match[1]);
    } elseif ($path === '/' && $method === 'GET') {
        $portal->home();
    } else {
        http_response_code(404);
        view('portal/status', ['title' => '页面未找到', 'detail' => '请返回首页继续浏览。']);
    }
} catch (Throwable $error) {
    error_log((string)$error);
    http_response_code(500);
    echo '服务暂时不可用，请检查 PHP 日志。';
}
