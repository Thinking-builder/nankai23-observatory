<?php
/** Create or rotate a local administrator through the Yii database component. */
namespace console\controllers;

class AdminController extends \yii\console\Controller
{
    public function actionCreate($username)
    {
        $password = getenv('OBS_ADMIN_PASSWORD');
        if (!preg_match('/^[A-Za-z0-9_.-]{3,40}$/D', $username) || !is_string($password) || strlen($password) < 12 || strlen($password) > 72) {
            $this->stderr("Set OBS_ADMIN_PASSWORD (12–72 bytes) and pass a valid username.\n");
            return 1;
        }
        $user = \common\models\User::findOne(['username' => $username]) ?? new \common\models\User();
        $user->username = $username;
        $user->password_hash = \Yii::$app->security->generatePasswordHash($password);
        $user->save(false);
        $this->stdout("Administrator ready: $username\n");
        return 0;
    }
}
