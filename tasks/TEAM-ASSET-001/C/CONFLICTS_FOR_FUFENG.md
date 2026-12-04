# C 包需浮风确认的差异与接入边界

基线 main `4c7dfe9fc0aacc8b3d1c4941bf3f0ab86dfc3644`。身份：柯 `Octidote`；浮风 `SmallLightning`（PR #7 作者及正文核对）。

## 同名资产版本差异

以下 main v01 由浮风原 PR #7 提交，全部保留。C 本地同名文件集不同，另存 v02；v02 表示候选区分，不表示替代或已批准。请确认采用 main、C 候选或继续整合。

|资产|main 保留|本地另存|差异范围|
|---|---|---|---|
|3D-DET-002|[3D-DET-002_v01](../../../asset_records/models/3D-DET-002_v01/REPORT.md)|[3D-DET-002_v02](../../../asset_records/models/3D-DET-002_v02/REPORT.md)|main 1 个源文件；本地 4 组、33 方块。布局、版本结构、参考与报告不同；详见 MIGRATION_MANIFEST.json。|
|3D-DET-003|[3D-DET-003_v01](../../../asset_records/models/3D-DET-003_v01/REPORT.md)|[3D-DET-003_v02](../../../asset_records/models/3D-DET-003_v02/REPORT.md)|main 2 个源文件；本地 2 组、22 方块。布局、版本结构、参考与报告不同；详见 MIGRATION_MANIFEST.json。|
|3D-DET-004|[3D-DET-004_v01](../../../asset_records/models/3D-DET-004_v01/REPORT.md)|[3D-DET-004_v02](../../../asset_records/models/3D-DET-004_v02/REPORT.md)|main 4 个源文件；本地 4 组、74 方块。布局、版本结构、参考与报告不同；详见 MIGRATION_MANIFEST.json。|
|3D-DET-007|[3D-DET-007_v01](../../../asset_records/models/3D-DET-007_v01/REPORT.md)|[3D-DET-007_v02](../../../asset_records/models/3D-DET-007_v02/REPORT.md)|main 2 个源文件；本地 9 组、360 方块。布局、版本结构、参考与报告不同；详见 MIGRATION_MANIFEST.json。|
|3D-DET-009|[3D-DET-009_v01](../../../asset_records/models/3D-DET-009_v01/REPORT.md)|[3D-DET-009_v02](../../../asset_records/models/3D-DET-009_v02/REPORT.md)|main 1 个源文件；本地 3 组、24 方块。布局、版本结构、参考与报告不同；详见 MIGRATION_MANIFEST.json。|

## 柯的新场景、地图和碰撞

- 完整继承柯提交 `4c7dfe9fc0aacc8b3d1c4941bf3f0ab86dfc3644`（场景重建与碰撞盒）；该提交 500 个变更文件逐一列入基线保护校验。
- `tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/` 的运行模型、SceneCollision.lua、VillageDoors.lua、scene-rebuild-asset-index.csv 及其他文件全部保持 main 字节。
- 本包仅增候选目录，不替换柯已接入的建筑模型、108 个场景碰撞单元、门扇绑定、地图坐标或存档迁移。相同实例名不等于运行替换已经获准。
- 请浮风确认：本批可否仅作为候选归档合并，以及今后哪些版本/建筑允许替换运行绑定。确认涉及接入后，需与柯复验室内外衔接、门槛、门扇扫掠、揭顶/遮挡、桥/台阶通行和碰撞，不能引用柯原报告冒充本批通过。

## 共享接口与跨包复用

- SHR-013 仅为旧登记契约的候选快照和样点证据，不修改 YC012A_TEAM_CONTRACT.json 或正式共享接口。未登记锚点/净空/TBD 仍待中央签定。
- MIL-001 原零厚度地面保留；新增栏、门、基座仅独立视觉候选，不能据此调整列队、地面或碰撞。
- ENG-005 所含 E 包既有木箱按原哈希复用，不变更 E 包源或抢占归属。
- 1556 保持开放聚落；城防、施工、未来及现代组件仅候选归档，不向首章提前摆放。

## 合并前门槛

- 等待浮风在本 PR 明确确认本批范围可合并。收到后再同步最新 main、确认柯提交仍为祖先并校验受保护文件。
- 对获准且受影响的装配、通行和碰撞实测并记录；缺项维持待验，不能声称已通过。
- 通过后再转为可评审并按权限合并。Issue #3 仅在整包验收后关闭。
