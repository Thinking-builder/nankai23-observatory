<?php
/** Yii2 frontend web entry point. */
$environmentFile = dirname(__DIR__, 2) . '/local/environment.php';
defined('YII_ENV') or define('YII_ENV', getenv('YII_ENV') ?: (is_file($environmentFile) ? require $environmentFile : 'dev'));
defined('YII_DEBUG') or define('YII_DEBUG', YII_ENV !== 'prod');
require dirname(__DIR__, 2) . '/vendor/autoload.php';
require dirname(__DIR__, 2) . '/vendor/yiisoft/yii2/Yii.php';
require dirname(__DIR__, 2) . '/common/config/bootstrap.php';
$config = yii\helpers\ArrayHelper::merge(
    require dirname(__DIR__, 2) . '/common/config/main.php',
    require dirname(__DIR__, 2) . '/common/config/main-local.php',
    require dirname(__DIR__, 2) . '/common/config/web.php',
    require dirname(__DIR__) . '/config/main.php'
);
if (YII_ENV_DEV) {
    if (getenv('OBS_DEBUG_TOOLBAR') === '1') $config['bootstrap'][] = 'debug';
    $config['modules']['debug'] = ['class' => yii\debug\Module::class, 'allowedIPs' => ['127.0.0.1', '::1']];
    $config['modules']['gii'] = ['class' => yii\gii\Module::class, 'allowedIPs' => ['127.0.0.1', '::1']];
}
(new yii\web\Application($config))->run();
