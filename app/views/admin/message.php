<?php /** Moderation queue and status controls. */
$states = ['pending'=>'待审核','approved'=>'公开','hidden'=>'隐藏'];
?>
<div class="moderation"><?php foreach ($messages as $message): ?><article><div><strong><?= e($message['name']) ?></strong> <time><?= e($message['created_at']) ?> UTC</time><p><?= e($message['body']) ?></p></div><form method="post"><?= csrfField() ?><input type="hidden" name="action" value="message"><input type="hidden" name="id" value="<?= e($message['id']) ?>"><select name="status" aria-label="留言状态"><?php foreach ($states as $state=>$label): ?><option value="<?= e($state) ?>" <?= $message['status']===$state ? 'selected' : '' ?>><?= e($label) ?></option><?php endforeach ?></select><button>更新</button></form></article><?php endforeach ?></div>
