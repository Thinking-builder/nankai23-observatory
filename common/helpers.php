<?php
/** Escaping, validated inputs and Yii response helpers shared by migrated views. */
function e(mixed $value): string {
    return \yii\helpers\Html::encode((string) $value);
}
function csrfField(): string {
    return \yii\helpers\Html::hiddenInput(Yii::$app->request->csrfParam, Yii::$app->request->getCsrfToken());
}
function input(string $key, int $limit, bool $required = true): string {
    $raw = Yii::$app->request->post($key, '');
    $value = is_string($raw) ? trim($raw) : '';
    $model = new \yii\base\DynamicModel(['value' => $value]);
    $model->addRule('value', 'string', ['max' => $limit]);
    if ($required) $model->addRule('value', 'required');
    if (!preg_match('//u', $value) || !$model->validate()) {
        throw new InvalidArgumentException('请检查必填字段及输入长度。');
    }
    return $value;
}
