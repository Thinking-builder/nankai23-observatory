<?php
/** Common web security, session and user identity settings. */
return [
    'bootstrap' => ['log'],
    'components' => [
        'request' => [
            'cookieValidationKey' => require __DIR__ . '/cookie-key.php',
            'parsers' => ['application/json' => yii\web\JsonParser::class],
        ],
        'user' => ['identityClass' => common\models\User::class, 'enableAutoLogin' => false, 'loginUrl' => ['/admin/index']],
        'session' => ['name' => 'observatory-session', 'cookieParams' => ['httpOnly' => true, 'sameSite' => 'Lax']],
        'errorHandler' => ['errorAction' => 'site/error'],
    ],
];
