<?php
/** Shared view, form, session and HTTP helpers. */
declare(strict_types=1);

function e(mixed $value): string
{
    return htmlspecialchars((string)$value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function view(string $template, array $data = [], string $layout = 'public'): void
{
    extract($data, EXTR_SKIP);
    ob_start();
    require __DIR__ . '/views/' . $template . '.php';
    $content = ob_get_clean();
    require __DIR__ . '/views/layout/' . $layout . '.php';
}

function redirect(string $target): never
{
    header('Location: ' . $target, true, 303);
    exit;
}

function csrf(): string
{
    return $_SESSION['csrf'] ??= bin2hex(random_bytes(24));
}

function csrfField(): string
{
    return '<input type="hidden" name="csrf" value="' . csrf() . '">';
}

function verifyCsrf(): void
{
    $submitted = $_POST['csrf'] ?? null;
    if (!is_string($submitted) || !hash_equals(csrf(), $submitted)) {
        http_response_code(403);
        exit('表单已过期，请刷新页面后重试。');
    }
}

function input(string $key, int $limit, bool $required = true): string
{
    $value = is_string($_POST[$key] ?? null) ? trim($_POST[$key]) : '';
    if (($required && $value === '') || !preg_match('//u', $value) || mb_strlen($value) > $limit) {
        throw new InvalidArgumentException('请检查必填字段及输入长度。');
    }
    return $value;
}

function jsonResponse(array $data, int $status = 200): never
{
    http_response_code($status);
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE);
    exit;
}
