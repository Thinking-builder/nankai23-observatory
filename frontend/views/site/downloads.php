<?php /** Download links for personal and team coursework. */  $this->params['title'] = $title ?? '天文观测档案'; ?>
<section class="section compact wrap"><span class="eyebrow">COURSEWORK</span><h1>作业下载</h1>
<?php
$personal = [];
$team = [];
foreach ($files as $id => $file) {
    if ($file['group'] === 'personal') {
        $personal[$file['owner'] ?? ''][$id] = $file;
    } elseif ($file['group'] === 'team') {
        $team[$id] = $file;
    }
}
?>
<h2>个人作业</h2>
<?php foreach ($personal as $owner => $assignments): ?>
<?php if ($owner !== ''): ?><h3><?= e($owner) ?></h3><?php endif ?>
<div class="notes">
<?php foreach ($assignments as $id => $file): ?>
<a class="note-row download-row" href="/download?id=<?= e(rawurlencode($id)) ?>"><div><h3><?= e($file['title']) ?></h3><p><?= e($file['file']) ?></p></div><span>下载 ↓</span></a>
<?php endforeach ?></div><?php endforeach ?>
<h2>团队作业</h2>
<div class="notes">
<?php foreach ($team as $id => $file): ?>
<a class="note-row download-row" href="/download?id=<?= e(rawurlencode($id)) ?>"><div><h3><?= e($file['title']) ?></h3><p><?= e($file['file']) ?></p></div><span>下载 ↓</span></a>
<?php endforeach ?></div></section>
