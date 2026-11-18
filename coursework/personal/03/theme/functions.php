<?php
/** Theme styles, title tag and block editor features. */
add_action('after_setup_theme', static function (): void {
    add_theme_support('title-tag');
    add_theme_support('wp-block-styles');
});
add_action('wp_enqueue_scripts', static function (): void {
    wp_enqueue_style('hour-angle', get_stylesheet_uri(), [], wp_get_theme()->get('Version'));
});
