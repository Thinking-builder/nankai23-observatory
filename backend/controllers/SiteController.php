<?php
/** Common Yii error action for failed backend requests. */
namespace backend\controllers;
class SiteController extends \yii\web\Controller
{
    public function actions()
    {
        return ['error' => ['class' => \yii\web\ErrorAction::class]];
    }
}
