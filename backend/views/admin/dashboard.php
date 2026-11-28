<?php /** Dashboard navigation and administrative form dispatch. */
$tabs = ['profile'=>'团队资料','member'=>'个人介绍','post'=>'信息发布','message'=>'留言审核','observation'=>'观测记录','audit'=>'操作日志'];
$pending = count(array_filter($messages, static fn(array $m): bool => $m['status'] === 'pending'));
 $this->params['title'] = $title ?? '天文观测档案'; ?>
<div class="console"><aside><nav aria-label="后台导航"><?php foreach ($tabs as $key=>$label): ?><a href="/admin?tab=<?= e($key) ?>" <?= $key === $tab ? 'aria-current="page"' : '' ?>><?= e($label) ?><?php if ($key === 'message' && $pending): ?> <small><?= $pending ?></small><?php endif ?></a><?php endforeach ?></nav>
<form method="post" action="/admin"><?= csrfField() ?><input type="hidden" name="action" value="logout"><button>退出登录</button></form></aside>
<div class="console-main"><span class="eyebrow">OBSERVATORY / OPERATIONS</span><h1><?= e($tabs[$tab]) ?></h1>
<?php if ($flash): ?><p class="feedback" role="status"><?= e($flash) ?></p><?php endif ?>
<?php require __DIR__ . '/' . $tab . '.php'; ?>
</div></div>
