<?php
/** Yii web application routes and application-specific paths. */
return [
    'id' => 'observatory-backend',
    'basePath' => dirname(__DIR__),
    'controllerNamespace' => 'backend\\controllers',
    'components' => [
        'urlManager' => [
            'enablePrettyUrl' => true, 'showScriptName' => false,
            'enableStrictParsing' => false,
            'rules' => ['' => 'admin/index', 'admin' => 'admin/index'],
        ],
    ],
];
