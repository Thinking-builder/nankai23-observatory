<?php
/** Render the field checklist and individual WordPress posts. */
$entries = is_home() ? get_posts(['numberposts' => 3, 'orderby' => 'ID', 'order' => 'ASC']) : [];
?>
<!doctype html>
<html <?php language_attributes(); ?>>
<head>
<meta charset="<?php bloginfo('charset'); ?>">
<meta name="viewport" content="width=device-width, initial-scale=1">
<?php wp_head(); ?>
</head>
<body <?php body_class(); ?>><?php wp_body_open(); ?>
<header class="site-nav"><div class="wrap"><a href="<?= esc_url(home_url('/')) ?>"><?php bloginfo('name'); ?></a></div></header>
<?php if (is_home()): ?>
<div class="hero"><div class="wrap"><h1><?php bloginfo('name'); ?></h1><p><?php bloginfo('description'); ?></p></div></div>
<main class="wrap layout">
<nav class="index" aria-label="阶段目录">
<h2>按阶段查看</h2><ol>
<?php foreach ($entries as $entry): ?>
<li><a href="#post-<?= esc_attr((string) $entry->ID) ?>"><?= esc_html(get_the_title($entry)) ?></a></li>
<?php endforeach ?>
</ol></nav>
<section><h2>观测准备清单</h2>
<?php foreach ($entries as $entry): ?>
<article class="entry" id="post-<?= esc_attr((string) $entry->ID) ?>">
<h3><a href="<?= esc_url(get_permalink($entry)) ?>"><?= esc_html(get_the_title($entry)) ?></a></h3>
<p><?= esc_html(get_the_excerpt($entry)) ?></p></article>
<?php endforeach ?>
</section></main>
<?php else: ?>
<main class="wrap">
<?php while (have_posts()): the_post(); ?>
<article><h1><?php the_title(); ?></h1><?php the_content(); ?></article>
<?php endwhile ?>
<p><a href="<?= esc_url(home_url('/')) ?>">返回手册</a></p>
</main>
<?php endif ?>
<footer><div class="wrap"><?php bloginfo('name'); ?></div></footer>
<?php wp_footer(); ?></body></html>
