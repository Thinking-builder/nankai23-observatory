<?php
/** Public catalog, team, publication and message queries. */
declare(strict_types=1);

final class Portal
{
    public function __construct(private PDO $db) {}

    public function profile(): array
    {
        return $this->db->query('SELECT * FROM obs_team_profile WHERE id = 1')->fetch();
    }

    public function members(): array
    {
        $members = $this->db->query("SELECT m.*, r.name AS role FROM obs_team_members m JOIN obs_team_roles r ON r.id=m.role_id WHERE m.status='active' ORDER BY m.sort_order,m.id")->fetchAll();
        $links = $this->db->prepare('SELECT label,url FROM obs_team_links WHERE member_id=? ORDER BY id');
        foreach ($members as &$member) {
            $links->execute([$member['id']]);
            $member['links'] = $links->fetchAll();
        }
        return $members;
    }

    public function posts(?int $id = null): array
    {
        $sql = "SELECT p.*,m.name AS author,GROUP_CONCAT(t.name, ' / ') AS tags
            FROM obs_portal_posts p JOIN obs_team_members m ON m.id=p.author_id
            LEFT JOIN obs_portal_post_tags pt ON pt.post_id=p.id LEFT JOIN obs_portal_tags t ON t.id=pt.tag_id
            WHERE p.status='published'" . ($id === null ? '' : ' AND p.id=?') . ' GROUP BY p.id ORDER BY p.published_at DESC,p.id DESC LIMIT 12';
        $statement = $this->db->prepare($sql);
        $statement->execute($id === null ? [] : [$id]);
        return $statement->fetchAll();
    }

    public function messages(): array
    {
        return $this->db->query("SELECT name,body,created_at FROM obs_portal_messages WHERE status='approved' ORDER BY id DESC LIMIT 20")->fetchAll();
    }

    public function submitMessage(string $name, string $body): void
    {
        $this->db->prepare('INSERT INTO obs_portal_messages(name,body) VALUES(?,?)')->execute([$name,$body]);
    }

    public function atlas(?int $category = null): array
    {
        $where = $category ? ' WHERE t.category_id=?' : '';
        $parameter = $category ? [$category] : [];
        $observations = $this->db->prepare("SELECT o.observed_on AS date, COUNT(*) AS sessions, SUM(o.duration_min) AS minutes FROM obs_sky_observations o JOIN obs_sky_targets t ON t.id=o.target_id $where GROUP BY o.observed_on ORDER BY o.observed_on DESC LIMIT 12");
        $observations->execute($parameter);
        $targets = $this->db->prepare("SELECT t.code,t.name,t.constellation,t.distance_ly,c.name AS category,c.color,COUNT(o.id) AS sessions
            FROM obs_sky_targets t JOIN obs_sky_categories c ON c.id=t.category_id
            LEFT JOIN obs_sky_observations o ON o.target_id=t.id $where GROUP BY t.id ORDER BY t.id");
        $targets->execute($parameter);
        $stats = $this->db->prepare("SELECT COUNT(o.id) AS sessions,COALESCE(SUM(o.duration_min),0) AS minutes,MAX(o.observed_on) AS latest FROM obs_sky_targets t LEFT JOIN obs_sky_observations o ON o.target_id=t.id $where");
        $stats->execute($parameter);
        return ['history'=>array_reverse($observations->fetchAll()),'targets'=>$targets->fetchAll(),'stats'=>$stats->fetch()];
    }

    public function categories(): array
    {
        return $this->db->query('SELECT id,name FROM obs_sky_categories ORDER BY id')->fetchAll();
    }
}
