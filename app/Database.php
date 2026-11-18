<?php
/** SQLite connection and first-run schema initialization. */
declare(strict_types=1);

final class Database
{
    public static function open(): PDO
    {
        $directory = dirname(__DIR__) . '/local';
        if (!is_dir($directory) && !mkdir($directory, 0770, true) && !is_dir($directory)) {
            throw new RuntimeException('Could not create the application data directory.');
        }
        $db = new PDO('sqlite:' . $directory . '/observatory.sqlite');
        $db->setAttribute(PDO::ATTR_DEFAULT_FETCH_MODE, PDO::FETCH_ASSOC);
        $db->exec('PRAGMA foreign_keys = ON');
        $db->exec('PRAGMA busy_timeout = 5000');

        $lock = fopen($directory . '/install.lock', 'c');
        if ($lock === false || !flock($lock, LOCK_EX)) {
            throw new RuntimeException('Could not lock the installation.');
        }
        try {
            if (!$db->query("SELECT name FROM sqlite_master WHERE name = 'obs_team_profile'")->fetchColumn()) {
                $db->exec(file_get_contents(dirname(__DIR__) . '/data/install.sql'));
            }
        } finally {
            fclose($lock);
        }
        return $db;
    }
}
