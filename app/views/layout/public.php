<?php /** Front-office shell and responsive navigation. */ ?>
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#101510">
<title><?= e($title ?? $profile['title'] ?? '天文观测档案') ?></title>
<link rel="stylesheet" href="/assets/css/site.css">
</head>
<body id="top">
<header class="site-header">
    <div class="wrap nav-row">
        <a class="brand" href="/"><span class="brand-mark" aria-hidden="true">⊹</span><span>天文观测档案<small>DEEP FIELD ARCHIVE</small></span></a>
        <nav aria-label="主导航"><a href="/#atlas">观测数据</a><a href="/#team">成员</a><a href="/#notes">笔记</a><a href="/#contact">留言</a></nav>
        <a class="nav-action" href="/downloads">作业下载 <span aria-hidden="true">↗</span></a>
    </div>
</header>
<main><?= $content ?></main>
<footer class="site-footer"><div class="wrap footer-row"><a class="brand" href="/"><span class="brand-mark" aria-hidden="true">⊹</span>天文观测档案</a><a href="/lab">前端实验</a><a href="/admin">管理入口 ↗</a></div></footer>
</body></html>
