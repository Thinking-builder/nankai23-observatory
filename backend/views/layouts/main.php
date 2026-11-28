<?php /** Back-office shell for the operations dashboard. */ ?>
<?php \backend\assets\AppAsset::register($this); $this->beginPage(); ?>
<!doctype html>
<html lang="zh-CN">
<head><meta charset="utf-8"><?= \yii\helpers\Html::csrfMetaTags() ?><meta name="viewport" content="width=device-width, initial-scale=1"><title><?= e($this->params['title'] ?? '观测站后台') ?></title>
<?php $this->head(); ?></head>
<body><?php $this->beginBody(); ?><header class="console-header"><a href="/admin" class="console-brand"><span aria-hidden="true">⊹</span> 观测站后台</a><a href="<?= e(getenv('OBS_FRONTEND_URL') ?: 'http://127.0.0.1:8080/') ?>">查看公开站点 ↗</a></header>
<main><?= $content ?></main><?php $this->endBody(); ?></body></html><?php $this->endPage(); ?>
