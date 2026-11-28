<?php
/** Administrator authentication, dashboard queries and audited mutations. */
declare(strict_types=1);
namespace common\models;
use InvalidArgumentException;
use Throwable;

final class Admin extends SqlModel
{

    public function dashboard(): array
    {
        return [
            'profile'=>$this->command('SELECT * FROM obs_team_profile WHERE id=1')->queryOne(),
            'members'=>$this->command('SELECT * FROM obs_team_members ORDER BY sort_order,id')->queryAll(),
            'roles'=>$this->command('SELECT * FROM obs_team_roles ORDER BY id')->queryAll(),
            'posts'=>$this->command('SELECT * FROM obs_portal_posts ORDER BY id DESC')->queryAll(),
            'messages'=>$this->command('SELECT * FROM obs_portal_messages ORDER BY id DESC LIMIT 100')->queryAll(),
            'targets'=>$this->command('SELECT id,code,name FROM obs_sky_targets ORDER BY code')->queryAll(),
            'audit'=>$this->command('SELECT a.*,u.username FROM obs_admin_audit a JOIN obs_admin_users u ON u.id=a.user_id ORDER BY a.id DESC LIMIT 12')->queryAll(),
        ];
    }

    public function save(int $adminId, string $action, int $id, array $fields): void
    {
        $transaction = \Yii::$app->db->beginTransaction();
        try {
            $sql = match ($action) {
                'profile' => 'UPDATE obs_team_profile SET title=?,tagline=?,intro=?,updated_at=CURRENT_TIMESTAMP WHERE id=1',
                'member' => $id
                    ? 'UPDATE obs_team_members SET name=?,initials=?,role_id=?,bio=?,status=? WHERE id=?'
                    : 'INSERT INTO obs_team_members(name,initials,role_id,bio,status) VALUES(?,?,?,?,?)',
                'post' => $id
                    ? "UPDATE obs_portal_posts SET title=?,summary=?,body=?,author_id=?,status=?,published_at=CASE WHEN ?='published' THEN COALESCE(published_at,CURRENT_TIMESTAMP) END,updated_at=CURRENT_TIMESTAMP WHERE id=?"
                    : "INSERT INTO obs_portal_posts(title,summary,body,author_id,status,published_at) VALUES(?,?,?,?,?,CASE WHEN ?='published' THEN CURRENT_TIMESTAMP END)",
                'message' => 'UPDATE obs_portal_messages SET status=? WHERE id=?',
                'observation' => 'INSERT INTO obs_sky_observations(target_id,member_id,observed_on,duration_min,notes) VALUES(?,?,?,?,?)',
            };
            if ($action === 'post') {
                $fields[] = $fields[4];
            }
            if ($id && in_array($action, ['member','post','message'], true)) {
                $fields[] = $id;
            }
            $affected = $this->command($sql, $fields)->execute();
            if ($affected === 0) {
                throw new InvalidArgumentException('目标记录不存在。');
            }
            $recordId = $id ?: ($action === 'profile' ? 1 : \Yii::$app->db->getLastInsertID());
            $this->command('INSERT INTO obs_admin_audit(user_id,action) VALUES(?,?)', [$adminId,"$action #$recordId"])->execute();
            $transaction->commit();
        } catch (Throwable $error) {
            $transaction->rollBack();
            throw $error;
        }
    }
}
