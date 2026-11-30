# TEAM-ASSET-001 · 五人美术生产

五包并行启动。各组同一时间开始按各自任务卡准备参照、灰模和独立部件，按 P0/P1 优先、P2/P3 延期或时间允许再做。先确认每件资产的关键参数。尺寸缺项只暂停直接依赖该值的部件。同一队员可继续其他部件，对已准备好规格的项目无需等待其他包。游戏线使用同尺寸灰模或既有模型代理继续开发，以资产 ID 和替换契约接入成果。

| 任务 | 负责人／GitHub | 范围 | 总条目 | P0/P1 必做优先 | P2/P3 后续 |
| --- | --- | --- | ---: | ---: | ---: |
| [TEAM-ASSET-001-A](./A/PROMPT.md) | 柯 / `Octidote` | 居民与剧情人物 | 23 | 20 | 3 |
| [TEAM-ASSET-001-B](./B/PROMPT.md) | zzzbhhh / `Hbzzz` | 军事人物与装备 | 26 | 15 | 11 |
| [TEAM-ASSET-001-C](./C/PROMPT.md) | Koi7 / `duyuxuan922` | 建筑与室内 | 47 | 27 | 20 |
| [TEAM-ASSET-001-D](./D/PROMPT.md) | Jasmine / `Seg1206` | 自然环境与水系 | 42 | 31 | 11 |
| [TEAM-ASSET-001-E](./E/PROMPT.md) | zzzkf / `ZhouKefan` | 道具与生活设施 | 54 | 38 | 16 |
| — | 游戏线 | 运行时与非模型 | 56 | — | — |
| — | 浮风与泠朔 | 共享骨架与贴图图集 | 2 | — | — |
| — | 浮风（本人） | 顾溯川专属模型 | 8 | — | — |

258 条目录 ID 各有唯一归属。五包共 192 条，其中 131 条为 P0/P1 优先必做范围，61 条为后续候选。必做范围含复用登记、参考、结构或标准，比赛截点按已验收可接入交付收口。顾溯川本人模型、共享接口及游戏线条目分别列出。先做已具备条件的关键资产。第一章为 **1556 开放聚落**，后期城防按相应阶段启用。顾溯川现有原 GLB 留用。[顾溯川专属 8 项及接口边界](../../docs/character_design/README.md#浮风负责的顾溯川专属模型)。

- [全量分配表](ASSET_ASSIGNMENTS.csv) · [全量替换规划](ASSET_CONTRACT_CANDIDATE.json) · [YC-012A 逐实例建模规格](YC012A_TEAM_CONTRACT.json) · [38 项灰模对照与待核接口](YC012A_CONTRACT_REVIEW.md) · [设计与接入依据](BASELINES.md)
- [统一开工提示词](../../README.md#发给组员-codex-的统一开工提示词) · [完整开工指南](../../docs/TEAM_CODEX_ONBOARDING.md) · [已填写的角色档案](../../docs/character_design/README.md) · [角色工作稿模板](ROLE_DESIGN_CARD.md)
- [组员指南](../../docs/TEAM_MODELING_TASK_GUIDE.md) · [团队生产规范](../../docs/3D_ASSET_PRODUCTION_STANDARD.md) · [GitHub 工作流](../../docs/GITHUB_WORKFLOW.md)
- [角色母版精简包](../../asset_records/standards/ASSET-BASE-001-R1/README.md) · [木箱静态样板](../../asset_records/models/3D-FUR-005_v01/REPORT.md)
- [组员开工通知草稿](TEAM_MESSAGE_DRAFT.md) · [R1 审阅报告](REPORT.md) · [R2 发布前报告](REPORT_R2.md)

逐项制作说明：[A 居民](A/PRODUCTION.md) · [B 军事](B/PRODUCTION.md) · [C 建筑](C/PRODUCTION.md) · [D 环境](D/PRODUCTION.md) · [E 道具](E/PRODUCTION.md)。

**正式任务 Issue**　[A #1](https://github.com/SmallLightning/shouwang-yongchang/issues/1) · [B #2](https://github.com/SmallLightning/shouwang-yongchang/issues/2) · [C #3](https://github.com/SmallLightning/shouwang-yongchang/issues/3) · [D #4](https://github.com/SmallLightning/shouwang-yongchang/issues/4) · [E #5](https://github.com/SmallLightning/shouwang-yongchang/issues/5)。

每个包有 PROMPT、ACCEPTANCE、逐条资产表和制作说明。任务在个人分支完成，PR 指向 `modeling-list`。由泠朔复核，浮风批准合并。游戏线确认运行时接入和碰撞。团队身份按[开工文件的身份表](../../docs/TEAM_CODEX_ONBOARDING.md#1-用身份找到唯一任务包)匹配。成员自行核对登录账号并接受邀请。
