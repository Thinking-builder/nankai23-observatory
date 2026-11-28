<?php
/** Existing administrator accounts exposed through Yii identity authentication. */
namespace common\models;

class User extends \yii\db\ActiveRecord implements \yii\web\IdentityInterface
{
    public static function tableName() { return 'obs_admin_users'; }
    public static function findIdentity($id) { return static::findOne($id); }
    public static function findIdentityByAccessToken($token, $type = null) { return null; }
    public function getId() { return $this->id; }
    public function getAuthKey() { return hash('sha256', $this->password_hash); }
    public function validateAuthKey($authKey) { return hash_equals($this->getAuthKey(), (string) $authKey); }
    public function validatePassword(string $password): bool
    {
        return \Yii::$app->security->validatePassword($password, $this->password_hash);
    }
}
