<?php
/** Public pages, interactive atlas, front-end lab and assignment downloads. */
declare(strict_types=1);

final class PortalController
{
    public function __construct(private Portal $portal) {}

    public function home(): void
    {
        $flash = $_SESSION['message_feedback'] ?? '';
        unset($_SESSION['message_feedback']);
        view('portal/home', [
            'profile' => $this->portal->profile(), 'members' => $this->portal->members(),
            'posts' => $this->portal->posts(), 'messages' => $this->portal->messages(),
            'atlas' => $this->portal->atlas(), 'categories' => $this->portal->categories(), 'flash' => $flash,
        ]);
    }

    public function atlas(): never
    {
        $category = filter_input(INPUT_GET, 'category', FILTER_VALIDATE_INT, ['options'=>['min_range'=>1]]);
        if ($category === false) {
            jsonResponse(['error'=>'分类参数无效。'], 400);
        }
        jsonResponse($this->portal->atlas($category));
    }

    public function note(int $id): void
    {
        $post = $this->portal->posts($id)[0] ?? null;
        if (!$post) {
            http_response_code(404);
            view('portal/status', ['title'=>'笔记未找到','detail'=>'返回首页查看已发布笔记。']);
            return;
        }
        view('portal/note', ['post'=>$post,'title'=>$post['title']]);
    }

    public function message(): never
    {
        verifyCsrf();
        try {
            if (time() < ($_SESSION['next_message'] ?? 0)) {
                throw new InvalidArgumentException('请稍候再提交。');
            }
            $this->portal->submitMessage(input('name', 40), input('body', 600));
            $_SESSION['next_message'] = time() + 8;
            $_SESSION['message_feedback'] = '留言已提交，审核通过后会公开显示。';
        } catch (InvalidArgumentException $error) {
            $_SESSION['message_feedback'] = $error->getMessage();
        }
        redirect('/#contact');
    }

    public function lab(): void
    {
        $readingQueue = ($_GET['variant'] ?? '') === 'queue';
        view('portal/lab', ['title'=>'Web 前端实验', 'readingQueue'=>$readingQueue]);
    }

    public function labApi(string $method): never
    {
        if ($method === 'GET') {
            $category = filter_input(INPUT_GET, 'category', FILTER_VALIDATE_INT) ?: null;
            jsonResponse(['method'=>'GET','targets'=>$this->portal->atlas($category)['targets']]);
        }
        try {
            $value = json_decode(file_get_contents('php://input'), true, 8, JSON_THROW_ON_ERROR);
            if (!is_string($value['target'] ?? null) || !preg_match('/^M[0-9]{1,3}$/D', $value['target'])) {
                throw new InvalidArgumentException();
            }
        } catch (JsonException | InvalidArgumentException) {
            jsonResponse(['error'=>'请提交包含有效 target 编号的 JSON。'], 400);
        }
        jsonResponse(['method'=>'POST','preview'=>['target'=>$value['target'],'mode'=>'observation-preview']]);
    }

    private function files(): array
    {
        $file = dirname(__DIR__, 2) . '/data/downloads.json';
        return is_file($file) ? json_decode(file_get_contents($file), true, 32, JSON_THROW_ON_ERROR) : [];
    }

    public function downloads(): void
    {
        view('portal/downloads', ['files'=>$this->files(),'title'=>'作业下载']);
    }

    public function download(): never
    {
        $id = $_GET['id'] ?? '';
        $item = is_string($id) ? ($this->files()[$id] ?? []) : [];
        $name = $item['file'] ?? '';
        $group = $item['group'] ?? '';
        if (!in_array($group, ['team','personal'], true) || !is_string($name) || $name === '' || str_contains($name, '/') || str_contains($name, '\\')) {
            http_response_code(404);
            exit('文件不存在。');
        }
        $path = dirname(__DIR__, 2) . "/data/$group/$name";
        if (!is_file($path)) {
            http_response_code(404);
            exit('文件不存在。');
        }
        header('Content-Type: application/octet-stream');
        header("Content-Disposition: attachment; filename*=UTF-8''" . rawurlencode($name));
        header('Content-Length: ' . filesize($path));
        readfile($path);
        exit;
    }
}
