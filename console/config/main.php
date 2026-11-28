<?php
/** Console namespace and migration command configuration. */
return [
    'id' => 'observatory-console',
    'basePath' => dirname(__DIR__),
    'controllerNamespace' => 'console\\controllers',
    'bootstrap' => ['log'],
    'controllerMap' => ['migrate' => ['class' => yii\console\controllers\MigrateController::class, 'migrationPath' => '@console/migrations']],
];
