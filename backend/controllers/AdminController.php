<?php
/** Administrator session and validated form submissions. */
declare(strict_types=1);
namespace backend\controllers;
use common\models\Admin;
use common\models\User;
use Yii;
use InvalidArgumentException;
use DateTimeImmutable;


final class AdminController extends \yii\web\Controller
{
    public function actions()
    {
        return ['error' => ['class' => \yii\web\ErrorAction::class]];
    }

    public function behaviors()
    {
        return [
            'verbs' => ['class' => \yii\filters\VerbFilter::class, 'actions' => ['index' => ['GET', 'POST']]],
            'access' => ['class' => \yii\filters\AccessControl::class, 'rules' => [
                ['allow' => true, 'actions' => ['error']],
                ['allow' => true, 'actions' => ['index'], 'roles' => ['@']],
                ['allow' => true, 'actions' => ['index'], 'roles' => ['?'],
                 'matchCallback' => static function () {
                     return Yii::$app->request->isGet || Yii::$app->request->post('action') === 'login';
                 }],
            ]],
        ];
    }

    public function actionIndex()
    {
        $method = Yii::$app->request->method;
        $id = (int) Yii::$app->user->id;
        if ($method === 'POST') {
            return $this->submit($id);
        }
        if ($method !== 'GET') {
            http_response_code(405);
            return;
        }

        $flash = Yii::$app->session->getFlash('admin_feedback', '');
        if (!$id) {
            return $this->render('login', ['flash'=>$flash,'title'=>'管理登录']);
        }
        $tab = is_string($_GET['tab'] ?? null) ? $_GET['tab'] : 'profile';
        if (!in_array($tab, ['profile','member','post','message','observation','audit'], true)) {
            $tab = 'profile';
        }
        return $this->render('dashboard', (new Admin())->dashboard() + ['tab'=>$tab,'flash'=>$flash,'title'=>'观测站后台']);
    }

    private function submit(int $adminId)
    {
        $action = is_string($_POST['action'] ?? null) ? $_POST['action'] : '';
        $target = '/admin';
        try {
            if (!$adminId) {
                if ($action !== 'login' || time() < Yii::$app->session->get('login_after', 0)) {
                    throw new InvalidArgumentException('请稍候再尝试登录。');
                }
                $form = new \backend\models\LoginForm(['username' => input('username', 80), 'password' => input('password', 256)]);
                $user = $form->authenticate();
                if (!$user) {
                    Yii::$app->session->set('login_after', time() + 2);
                    throw new InvalidArgumentException('用户名或密码有误。');
                }
                Yii::$app->user->login($user);
                Yii::$app->session->remove('login_after');
                return $this->redirect($target, 303);
            }
            if ($action === 'logout') {
                Yii::$app->user->logout();
                return $this->redirect($target, 303);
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
            (new Admin())->save($adminId, $action, $id, $fields);
            Yii::$app->session->setFlash('admin_feedback', '已保存。');
        } catch (InvalidArgumentException $error) {
            Yii::$app->session->setFlash('admin_feedback', $error->getMessage());
        } catch (\yii\db\Exception $error) {
            Yii::error((string)$error, __METHOD__);
            Yii::$app->session->setFlash('admin_feedback', '无法保存，请检查关联记录后重试。');
        }
        return $this->redirect($target, 303);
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
