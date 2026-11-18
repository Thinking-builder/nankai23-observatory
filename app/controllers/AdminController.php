<?php
/** Administrator session and validated form submissions. */
declare(strict_types=1);

final class AdminController
{
    public function __construct(private Admin $admin) {}

    public function handle(string $method): void
    {
        $id = (int)($_SESSION['admin_id'] ?? 0);
        if ($method === 'POST') {
            verifyCsrf();
            $this->submit($id);
        }
        if ($method !== 'GET') {
            http_response_code(405);
            return;
        }

        $flash = $_SESSION['admin_feedback'] ?? '';
        unset($_SESSION['admin_feedback']);
        if (!$id) {
            view('admin/login', ['flash'=>$flash,'title'=>'管理登录'], 'admin');
            return;
        }
        $tab = is_string($_GET['tab'] ?? null) ? $_GET['tab'] : 'profile';
        if (!in_array($tab, ['profile','member','post','message','observation','audit'], true)) {
            $tab = 'profile';
        }
        view('admin/dashboard', $this->admin->dashboard() + ['tab'=>$tab,'flash'=>$flash,'title'=>'观测站后台'], 'admin');
    }

    private function submit(int $adminId): never
    {
        $action = is_string($_POST['action'] ?? null) ? $_POST['action'] : '';
        $target = '/admin';
        try {
            if (!$adminId) {
                if ($action !== 'login' || time() < ($_SESSION['login_after'] ?? 0)) {
                    throw new InvalidArgumentException('请稍候再尝试登录。');
                }
                $id = $this->admin->authenticate(input('username', 80), input('password', 256));
                if (!$id) {
                    $_SESSION['login_after'] = time() + 2;
                    throw new InvalidArgumentException('用户名或密码有误。');
                }
                session_regenerate_id(true);
                unset($_SESSION['csrf'], $_SESSION['login_after']);
                $_SESSION['admin_id'] = $id;
                redirect($target);
            }
            if ($action === 'logout') {
                unset($_SESSION['admin_id'], $_SESSION['csrf']);
                session_regenerate_id(true);
                redirect($target);
            }
            $id = filter_input(INPUT_POST, 'id', FILTER_VALIDATE_INT, ['options'=>['min_range'=>1]]) ?: 0;
            $fields = match ($action) {
                'profile' => [input('title',40),input('tagline',100),input('intro',500)],
                'member' => [input('name',40),input('initials',8),$this->integer('role_id',10000),input('bio',600),$this->choice('status',['active','hidden'])],
                'post' => [input('title',80),input('summary',180),input('body',6000),$this->integer('author_id',PHP_INT_MAX),$this->choice('status',['draft','published'])],
                'message' => [$this->choice('status',['pending','approved','hidden'])],
                'observation' => [$this->integer('target_id',PHP_INT_MAX),$this->integer('member_id',PHP_INT_MAX),$this->date(),$this->integer('duration_min',1440),input('notes',1000)],
                default => throw new InvalidArgumentException('未识别的操作。'),
            };
            $target .= '?tab=' . $action;
            $this->admin->save($adminId, $action, $id, $fields);
            $_SESSION['admin_feedback'] = '已保存。';
        } catch (InvalidArgumentException $error) {
            $_SESSION['admin_feedback'] = $error->getMessage();
        } catch (PDOException $error) {
            error_log((string)$error);
            $_SESSION['admin_feedback'] = '无法保存，请检查关联记录后重试。';
        }
        redirect($target);
    }

    private function choice(string $name, array $allowed): string
    {
        $value = input($name, 24);
        if (!in_array($value, $allowed, true)) {
            throw new InvalidArgumentException('状态无效。');
        }
        return $value;
    }

    private function integer(string $name, int $max): int
    {
        $value = filter_input(INPUT_POST, $name, FILTER_VALIDATE_INT, ['options'=>['min_range'=>1,'max_range'=>$max]]);
        if (!$value) {
            throw new InvalidArgumentException('关联项或数值无效。');
        }
        return $value;
    }

    private function date(): string
    {
        $value = input('observed_on',10);
        $date = DateTimeImmutable::createFromFormat('!Y-m-d', $value);
        if (!$date || $date->format('Y-m-d') !== $value) {
            throw new InvalidArgumentException('观测日期无效。');
        }
        return $value;
    }
}
