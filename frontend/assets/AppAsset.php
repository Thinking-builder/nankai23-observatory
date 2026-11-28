<?php
/** Public observatory stylesheet published from the frontend web root. */
namespace frontend\assets;
class AppAsset extends \yii\web\AssetBundle
{
    public $basePath = '@webroot';
    public $baseUrl = '@web';
    public $css = ['assets/css/site.css'];
}
