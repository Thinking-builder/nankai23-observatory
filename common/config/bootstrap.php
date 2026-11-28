<?php
/** Shared aliases and presentation helpers for the two Yii applications. */
Yii::setAlias('@common', dirname(__DIR__));
Yii::setAlias('@frontend', dirname(__DIR__, 2) . '/frontend');
Yii::setAlias('@backend', dirname(__DIR__, 2) . '/backend');
Yii::setAlias('@console', dirname(__DIR__, 2) . '/console');
require_once dirname(__DIR__) . '/helpers.php';
