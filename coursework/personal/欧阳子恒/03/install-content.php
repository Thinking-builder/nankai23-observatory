<?php
/** Local CLI-only WordPress installation and journal seed data. */
declare(strict_types=1);
if (PHP_SAPI !== 'cli') {
    http_response_code(404);
    exit;
}
$root = $argv[1] ?? '';
$port = $argv[2] ?? '8081';
$password = getenv('WP_DEMO_PASSWORD');
if (!is_file("$root/wp-load.php") || !$password || !ctype_digit($port)) {
    fwrite(STDERR, "Provide a WordPress root, port, and WP_DEMO_PASSWORD.\n");
    exit(1);
}
$variant = $argv[3] ?? __DIR__;
$metadata = $variant . '/site.json';
$site = is_file($metadata) ? json_decode(file_get_contents($metadata), true, 16, JSON_THROW_ON_ERROR) : [
    'title' => '时角观测日志',
    'description' => '记录每一次曝光、校准和归档。',
    'theme' => 'hour-angle',
    'posts' => [
        ['focus','冬季星野的第一张图','从猎户座的亮星校准焦点，再对暗部进行多帧叠加。'],
        ['stack','曝光与校准记录','归档暗场、平场和可用光场，记录每帧曝光参数。'],
        ['catalog','建立可查阅的目标目录','统一使用 Messier 编号，并保存观测日期和原始条件。'],
    ],
];
$_SERVER['HTTP_HOST'] = "127.0.0.1:$port";
$_SERVER['REQUEST_URI'] = '/';
define('WP_INSTALLING', true);
require "$root/wp-load.php";
require_once "$root/wp-admin/includes/upgrade.php";
require_once "$root/wp-admin/includes/plugin.php";

if (!is_blog_installed()) {
    wp_install($site['title'], 'journal', 'journal@example.invalid', false, '', $password, $site['locale'] ?? 'zh_CN');
}
update_option('blogdescription', $site['description']);
update_option('siteurl', "http://127.0.0.1:$port");
update_option('home', "http://127.0.0.1:$port");
activate_plugin('sqlite-database-integration/load.php', '', false, true);
switch_theme($site['theme']);
foreach ($site['posts'] as [$slug,$title,$content]) {
    if (!get_page_by_path($slug, OBJECT, 'post')) {
        $result = wp_insert_post(['post_name'=>$slug,'post_title'=>$title,'post_content'=>'<!-- wp:paragraph --><p>'.$content.'</p><!-- /wp:paragraph -->','post_status'=>'publish','post_author'=>1], true);
        if (is_wp_error($result)) {
            throw new RuntimeException($result->get_error_message());
        }
    }
}
$first = get_post(1);
if ($first && $first->post_name === 'hello-world') {
    wp_trash_post(1);
}
echo "WordPress journal ready.\n";
