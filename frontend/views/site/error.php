<?php
/** Display a Yii HTTP error within the public observatory layout. */
$this->params['title'] = $name;
?>
<section class="section compact wrap"><h1><?= e($name) ?></h1><p><?= e($message) ?></p><a href="/">返回首页</a></section>
