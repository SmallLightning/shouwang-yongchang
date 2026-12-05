# 3D-SOL-006 伤兵 · 短臂布工作稿 v01

2026-12-04 · TEAM-ASSET-001-B · P2。按[制作任务](../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-sol-006)与[设计局部校正版 v02](REFERENCE_DETAIL_ARM_WRAP_DRAFT_v02.png)制作。打开与搭合采用同一连续薄布网格拓扑，各有两个自由端。搭合以短重叠边表达可拆结构，贴着中性袖筒，保留袖口与肘折。

| 状态 | 编辑源和实际预览 |
| --- | --- |
| 打开 | [Blockbench 源](components/arm_wrap_open.bbmodel) · [内嵌贴图 GLB](components/arm_wrap_open.glb) · [Blockbench](previews/BLOCKBENCH_OPEN.png) · [Dora](previews/DORA_OPEN.png) |
| 搭合 | [Blockbench 源](components/arm_wrap_folded.bbmodel) · [内嵌贴图 GLB](components/arm_wrap_folded.glb) · [两自由边](previews/BLOCKBENCH_FOLDED.png) · [Dora](previews/DORA_FOLDED.png) |
| 直袖试装 | [中性袖筒源](previews/straight_sleeve_fit.bbmodel) · [Blockbench](previews/BLOCKBENCH_SLEEVE_FIT.png) |
| 屈肘试装 | [中性袖筒源](previews/bent_elbow_fit.bbmodel) · [Blockbench](previews/BLOCKBENCH_ELBOW_FIT.png) |

Blockbench 5.2.2 原生校验 0 错误、0 警告。独立件搭合的角向重叠为 29°，中性袖筒的代表性 57° 屈肘试装保留袖口和肘折。两个独立 GLB 都通过 Dora 1.10.2.17 实际加载和截图。[运行记录](previews/RUNTIME.json) · [SHA-256](SHA256.txt)。

原角色、正式侧别、配件槽互斥及完整角色动作仍待确认。试装记录只覆盖本副中性袖筒。Dora 复跑将本目录的两个臂布 GLB 与[队长肩条 GLB](../3D-SOL-004_v01/components/shoulder_strap.glb)放入隔离实例的 `SmokeAssets/sol-cloth-parts-v01/`，再运行[脚本](previews/dora-cloth-parts.lua)。
