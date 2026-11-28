<?php /** Front-office shell and responsive navigation. */ ?>
<?php \frontend\assets\AppAsset::register($this); $this->beginPage(); ?>
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"><?= \yii\helpers\Html::csrfMetaTags() ?><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#101510">
<title><?= e($this->params['title'] ?? '天文观测档案') ?></title>

<?php if (Yii::$app->controller->route === 'site/index'): ?>
<link rel="preload" href="/assets/fonts/wenkai/medium-title.woff2" as="font" type="font/woff2" crossorigin>
<?php endif ?>
<?php $this->head(); ?></head>
<body id="top"><?php $this->beginBody(); ?>
<header class="site-header">
    <div class="wrap nav-row">
        <a class="brand" href="/"><span class="brand-mark" aria-hidden="true">⊹</span><span>天文观测档案<small>Deep field archive</small></span></a>
        <nav aria-label="主导航"><a href="/#atlas">观测数据</a><a href="/#team">成员</a><a href="/#notes">笔记</a><a href="/#contact">留言</a></nav>
        <a class="nav-action" href="/downloads">作业下载 </a>
    </div>
</header>
<main><?= $content ?></main>
<footer class="site-footer"><div class="wrap footer-row"><a class="brand" href="/"><span class="brand-mark" aria-hidden="true">⊹</span>天文观测档案</a><a href="/lab">前端实验</a><a href="/admin">管理入口</a></div></footer>
<?php $this->endBody(); ?></body></html><?php $this->endPage(); ?>
