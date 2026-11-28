<?php
/** Display a Yii HTTP error within the management layout. */
$this->params['title'] = $name;
?>
<section class="console-main"><h1><?= e($name) ?></h1><p><?= e($message) ?></p><a href="/admin">返回管理入口</a></section>
