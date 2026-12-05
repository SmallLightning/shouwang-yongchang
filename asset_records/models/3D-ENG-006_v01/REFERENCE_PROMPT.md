# 3D-ENG-006 破损替换件 · 结构参照

2026-12-04 · v01 · 局部候选，待审图。[制作任务](../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-eng-006)。

[结构参照 PNG](REFERENCE_DAMAGE_LAYOUT_DRAFT_v01.png)由本仓库 [WPN-007 盾牌编辑源](../3D-WPN-007_v01/3D-WPN-007_shield_DRAFT_v01.bbmodel)和 [BAT-003 旗帜编辑源](../3D-BAT-003_v01/3D-BAT-003_flags_DRAFT_v01.bbmodel)的方块正投影生成。盾的上侧边缘、军旗及队旗的飞边以赭红标出候选移除范围。没有使用外部图像或生成模型。源件外观板见[盾牌参照](../3D-WPN-007_v01/REFERENCE_PROMPT.md)与[旗帜参照](../3D-BAT-003_v01/REFERENCE_PROMPT.md)。

制图使用本地 Python 3.12 与 Pillow。绘制规则为沿原件投影，并标示[逐件切边源坐标](damage_layout.json)。盾裂片可分离。盾背握位、旗杆和挂环保持原样。该图的正投影绘制采用源坐标 +X 朝右，Blockbench 的 north 相机从 −Z 看时 +X 位于画面左侧。
