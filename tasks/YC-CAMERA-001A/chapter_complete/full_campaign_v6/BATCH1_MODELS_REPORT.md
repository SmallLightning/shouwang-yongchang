# YC-MODELS-BATCH1 · 战场模型接入

2026-12-06 · `fix/v6-playtest` 试玩副本。共扫描 24 个不同资产 ID，选取 18 份带色或定稿候选，并逐一确认 `catalog_battle/3D-*.glb` 与源文件 SHA-256 一致。源报告未注明终验通过的带色件在本候选中保留评审状态。

## 模型、源版本、倍率与落点

| 资产 ID | 源 GLB | 缩放 | 接入位置 |
| --- | --- | --- | --- |
| 3D-SOL-001 | [3D-SOL-001_v33/3D-SOL-001_v33_FRINGE_DORA.glb](../../../../asset_records/models/3D-SOL-001_v33/3D-SOL-001_v33_FRINGE_DORA.glb) | 0.460448 | 我方弓手近景。原版弓与五箭囊随模型；运行件合为 1 个网格图元。 |
| 3D-SOL-002 | [3D-SOL-002_v10/assembly/character.glb](../../../../asset_records/models/3D-SOL-002_v10/assembly/character.glb) | 0.461233 | 我方枪兵与预备队近景。长枪绑定 `HandR`。 |
| 3D-SOL-003 | [3D-SOL-003_v08/assembly/character.glb](../../../../asset_records/models/3D-SOL-003_v08/assembly/character.glb) | 0.459832 | 我方刀盾兵近景。右手刀、左手盾。 |
| 3D-ENM-001 | [3D-ENM-001_v10/assembly/character.glb](../../../../asset_records/models/3D-ENM-001_v10/assembly/character.glb) | 0.472353 | 敌方近战兵上岸后近景，右手刀。 |
| 3D-ENM-002 | [3D-ENM-002_v01/assembly/character.glb](../../../../asset_records/models/3D-ENM-002_v01/assembly/character.glb) | 0.476894 | 敌方弓手近景，左手弓。身体 1H，含弓 1.0395H。 |
| 3D-ENM-004 | [3D-ENM-004_v01/native-roundtrip-v45-review/ENM004-v45-R1-repacked.glb](../../../../asset_records/models/3D-ENM-004_v01/native-roundtrip-v45-review/ENM004-v45-R1-repacked.glb) | 0.552511 | 第三波头目近景，右手刀、原有阵营旗与预警。 |
| 3D-WPN-006 | [3D-WPN-006_v01/v04-full-quiver-v01/quiver-profile-v06/3D-WPN-006_v06_NATIVE.glb](../../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/quiver-profile-v06/3D-WPN-006_v06_NATIVE.glb) | 随弓手 0.460448 | 弓手 v33 已含原配箭囊与五支箭；独立带色 GLB 随源归档。 |
| 3D-BAT-001 | [3D-BAT-001_v01/3D-BAT-001_v01.glb](../../../../asset_records/models/3D-BAT-001_v01/3D-BAT-001_v01.glb) | 1.32 | 主堡门道路侧后方短木栅，(144.164, 0, 21.501)。 |
| 3D-BAT-002 | [3D-BAT-002_v01/3D-BAT-002_v01.glb](../../../../asset_records/models/3D-BAT-002_v01/3D-BAT-002_v01.glb) | 1.34 | 侧门敌台边线拒马，(31.853, 0, 97.549)。布置技能与既有数值沿用原实现。 |
| 3D-BAT-003 | [3D-BAT-003_v01/3D-BAT-003_flags_DRAFT_v01.glb](../../../../asset_records/models/3D-BAT-003_v01/3D-BAT-003_flags_DRAFT_v01.glb) | 0.94 | 主堡门军旗，(141.584, 0, 26.016)。运行件取大军旗，中性旗图，队伍原识别旗保留。 |
| 3D-BAT-004 | [3D-BAT-004_v01/3D-BAT-004_v01.glb](../../../../asset_records/models/3D-BAT-004_v01/3D-BAT-004_v01.glb) | 1.48 | 水关侧后方静态营火石圈，(11.480, 0, 83.490)。 |
| 3D-BAT-005 | [3D-BAT-005_v01/3D-BAT-005_v01.glb](../../../../asset_records/models/3D-BAT-005_v01/3D-BAT-005_v01.glb) | 1.55 | 水关边碎木石料，(21.190, 0, 89.220)。 |
| 3D-BAT-006 | [3D-BAT-006_v01/3D-BAT-006_v01.glb](../../../../asset_records/models/3D-BAT-006_v01/3D-BAT-006_v01.glb) | 1.72 | 侧门敌台后侧有罩备件，(33.602, 0, 94.240)。作为静态布景。 |
| 3D-WPN-002 | [3D-WPN-002_v01/3D-WPN-002_saber_DRAFT_v01.glb](../../../../asset_records/models/3D-WPN-002_v01/3D-WPN-002_saber_DRAFT_v01.glb) | 随使用者；模型空间 1.0 | 刀盾兵、敌步兵和头目 `HandR`。取刀刃与握柄，原展示鞘仍在源件中。 |
| 3D-WPN-003 | [3D-WPN-003_v01/3D-WPN-003_spear_DRAFT_v01.glb](../../../../asset_records/models/3D-WPN-003_v01/3D-WPN-003_spear_DRAFT_v01.glb) | 随枪兵；模型空间 1.0 | 枪兵 `HandR`，原杆握点约 Y=1.40。 |
| 3D-WPN-004 | [3D-WPN-004_v01/3D-WPN-004_bow_DRAFT_v01.glb](../../../../asset_records/models/3D-WPN-004_v01/3D-WPN-004_bow_DRAFT_v01.glb) | 随敌弓兵；模型空间 1.0 | 敌方弓手 `HandL`。友军用弓手原配弓。 |
| 3D-WPN-005 | [3D-WPN-005_v01/3D-WPN-005_arrow_DRAFT_v01.glb](../../../../asset_records/models/3D-WPN-005_v01/3D-WPN-005_arrow_DRAFT_v01.glb) | 0.44 × 现有飞行箭长倍率 | 原箭池，保留飞行曲线、火箭发光及油罐隐藏规则。 |
| 3D-WPN-007 | [3D-WPN-007_v01/3D-WPN-007_shield_DRAFT_v01.glb](../../../../asset_records/models/3D-WPN-007_v01/3D-WPN-007_shield_DRAFT_v01.glb) | 随刀盾兵；模型空间 1.0 | 刀盾兵 `HandL`，扣到背面握把。 |

坐标为第四章第三波原生测试的 X/Y/Z。其他场景阶段会重新在各自防区旁试摆，沿原行军线保留半径加 2.4H 净距，并对道具占地周围 8 点与中心复查通行和高差。加载不到合适模型或安全落点时，人员和箭保留原表现，道具跳过。视觉层未接管路径、碰撞、战斗规则或队伍数据。

## 未入场

| 资产 | 原因 |
| --- | --- |
| 3D-SOL-004 | v02 肩条试装报告整体未通过，远景识别未通过。 |
| 3D-SOL-005 | 资产说明要求复用既有兵种，没有独立可玩角色 GLB。预备队在原规则下显示已接入的枪兵。 |
| 3D-SOL-006 | v02 是指定佩戴侧和专属动作待确认的伤兵试装，当前战场没有独立伤兵视觉状态。 |
| 3D-ENM-003 | 外观预审未通过，肩布为独立试装。原有两类敌兵与头目继续各用对应候选。 |
| 3D-WPN-008 | 有色工作稿把头盔、肩片、护腕并排展示，源任务保留接触净空和挂位待审。 |
| 3D-BAT-007 | 只有摆放试景与文档，无独立 GLB。 |

## 原生验证

- Dora SSR 1.10.2.10 成功解析 `BattleField.lua` 和 `BattleCatalogModels.lua`，实机载入 18 个原始 GLB。六种角色实测静态接地误差小于 0.001H，两段 `Idle` 和 `Walk` 均能启动。靠近时显示新模型，远景、乘船和攀梯继续使用原有低开销与专用动作模型。
- 手持件在备份 GLB 的派生运行件中绑定到原骨骼，枪、刀盾和弓都在原生队列截图可见。弓手将 120 个图元合成 1 个，保留战场调用的待机和步行。五个其他携具兵种也各用一个网格图元。相同机位和步行动作起点的弓手新旧帧中，仅 2 个像素的任一 RGB 通道差大于 2，最大差为 4。
- 用独立 Dora 后台实例跑了第四章第三波两队调往侧门的近景。实际出现了弓手、枪兵、刀盾兵、敌军近战和敌军弓手，六件场景物件落地。头目已单独实机载入和检查持刀，短战场采样未推进到其出场。末次 1600 × 900 短采样为 45.60 FPS，P95 28.99 ms，采样末帧 168 draw calls。未使用此样本作为全程性能验收。
- 模拟目录缺失时，模型加载返回空值且保留原表现入口。比对命令通过 CRLF 兼容的 `git diff --check`。

[挂载队列实拍](catalog_battle/review/lineup.png) · [第四章第三波近景](catalog_battle/review/battle.png) · [原生校验日志](catalog_battle/review/checks.txt)

完成建筑和生活资产接入后，使用同一后台脚本复跑第四章第三波近景。1600 × 900 的 160 帧采样为 51.34 FPS，P95 24.08 ms，末帧 165 draw calls。该短采样低于 60 FPS，没有覆盖整波或高位总览。[合入后 Dora 运行日志](catalog_battle/review/combined-checks.txt)

原始 GLB 按原字节保存在 `catalog_battle/`，`build_draw_models.py` 从这些副本生成用于渲染的 `.draw.glb` 和 `.equipped.glb`。脚本复用 YC-012A 的 GLB 读取器，只写派生件。
