<?php /** Field journal masthead and WordPress Loop templates. */ ?>
<!doctype html>
<html <?php language_attributes(); ?>>
<head><meta charset="<?php bloginfo('charset'); ?>"><meta name="viewport" content="width=device-width, initial-scale=1"><?php wp_head(); ?></head>
<body <?php body_class(); ?>><?php wp_body_open(); ?>
<header class="wrap site-nav"><a href="<?= esc_url(home_url('/')) ?>">⊹ <?php bloginfo('name'); ?></a><a href="<?= esc_url(home_url('/#entries')) ?>">最新日志 ↓</a></header>
<?php if (!is_singular()): ?><section class="hero"><div class="wrap"><h1><?php bloginfo('name'); ?></h1><p><?php bloginfo('description'); ?></p></div></section><?php endif ?>
<main class="wrap" id="entries">
<?php if (is_singular()): while (have_posts()): the_post(); ?><article><h1><?php the_title(); ?></h1><?php the_content(); ?></article><?php endwhile; else: ?>
<h2>最新观测日志</h2><div class="entries"><?php while (have_posts()): the_post(); ?><article class="entry"><time><?= esc_html(get_the_date('Y-m-d')) ?></time><h3><a href="<?php the_permalink(); ?>"><?php the_title(); ?></a></h3><?php the_excerpt(); ?></article><?php endwhile ?></div>
<?php the_posts_pagination(); endif ?>
</main><footer><div class="wrap"><a href="https://science.nasa.gov/image-detail/orion-nebula-xlarge_web/">M42 影像 · NASA、ESA、M. Robberto 与 Hubble Orion Treasury Project Team</a></div></footer>
<?php wp_footer(); ?></body></html>
