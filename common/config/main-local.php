<?php
/** Local database configuration corresponding to the lecture's Advanced template. */
return [
    'components' => [
        'db' => [
            'dsn' => 'sqlite:' . (getenv('OBS_DATABASE') ?: dirname(__DIR__, 2) . '/local/observatory.sqlite'),
        ],
    ],
];
