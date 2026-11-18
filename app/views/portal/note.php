<?php /** Published observation note detail. */ ?>
<article class="section compact wrap"><a href="/#notes">← 观测笔记</a><div class="eyebrow"><?= e(substr($post['published_at'],0,10)) ?> · <?= e($post['author']) ?></div><h1><?= e($post['title']) ?></h1><p class="muted"><?= e($post['summary']) ?></p><div class="prose"><?= nl2br(e($post['body'])) ?></div></article>
