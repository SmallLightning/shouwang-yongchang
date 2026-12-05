# 3D-WPN-002 士兵刀工作稿 v01

2026-12-02 · TEAM-ASSET-001-B。根据[制作说明](../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-wpn-002)和[候选参照板](REFERENCE_DRAFT_v02.png)制作。参照板已送 [Issue #2](https://github.com/SmallLightning/shouwang-yongchang/issues/2#issuecomment-7335457184) 审图，等待负责人回执。

阶梯上拐的暗灰刀面、单侧磨浅边和暖褐中短握段。刀身、手柄和带独立开口的刀鞘分组。源文件与 GLB 采用并排展示布局，刀鞘暂置刀身右侧以便对照。

| 交付 | 实际检查 |
| --- | --- |
| [Blockbench 源文件](3D-WPN-002_saber_DRAFT_v01.bbmodel) | Generic，48 个方块，3 个可编辑分组。原生校验 0 错误、0 警告 |
| [GLB 工作稿](3D-WPN-002_saber_DRAFT_v01.glb) | 3 个刚体网格，1152 顶点，576 三角形，一张内嵌 PNG |
| [调色贴图](3D-WPN-002_palette_DRAFT_v01.png) | 同版 128×128 |
| [Blockbench 总览](previews/BLOCKBENCH_MAIN.png) · [细节](previews/BLOCKBENCH_DETAIL.png) | 同版编辑器实拍 |
| [Dora 实拍](previews/DORA.png) · [运行数据与哈希](../../../tasks/TEAM-ASSET-001/B/dora-preview-v01/EQUIPMENT_RUNTIME.json) | Dora SSR 1.10.2.17 实际加载，静态取样 |

独立复核确认刀身和手柄相接、刀鞘单独连通，三分件完整。主四视图的东视两件重叠，分别查看斜视以对照厚度。

源文件以 +Y 向上，底边 Y=0，展示面沿源 −Z。正式尺寸、碰撞、运行方向、路径和持用接口继续保留 TBD。刀盾同装需要游戏线给定正式挂点和体型。

[参照图生成链](REFERENCE_PROMPT.md) · [文件 SHA-256](SHA256.txt)。成品授权随团队审批登记。

