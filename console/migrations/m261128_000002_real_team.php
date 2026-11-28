<?php
/** Publish the real coursework team while preserving fictional observation authors. */
class m261128_000002_real_team extends yii\db\Migration
{
    public function safeUp()
    {
        $identity = json_decode(file_get_contents(dirname(__DIR__, 2) . '/data/identity.json'), true, 32, JSON_THROW_ON_ERROR);
        $this->update('obs_team_members', ['status' => 'hidden'], ['name' => ['林以星', '顾远', '沈望舒']]);
        foreach ($identity['members'] as $member) {
            $roleId = $this->db->createCommand('SELECT id FROM obs_team_roles WHERE name=:name', [':name' => $member['role']])->queryScalar();
            if (!$roleId) {
                $this->insert('obs_team_roles', ['name' => $member['role']]);
                $roleId = $this->db->getLastInsertID();
            }
            $existing = $this->db->createCommand('SELECT id FROM obs_team_members WHERE name=:name', [':name' => $member['name']])->queryScalar();
            if (!$existing) {
                $this->insert('obs_team_members', [
                    'name' => $member['name'], 'role_id' => $roleId,
                    'bio' => $member['responsibility'], 'initials' => $member['name'] === '王雨萌' ? 'WYM' : 'OY',
                    'sort_order' => $member['role'] === '组长' ? 0 : 1, 'status' => 'active',
                ]);
            }
        }
        $this->update('obs_team_profile', [
            'intro' => '南开23级老兵的互联网数据库开发课程项目。我们以天文观测档案为主题，展示团队协作、数据管理和前后台交互。',
        ], ['id' => 1, 'intro' => '我们记录深空天体、整理观测日志，并将研究笔记开放给每位对夜空好奇的人。']);
    }

    public function safeDown()
    {
        echo "Team identities may have been edited after migration; restore a database backup to undo this change.\n";
        return false;
    }
}
