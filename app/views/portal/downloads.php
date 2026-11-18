<?php /** Download links for personal and team coursework. */ ?>
<section class="section compact wrap"><span class="eyebrow">COURSEWORK</span><h1>作业下载</h1>
<?php foreach (['personal'=>'个人作业','team'=>'团队作业'] as $group => $heading): ?>
<h2><?= e($heading) ?></h2><div class="notes">
<?php foreach ($files as $id => $file): if ($file['group'] !== $group) continue; ?>
<a class="note-row download-row" href="/download?id=<?= e(rawurlencode($id)) ?>"><div><h3><?= e($file['title']) ?></h3><p><?= e($file['file']) ?></p></div><span>下载 ↓</span></a>
<?php endforeach ?></div><?php endforeach ?></section>
