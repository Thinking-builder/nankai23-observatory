<?php
/** Coursework downloads with the same team identities used on the public homepage. */
$this->params['title'] = $title;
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
<section class="section compact wrap coursework-page">
    <span class="eyebrow">COURSEWORK</span>
    <h1>作业下载</h1>
    <div class="delivery-team">
        <h2><?= e($teamIdentity['team']) ?></h2>
        <?php foreach ($teamIdentity['members'] as $person): ?>
        <p><strong><?= e($person['role']) ?> <?= e($person['name']) ?></strong><span>学号 <?= e($person['student_id']) ?></span></p>
        <?php endforeach ?>
    </div>
    <nav class="delivery-nav" aria-label="作业分类">
        <?php foreach ($teamIdentity['members'] as $index => $person): ?>
        <a href="#personal-<?= $index ?>"><?= e($person['name']) ?>的个人作业</a>
        <?php endforeach ?>
        <a href="#team-files">团队文档与展示</a>
    </nav>
    <h2>个人作业</h2>
    <?php foreach ($teamIdentity['members'] as $index => $person): ?>
    <section id="personal-<?= $index ?>" class="delivery-section">
        <h3><?= e($person['name']) ?><small><?= e($person['student_id']) ?></small></h3>
        <div class="notes">
        <?php foreach ($personal[$person['name']] ?? [] as $id => $file): ?>
        <a class="note-row download-row" href="/download?id=<?= e(rawurlencode($id)) ?>"><div><h3><?= e($file['title']) ?></h3><p><?= e($file['file']) ?></p></div><span>下载 ↓</span></a>
        <?php endforeach ?>
        </div>
    </section>
    <?php endforeach ?>
    <section id="team-files" class="delivery-section">
        <h2>团队文档与展示</h2>
        <div class="notes">
        <?php foreach ($team as $id => $file): ?>
        <a class="note-row download-row" href="/download?id=<?= e(rawurlencode($id)) ?>"><div><h3><?= e($file['title']) ?></h3><p><?= e($file['file']) ?></p></div><span>下载 ↓</span></a>
        <?php endforeach ?>
        </div>
    </section>
</section>
