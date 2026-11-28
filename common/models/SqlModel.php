<?php
/** Shared Yii database command binding for the preserved catalog queries. */
namespace common\models;

abstract class SqlModel extends \yii\base\Model
{
    protected function command(string $sql, array $values = []): \yii\db\Command
    {
        $command = \Yii::$app->db->createCommand($sql);
        foreach ($values as $index => $value) {
            $command->bindValue($index + 1, $value);
        }
        return $command;
    }
}
