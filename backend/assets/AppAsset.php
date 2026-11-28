<?php
/** Back-office stylesheet published from the backend web root. */
namespace backend\assets;
class AppAsset extends \yii\web\AssetBundle
{
    public $basePath = '@webroot';
    public $baseUrl = '@web';
    public $css = ['assets/css/admin.css'];
}
