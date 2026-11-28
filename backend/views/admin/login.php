<?php /** Administrator sign-in form. */  $this->params['title'] = $title ?? '天文观测档案'; ?>
<div class="login"><span class="eyebrow">OPERATIONS</span><h1>管理登录</h1>
<?php if ($flash): ?><p class="feedback" role="status"><?= e($flash) ?></p><?php endif ?>
<form method="post"><?= csrfField() ?><input type="hidden" name="action" value="login"><label>用户名<input name="username" autocomplete="username" required></label><label>密码<input type="password" name="password" autocomplete="current-password" required></label><button class="primary">登录</button></form></div>
