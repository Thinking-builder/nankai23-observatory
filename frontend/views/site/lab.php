<?php /** Repeatable jQuery event and HTTP request exercises. */  $this->params['title'] = $title ?? '天文观测档案'; ?>
<section class="section compact wrap"><span class="eyebrow">WEB LAB</span><h1>前端实验</h1>
<?php if ($readingQueue): ?>
<p><a href="/lab">查看 M42 识别实验</a></p>
<div class="lab-panel" id="queue-panel"><h2>M31 观测清单</h2>
<p id="queue-state" role="status">待观测目标 0 个</p>
<div class="lab-actions"><button type="button" id="queue-switch" class="button primary" aria-pressed="false">加入观测清单</button>
<button type="button" class="button" data-method="GET">GET 星系列表</button>
<button type="button" class="button" data-method="POST">POST 预览 M31</button></div>
<pre id="lab-output" aria-live="polite">等待请求</pre></div></section>
<script defer src="/assets/vendor/jquery.min.js"></script><script defer src="/assets/js/lab-queue.js"></script>
<?php else: ?>
<p><a href="/lab?variant=queue">查看 M31 观测清单实验</a></p>
<div class="lab-panel" id="lab-panel"><h2>M42 观测状态</h2><p id="lab-state" role="status">待识别</p><div class="lab-actions"><button type="button" id="lab-switch" class="button primary" aria-pressed="false">切换识别状态</button><button type="button" class="button" data-method="GET">发送 GET</button><button type="button" class="button" data-method="POST">发送 POST</button></div><pre id="lab-output" aria-live="polite">等待请求</pre></div></section>
<script defer src="/assets/vendor/jquery.min.js"></script><script defer src="/assets/js/lab.js"></script>
<?php endif ?>
