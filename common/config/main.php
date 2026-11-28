<?php
/** Database, logging and shared aliases used by web and console applications. */
return [
    'vendorPath' => dirname(__DIR__, 2) . '/vendor',
    'aliases' => ['@bower' => '@vendor/bower-asset', '@npm' => '@vendor/npm-asset'],
    'timeZone' => 'UTC',
    'language' => 'zh-CN',
    'components' => [
        'db' => [
            'class' => yii\db\Connection::class,
            'dsn' => 'sqlite:' . (getenv('OBS_DATABASE') ?: dirname(__DIR__, 2) . '/local/observatory.sqlite'),
            'charset' => 'utf8',
                        'on afterOpen' => static function ($event) {
                $event->sender->pdo->setAttribute(PDO::ATTR_STRINGIFY_FETCHES, false);
                $event->sender->createCommand('PRAGMA foreign_keys = ON')->execute();
                $event->sender->createCommand('PRAGMA busy_timeout = 5000')->execute();
            },
        ],
        'log' => ['targets' => [['class' => yii\log\FileTarget::class, 'levels' => ['error', 'warning', 'info']]]],
    ],
];
