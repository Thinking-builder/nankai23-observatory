<?php
/** Public Yii actions preserving the observatory pages, APIs and assignment downloads. */
namespace frontend\controllers;

use common\models\Portal;
use Yii;
use yii\web\Response;

class SiteController extends \yii\web\Controller
{
    public function actions()
    {
        return ['error' => ['class' => \yii\web\ErrorAction::class]];
    }

    public function behaviors()
    {
        return ['verbs' => ['class' => \yii\filters\VerbFilter::class, 'actions' => [
            'index' => ['GET'], 'atlas' => ['GET'], 'note' => ['GET'],
            'message' => ['POST'], 'lab' => ['GET'], 'lab-api' => ['GET', 'POST'],
            'downloads' => ['GET'], 'download' => ['GET'], 'admin' => ['GET'],
        ]]];
    }

    public function actionIndex()
    {
        $portal = new Portal();
        return $this->render('home', [
            'teamIdentity' => $this->teamIdentity(),
            'profile' => $portal->profile(), 'members' => $portal->members(),
            'posts' => $portal->posts(), 'messages' => $portal->messages(),
            'atlas' => $portal->atlas(), 'categories' => $portal->categories(),
            'flash' => Yii::$app->session->getFlash('message_feedback', ''),
        ]);
    }

    public function actionAtlas()
    {
        $category = Yii::$app->request->get('category');
        if ($category !== null && !filter_var($category, FILTER_VALIDATE_INT, ['options' => ['min_range' => 1]])) {
            Yii::$app->response->statusCode = 400;
            return $this->asJson(['error' => '分类参数无效。']);
        }
        return $this->asJson((new Portal())->atlas($category === null ? null : (int) $category));
    }

    public function actionNote($id)
    {
        $post = (new Portal())->posts((int) $id)[0] ?? null;
        if (!$post) {
            Yii::$app->response->statusCode = 404;
            return $this->render('status', ['title' => '笔记未找到', 'detail' => '返回首页查看已发布笔记。']);
        }
        return $this->render('note', ['post' => $post, 'title' => $post['title']]);
    }

    public function actionMessage()
    {
        try {
            if (time() < Yii::$app->session->get('next_message', 0)) {
                throw new \InvalidArgumentException('请稍候再提交。');
            }
            (new Portal())->submitMessage(input('name', 40), input('body', 600));
            Yii::$app->session->set('next_message', time() + 8);
            $feedback = '留言已提交，审核通过后会公开显示。';
        } catch (\InvalidArgumentException $error) {
            $feedback = $error->getMessage();
        }
        Yii::$app->session->setFlash('message_feedback', $feedback);
        return $this->redirect('/#contact', 303);
    }

    public function actionLab()
    {
        return $this->render('lab', [
            'title' => 'Web 前端实验',
            'readingQueue' => Yii::$app->request->get('variant') === 'queue',
        ]);
    }

    public function actionLabApi()
    {
        if (Yii::$app->request->isGet) {
            $category = filter_var(Yii::$app->request->get('category'), FILTER_VALIDATE_INT) ?: null;
            return $this->asJson(['method' => 'GET', 'targets' => (new Portal())->atlas($category)['targets']]);
        }
        $target = Yii::$app->request->post('target');
        if (!is_string($target) || !preg_match('/^M[0-9]{1,3}$/D', $target)) {
            Yii::$app->response->statusCode = 400;
            return $this->asJson(['error' => '请提交包含有效 target 编号的 JSON。']);
        }
        return $this->asJson(['method' => 'POST', 'preview' => ['target' => $target, 'mode' => 'observation-preview']]);
    }

    private function teamIdentity(): array
    {
        return json_decode(file_get_contents(dirname(__DIR__, 2) . '/data/identity.json'), true, 32, JSON_THROW_ON_ERROR);
    }

    private function files(): array
    {
        return json_decode(file_get_contents(dirname(__DIR__, 2) . '/data/downloads.json'), true, 32, JSON_THROW_ON_ERROR);
    }

    public function actionDownloads()
    {
        return $this->render('downloads', ['files' => $this->files(), 'title' => '作业下载', 'teamIdentity' => $this->teamIdentity()]);
    }

    public function actionDownload()
    {
        $id = Yii::$app->request->get('id', '');
        $item = is_string($id) ? ($this->files()[$id] ?? []) : [];
        $name = $item['file'] ?? '';
        $group = $item['group'] ?? '';
        if (!in_array($group, ['team', 'personal'], true) || !is_string($name) || $name === '' || basename($name) !== $name || str_contains($name, '\\')) {
            throw new \yii\web\NotFoundHttpException('文件不存在。');
        }
        $path = dirname(__DIR__, 2) . "/data/$group/$name";
        if (!is_file($path)) throw new \yii\web\NotFoundHttpException('文件不存在。');
        return Yii::$app->response->sendFile($path, $name, ['mimeType' => 'application/octet-stream']);
    }

    public function actionAdmin()
    {
        return $this->redirect(getenv('OBS_BACKEND_URL') ?: 'http://127.0.0.1:8083/admin');
    }
}
