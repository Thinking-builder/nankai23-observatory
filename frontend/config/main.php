<?php
/** Yii web application routes and application-specific paths. */
return [
    'id' => 'observatory-frontend',
    'basePath' => dirname(__DIR__),
    'controllerNamespace' => 'frontend\\controllers',
    'components' => [
        'urlManager' => [
            'enablePrettyUrl' => true, 'showScriptName' => false,
            'enableStrictParsing' => false,
            'rules' => ['' => 'site/index', 'notes/<id:\\d+>' => 'site/note', 'message' => 'site/message', 'api/atlas' => 'site/atlas', 'lab' => 'site/lab', 'lab/api' => 'site/lab-api', 'downloads' => 'site/downloads', 'download' => 'site/download', 'admin' => 'site/admin'],
        ],
    ],
];
