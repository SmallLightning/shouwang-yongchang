# 演员、部件和声音替换

美术代理由 make_proxy.py 以 Python 标准库生成单个白色 GLB（36 顶点，六面独立法线，原点在中心，顶点范围 ±0.5）。CamStage 以独立节点设置尺寸、颜色、脚底和关节位置。此处使用浮风授权的 PLACEHOLDER 代理；最新顾溯川模型和正式 Clip 由建模线程管理。本次没有引入角色生产模型或输出新的蒙皮动画。

| 示意对象 | 当前几何/来源 | 替换挂载 |
|---|---|---|
| PLACEHOLDER_hero | 成人标尺约 1H，双脚落地，正面 +Z；身体、头、臂、腿独立 | 游戏世界的实际脚底和 heading；保留现有碰撞、2.45H/s 与命名 |
| PLACEHOLDER_boatman / vendor / farmer / smith / resident | 船家、商贩、农户、铁匠、居民的同规格刚体演员 | 章节以 registry_data 实例或交互锚点定位；owner 为原任务状态机 |
| PLACEHOLDER_pei / de / uncle / instructor | 王沛、王德、王叔杲与训练示意代理 | 宗祠反打使用临时舞台位置，结束恢复；校场使用示意器具 |
| PLACEHOLDER_gate / fragments / jade / rope / boat | 城门、回卷碎片、胸前玉、船缆和简船 | 未来片场独立；玉佩特写读取节点实时世界坐标；章节小船依 berth 源范围取中心 |
| PLACEHOLDER_stage / observer | 镜头实验场建筑分件、树木和观察标尺 | 独立练习布景。第一章地图使用 YC-012A 原有 224 个注册实例 |
| PLACEHOLDER_SFX | CamCues 与分镜清单 | 当前所有音轨静音；事件含所属镜号、标记与实跑秒数。正式空间音量、距离衰减由音频接入时校准 |

语义点 Head 为头顶枢轴，HandL/R 与 FootL/R 为对应刚体枢轴；取手端/脚端时分别叠加局部偏移 (0,−0.265,0) / (0,−0.43,0)。WeaponGrip 已在右手端；JadePendant 是实际胸前节点。演员起移、减速和转身的世界位移只由游戏移动驱动。日常使用 ACT-HERO-IDLE/WALK、实验场 Shift 加速使用 ACT-HERO-RUN；短时间前倾/制动表现 START/STOP，朝向由输入驱动 TURN。开门触碰、聆听、苏醒、倒地、回溯、指向动作均为刚体示意。足底滑步、精细手部与正式蒙皮仍由替换后实机复验。

制作输入为本目录 PROMPT.md、START_NOW.md、UI_ADAPTATION_ADDENDUM.md 和 11 月 28 日的完整度补充。源几何单位、生成参数、材料、动作来自 make_proxy.py、CamStage.lua、CamShots.lua、CamCues.lua。无外部图像生成、音频生成或下载素材。复现与 SHA-256 见 SHA256SUMS.txt。
