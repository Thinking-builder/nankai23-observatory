<?php /** Team landing page, observation dashboard and visitor wall. */  $this->params['title'] = $profile['title']; ?>
<section class="hero">
    <div class="hero-photo" role="img" aria-label="猎户座大星云影像的黑白展示"></div>
    <div class="wrap hero-inner">
        <div class="hero-copy">

            <div class="team-signature"><?= e($teamIdentity['team']) ?><span>互联网数据库开发课程项目</span></div>
            <h1><?= e($profile['title']) ?></h1>
            <p><?= e($profile['tagline']) ?></p>
            <a class="button primary" href="#atlas">探索观测数据 </a>
        </div>
        <div class="hero-meta"><a href="https://science.nasa.gov/image-detail/orion-nebula-xlarge_web/" title="NASA, ESA, M. Robberto and the Hubble Space Telescope Orion Treasury Project Team">M42 猎户座大星云，NASA / ESA（黑白展示）</a><span>UTC <?= e($atlas['stats']['latest']) ?></span></div>
    </div>
</section>
<section id="team" class="section"><div class="wrap">
    <div class="section-head"><div><h2><?= e($teamIdentity['team']) ?></h2></div><p><?= e($profile['intro']) ?></p></div>
    <div class="members"><?php foreach ($members as $member): ?><article class="member"><div class="initials" aria-hidden="true"><?= e($member['initials']) ?></div><span><?= e($member['role']) ?></span><h3><?= e($member['name']) ?></h3><?php foreach ($teamIdentity['members'] as $person): if ($person['name'] === $member['name']): ?><p class="student-id">学号 <?= e($person['student_id']) ?></p><?php endif; endforeach ?><p><?= e($member['bio']) ?></p><div><?php foreach ($member['links'] as $link): if (!preg_match('~^#[a-z-]+$~D', $link['url'])) continue; ?><a href="<?= e($link['url']) ?>"><?= e($link['label']) ?></a><?php endforeach ?></div></article><?php endforeach ?></div>
</div></section>
<section id="atlas" class="section atlas">
    <div class="wrap">
        <div class="section-head">
            <div><h2>深空观测台</h2></div>
            <div class="segments" aria-label="天体分类"><button type="button" data-category="" aria-pressed="true">全部</button><?php foreach ($categories as $category): ?><button type="button" data-category="<?= e($category['id']) ?>" aria-pressed="false"><?= e($category['name']) ?></button><?php endforeach ?></div>
        </div>
        <p class="data-notice">初始观测日期、场次与时长为课程演示数据，用于展示分类查询和动态图表。</p>
        <div class="metrics" aria-live="polite">
            <div><span>收录天体</span><strong id="count-targets"><?= count($atlas['targets']) ?></strong><small>个</small></div>
            <div><span>观测场次</span><strong id="count-sessions"><?= e($atlas['stats']['sessions']) ?></strong><small>场</small></div>
            <div><span>累计观测</span><strong id="count-minutes"><?= e($atlas['stats']['minutes']) ?></strong><small>分钟</small></div>
        </div>
        <div class="chart-block">
            <div class="chart-head"><h3>每夜观测时长</h3><span><i></i> 分钟</span></div>
            <div class="chart-scroll" tabindex="0" aria-label="横向滚动查看完整观测日期"><div id="chart" class="chart" aria-label="各日期的观测时长" role="group">
            <?php $maximum = max(1, ...array_column($atlas['history'], 'minutes')); ?>
            <?php foreach ($atlas['history'] as $entry): ?>
            <button class="bar" type="button" aria-pressed="false" aria-label="<?= e($entry['date'] . '，' . $entry['minutes'] . ' 分钟 / ' . $entry['sessions'] . ' 场') ?>"><span style="--size: <?= (float) $entry['minutes'] / $maximum * 86 ?>%"></span><small><?= e(substr($entry['date'], 5)) ?></small></button>
            <?php endforeach ?>
            </div></div>
            <p id="chart-status" class="muted" role="status"></p>
        </div>
        <div class="table-wrap"><table><caption>天体目录</caption><thead><tr><th>编号</th><th>名称</th><th>分类</th><th>星座</th><th>距离（光年）</th><th>观测场次</th></tr></thead><tbody id="targets">
        <?php foreach ($atlas['targets'] as $target): ?><tr><?php foreach (['code','name','category','constellation','distance_ly','sessions'] as $key): ?><td><?= e($target[$key]) ?></td><?php endforeach ?></tr><?php endforeach ?>
        </tbody></table></div>
    </div>
</section>
<section id="notes" class="section"><div class="wrap">
    <div class="section-head"><div><h2>观测笔记</h2></div></div>
    <p class="data-notice">初始笔记为示例内容。林以星、顾远、沈望舒是虚构演示作者，与上方课程团队成员分别标识。</p>
    <div class="notes"><?php foreach ($posts as $post): ?><a class="note-row" href="/notes/<?= e($post['id']) ?>"><time><?= e(substr($post['published_at'],0,10)) ?></time><div><h3><?= e($post['title']) ?></h3><p><?= e($post['summary']) ?></p><small class="note-author"><?= $post['demo_author'] ? '演示作者' : '作者' ?>，<?= e($post['author']) ?></small></div><span><?= e($post['tags'] ?? '观测笔记') ?></span></a><?php endforeach ?></div>
</div></section>
<section id="contact" class="section"><div class="wrap">
    <div class="section-head"><div><h2>访客留言</h2></div></div>
    <div class="contact-grid">
        <div class="message-list"><?php foreach ($messages as $message): ?><article><strong><?= e($message['name']) ?></strong> <time><?= e(substr($message['created_at'],0,10)) ?></time><p><?= nl2br(e($message['body'])) ?></p></article><?php endforeach ?></div>
        <form action="/message" method="post"><?= csrfField() ?><label>昵称<input name="name" maxlength="40" required></label><label>留言<textarea name="body" maxlength="600" rows="4" required></textarea></label><button class="button primary">提交留言 </button><?php if ($flash): ?><p role="status"><?= e($flash) ?></p><?php endif ?></form>
    </div>
</div></section>
<script type="application/json" id="atlas-data"><?= json_encode($atlas, JSON_UNESCAPED_UNICODE | JSON_HEX_TAG | JSON_THROW_ON_ERROR) ?></script>
<script defer src="/assets/js/atlas.js"></script>
