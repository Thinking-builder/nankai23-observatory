<?php
/** Validate administrator credentials using the existing password hash and Yii identity. */
namespace backend\models;

class LoginForm extends \yii\base\Model
{
    public $username;
    public $password;
    public function rules()
    {
        return [
            [['username', 'password'], 'required'],
            ['username', 'string', 'max' => 80],
            ['password', 'string', 'max' => 256],
        ];
    }
    public function authenticate(): ?\common\models\User
    {
        if (!$this->validate()) return null;
        $user = \common\models\User::findOne(['username' => $this->username]);
        return $user && $user->validatePassword($this->password) ? $user : null;
    }
}
