<?php
/** Administrator authentication, dashboard queries and audited mutations. */
declare(strict_types=1);

final class Admin
{
    public function __construct(private PDO $db) {}

    public function authenticate(string $username, string $password): ?int
    {
        $query = $this->db->prepare('SELECT id,password_hash FROM obs_admin_users WHERE username=?');
        $query->execute([$username]);
        $user = $query->fetch();
        return $user && password_verify($password, $user['password_hash']) ? (int)$user['id'] : null;
    }

    public function dashboard(): array
    {
        return [
            'profile'=>$this->db->query('SELECT * FROM obs_team_profile WHERE id=1')->fetch(),
            'members'=>$this->db->query('SELECT * FROM obs_team_members ORDER BY sort_order,id')->fetchAll(),
            'roles'=>$this->db->query('SELECT * FROM obs_team_roles ORDER BY id')->fetchAll(),
            'posts'=>$this->db->query('SELECT * FROM obs_portal_posts ORDER BY id DESC')->fetchAll(),
            'messages'=>$this->db->query('SELECT * FROM obs_portal_messages ORDER BY id DESC LIMIT 100')->fetchAll(),
            'targets'=>$this->db->query('SELECT id,code,name FROM obs_sky_targets ORDER BY code')->fetchAll(),
            'audit'=>$this->db->query('SELECT a.*,u.username FROM obs_admin_audit a JOIN obs_admin_users u ON u.id=a.user_id ORDER BY a.id DESC LIMIT 12')->fetchAll(),
        ];
    }

    public function save(int $adminId, string $action, int $id, array $fields): void
    {
        $this->db->beginTransaction();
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
            $query = $this->db->prepare($sql);
            $query->execute($fields);
            if ($query->rowCount() === 0) {
                throw new InvalidArgumentException('目标记录不存在。');
            }
            $recordId = $id ?: ($action === 'profile' ? 1 : $this->db->lastInsertId());
            $this->db->prepare('INSERT INTO obs_admin_audit(user_id,action) VALUES(?,?)')->execute([$adminId,"$action #$recordId"]);
            $this->db->commit();
        } catch (Throwable $error) {
            $this->db->rollBack();
            throw $error;
        }
    }
}
