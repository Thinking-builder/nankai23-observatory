-- SQLite 3 · UTF-8 · database schema and demonstration data
PRAGMA foreign_keys = ON;
BEGIN;
-- Team profile and presentation
-- 团队对外资料
CREATE TABLE obs_team_profile (id INTEGER PRIMARY KEY CHECK(id=1), title TEXT NOT NULL, tagline TEXT NOT NULL, intro TEXT NOT NULL, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
-- 成员角色
CREATE TABLE obs_team_roles (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
-- 团队成员
CREATE TABLE obs_team_members (id INTEGER PRIMARY KEY, role_id INTEGER NOT NULL REFERENCES obs_team_roles(id), name TEXT NOT NULL, bio TEXT NOT NULL, initials TEXT NOT NULL, sort_order INTEGER NOT NULL DEFAULT 0, status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','hidden')));
-- 成员链接
CREATE TABLE obs_team_links (id INTEGER PRIMARY KEY, member_id INTEGER NOT NULL REFERENCES obs_team_members(id) ON DELETE CASCADE, label TEXT NOT NULL, url TEXT NOT NULL);
-- Observatory catalog and log
-- 天体分类
CREATE TABLE obs_sky_categories (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, color TEXT NOT NULL);
-- 天体目录
CREATE TABLE obs_sky_targets (id INTEGER PRIMARY KEY, category_id INTEGER NOT NULL REFERENCES obs_sky_categories(id), code TEXT NOT NULL UNIQUE, name TEXT NOT NULL, constellation TEXT NOT NULL, distance_ly INTEGER NOT NULL CHECK(distance_ly>=0));
-- 观测日志
CREATE TABLE obs_sky_observations (id INTEGER PRIMARY KEY, target_id INTEGER NOT NULL REFERENCES obs_sky_targets(id), member_id INTEGER NOT NULL REFERENCES obs_team_members(id), observed_on TEXT NOT NULL, duration_min INTEGER NOT NULL CHECK(duration_min>0), notes TEXT NOT NULL);
-- Publication, comments and access
-- 观测笔记
CREATE TABLE obs_portal_posts (id INTEGER PRIMARY KEY, author_id INTEGER NOT NULL REFERENCES obs_team_members(id), title TEXT NOT NULL, summary TEXT NOT NULL, body TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'draft' CHECK(status IN ('draft','published')), published_at TEXT, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
-- 笔记标签
CREATE TABLE obs_portal_tags (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
-- 笔记标签关联
CREATE TABLE obs_portal_post_tags (post_id INTEGER NOT NULL REFERENCES obs_portal_posts(id) ON DELETE CASCADE, tag_id INTEGER NOT NULL REFERENCES obs_portal_tags(id) ON DELETE CASCADE, PRIMARY KEY(post_id,tag_id));
-- 访客留言
CREATE TABLE obs_portal_messages (id INTEGER PRIMARY KEY, name TEXT NOT NULL, body TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','approved','hidden')), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
-- 管理员账户
CREATE TABLE obs_admin_users (id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
-- 管理操作审计
CREATE TABLE obs_admin_audit (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES obs_admin_users(id), action TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE INDEX obs_sky_observations_date ON obs_sky_observations(observed_on);
CREATE INDEX obs_portal_posts_status ON obs_portal_posts(status,published_at);
CREATE INDEX obs_portal_messages_status ON obs_portal_messages(status,created_at);
INSERT INTO obs_team_profile(id,title,tagline,intro) VALUES(1,'天文观测档案','将遥远的光，留在数据库里。','南开23级老兵的互联网数据库开发课程项目。我们以天文观测档案为主题，展示团队协作、数据管理和前后台交互。');
INSERT INTO obs_team_roles VALUES(1,'观测记录'),(2,'数据整理'),(3,'影像处理');
INSERT INTO obs_team_members VALUES(1,1,'林以星','整理深空目标的观测时段与现场记录。','LX',1,'hidden'),(2,2,'顾远','负责图表、天体目录与观测数据归档。','GY',2,'hidden'),(3,3,'沈望舒','处理成像素材并撰写图像说明。','SW',3,'hidden');
INSERT INTO obs_team_links VALUES(1,1,'项目笔记','#notes'),(2,2,'数据总览','#atlas'),(3,3,'观测图像','#top');
INSERT INTO obs_sky_categories VALUES(1,'星云','#f1a479'),(2,'星团','#87e8cd'),(3,'星系','#a9b9ff');
INSERT INTO obs_sky_targets VALUES(1,1,'M42','猎户座大星云','猎户座',1344),(2,2,'M45','昴星团','金牛座',444),(3,3,'M31','仙女座星系','仙女座',2537000),(4,1,'M8','礁湖星云','人马座',4100),(5,3,'M51','涡状星系','猎犬座',31000000),(6,2,'M13','武仙座球状星团','武仙座',25000);
INSERT INTO obs_sky_observations VALUES(1,1,1,'2026-10-04',70,'对比核心与外缘亮度'),(2,2,2,'2026-10-08',45,'核对明亮成员星'),(3,3,3,'2026-10-11',100,'叠加长曝光图像'),(4,4,1,'2026-10-15',65,'标记暗带边界'),(5,5,2,'2026-10-19',90,'记录旋臂可见性'),(6,6,3,'2026-10-22',55,'分辨外围亮星'),(7,1,1,'2026-10-26',115,'补拍低曝光核心'),(8,3,2,'2026-10-29',80,'复核背景噪声'),(9,2,3,'2026-11-02',60,'对照星图'),(10,5,2,'2026-11-06',105,'进行二次成像'),(11,6,1,'2026-11-10',75,'更新焦距与曝光记录'),(12,1,2,'2026-11-14',130,'归档冬季观测样本');
INSERT INTO obs_portal_posts VALUES(1,1,'猎户座重新升起','从 M42 开始，重新校准冬季深空观测计划。','用短曝光保留核心细节，再合并长曝光帧恢复外层结构。数据库保留了不同夜晚的积分时间，便于比较条件变化。','published','2026-11-14 14:00:00','2026-11-14 14:00:00'),(2,2,'给观测数据一个地址','统一目标编号、时间格式和观测者关联。','同一天体可以有多条观测日志。我们按目标归档原始记录，并在仪表上按日期汇总时长与数量。','published','2026-11-06 12:00:00','2026-11-06 12:00:00'),(3,3,'如何记录一个星团','控制曝光，保留星点之间的颜色与亮度差。','在拍摄结束后标记能辨认的成员星。整理时将环境条件、总曝光与目标编号一并保存。','published','2026-11-02 12:00:00','2026-11-02 12:00:00');
INSERT INTO obs_portal_tags VALUES(1,'现场笔记'),(2,'数据归档'),(3,'影像');
INSERT INTO obs_portal_post_tags VALUES(1,1),(2,2),(3,3);
INSERT INTO obs_portal_messages(id,name,body,status,created_at) VALUES(1,'夜空访客','期待下一次观测记录。','approved','2026-11-15 10:00:00');
INSERT INTO obs_team_roles VALUES(4,'组长'),(5,'组员');
INSERT INTO obs_team_members VALUES(4,4,'王雨萌','项目统筹、前台页面与交互维护。','WYM',0,'active'),(5,5,'欧阳子恒','后台功能、数据库与部署维护。','OY',1,'active');
COMMIT;
