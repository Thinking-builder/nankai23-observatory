<?php /** Recent audit trail. */  $this->params['title'] = $title ?? '天文观测档案'; ?>
<table><thead><tr><th>时间（UTC）</th><th>账号</th><th>操作</th></tr></thead><tbody><?php foreach ($audit as $entry): ?><tr><td><?= e($entry['created_at']) ?></td><td><?= e($entry['username']) ?></td><td><?= e($entry['action']) ?></td></tr><?php endforeach ?></tbody></table><?php if (!$audit): ?><p>暂无操作记录。</p><?php endif ?>
