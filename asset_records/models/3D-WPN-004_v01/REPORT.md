# 3D-WPN-004 弓工作稿 v01

2026-12-02 · TEAM-ASSET-001-B。根据[制作说明](../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-wpn-004)和[候选参照板](REFERENCE_DRAFT_v01.png) · [补充参照](REFERENCE_DETAIL_TOP_DRAFT_v01.png)制作。参照板已送 [Issue #2](https://github.com/SmallLightning/shouwang-yongchang/issues/2#issuecomment-7335457184) 审图，等待负责人回执。

暖木色分阶弓身、深褐分段握区和浅缠带。视觉弦为独立静态组，正面可看到握区与弦之间的留空。

| 交付 | 实际检查 |
| --- | --- |
| [Blockbench 源文件](3D-WPN-004_bow_DRAFT_v01.bbmodel) | Generic，22 个方块，3 个可编辑分组。原生校验 0 错误、0 警告 |
| [GLB 工作稿](3D-WPN-004_bow_DRAFT_v01.glb) | 3 个刚体网格，528 顶点，264 三角形，一张内嵌 PNG |
| [调色贴图](3D-WPN-004_palette_DRAFT_v01.png) | 同版 128×128 |
| [Blockbench 总览](previews/BLOCKBENCH_MAIN.png) · [细节](previews/BLOCKBENCH_DETAIL.png) | 同版编辑器实拍 |
| [Dora 实拍](previews/DORA.png) · [运行数据与哈希](../../../tasks/TEAM-ASSET-001/B/dora-preview-v01/EQUIPMENT_RUNTIME.json) | Dora SSR 1.10.2.17 实际加载，静态取样 |

独立复核确认弓体和视觉弦两端相接，弧形与握区留空清楚。俯顶图显示整体投影，角色握持留待联调。

源文件以 +Y 向上，底边 Y=0，展示面沿源 −Z。正式尺寸、碰撞、运行方向、路径和持用接口继续保留 TBD。弓与箭囊同装以及挥动时的避让留待正式挂点确认。弦状态与动作由游戏线处理。

[参照图生成链](REFERENCE_PROMPT.md) · [文件 SHA-256](SHA256.txt)。成品授权随团队审批登记。

