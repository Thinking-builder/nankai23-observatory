<?php
/** Initialize a fresh observatory or validate an existing database before adoption. */
class m261128_000001_observatory extends yii\db\Migration
{
    public function up()
    {
        $sql = file_get_contents(dirname(__DIR__, 2) . '/data/install.sql');
        preg_match_all('/CREATE TABLE (obs_[a-z_]+)/', $sql, $matches);
        $existing = array_intersect($matches[1], $this->db->schema->getTableNames());
        if (!$existing) {
            // The exported SQL owns its BEGIN/COMMIT transaction.
            $this->db->createCommand($sql)->execute();
        } else {
            if (count($existing) !== count($matches[1])) throw new RuntimeException('Incomplete existing schema. Restore a full backup before migrating.');
            $reference = new \yii\db\Connection(['dsn' => 'sqlite::memory:']);
            $reference->open();
            $reference->pdo->setAttribute(\PDO::ATTR_STRINGIFY_FETCHES, false);
            $reference->createCommand($sql)->execute();
            foreach ($matches[1] as $table) {
                $actual = $this->db->createCommand('PRAGMA table_info(' . $table . ')')->queryAll();
                $expected = $reference->createCommand('PRAGMA table_info(' . $table . ')')->queryAll();
                if ($actual !== $expected) throw new RuntimeException('Schema mismatch in ' . $table);
            }
            $reference->close();
            if ($this->db->createCommand('PRAGMA foreign_key_check')->queryAll()) throw new RuntimeException('Foreign key check failed.');
        }
    }
    public function down()
    {
        echo "This migration preserves coursework data. Restore the pre-migration backup to roll back.\n";
        return false;
    }
}
