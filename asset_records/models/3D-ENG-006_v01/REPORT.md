# 3D-ENG-006 破损盾与旗帜 · 外观替换工作稿 v01

2026-12-04 · TEAM-ASSET-001-B · P2。按[守堡制作任务](../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-eng-006)，由 [WPN-007 盾牌工作稿](../3D-WPN-007_v01/REPORT.md)和 [BAT-003 军旗、队旗工作稿](../3D-BAT-003_v01/REPORT.md)派生。两份源版本和本派生件均待团队审批。

- 破盾在源 +X 的上段边缘出现阶梯缺口。原面板中心、背带和横握柄保留。切下部分有独立源和 GLB，独立组的局部原点登记在尺寸记录内。
- 军旗和队旗在飞边各加一道撕口，破边独立成组。旗杆、横杆、挂环、整体方向和中性旗面原色沿源版。破边局部减饱和，等正式阵营旗获批后需在相应母版复验。

| 交付 | 文件 |
| --- | --- |
| 结构参照 | [工作稿参照 PNG](REFERENCE_DAMAGE_LAYOUT_DRAFT_v01.png) · [参照与来源](REFERENCE_PROMPT.md) · [候选裁切位置](damage_layout.json) |
| 破盾与裂片 | [破盾 BBMODEL](assembly/shield_damaged.bbmodel) · [破盾 GLB](assembly/shield_damaged.glb) · [裂片 BBMODEL](assembly/shield_fragment.bbmodel) · [裂片 GLB](assembly/shield_fragment.glb) |
| 破军旗和破队旗 | [两种破旗 BBMODEL](assembly/flags_damaged.bbmodel) · [两种破旗 GLB](assembly/flags_damaged.glb) |
| Blockbench 实拍 | [原盾](previews/BLOCKBENCH_SHIELD_INTACT.png) · [破盾](previews/BLOCKBENCH_SHIELD_DAMAGED.png) · [裂片](previews/BLOCKBENCH_SHIELD_FRAGMENT.png) · [原旗](previews/BLOCKBENCH_FLAGS_INTACT.png) · [破旗](previews/BLOCKBENCH_FLAGS_DAMAGED.png) |
| Dora 实拍 | [原件与破损态同机位](previews/DORA_STATE_COMPARISON.png) · [裂片独立加载](previews/DORA_SHIELD_FRAGMENT.png) · [机读运行记录](previews/RUNTIME.json) |
| 技术记录 | [原件与替换件尺寸、裂片局部原点](assembly/source_dimensions.json) · [SHA-256](SHA256.txt) |

三个编辑源在 Blockbench 5.2.2 原生校验均为 0 错误、0 警告。三个静态 GLB 内嵌贴图，按源分组批处理，Dora 1.10.2.17 实测载入。原盾和破盾、原旗和破旗，分别比较运行世界包围盒的六个边界值，实测最大误差为 0。盾背带和握柄、旗杆和挂环保留源几何、坐标和 UV。破边色块移到旗布贴图的空白区。新色块及锁边与原旗布所有 UV 面零重叠，区域外像素与源图一致。

此次为视觉替换试景。正式制造破损状态的时机、碰撞条目与归属色审批仍由游戏线处理。复跑时将两份完整源 GLB 分别命名为 `shield_intact.glb`、`flags_intact.glb`，与三个派生 GLB 一起放入隔离 Dora 实例的 `SmokeAssets/eng006-visual-swap-v01/`，再运行[试景脚本](previews/dora-damage-swap.lua)。

补充[破盾持握状态替换](../3D-VMD-008_v01/runtime-attachment-v01/shield-damage-swap/REPORT.md)。完整盾和破盾使用刀盾兵同一候选左手挂点，五组位置与展示包围盒重合，装回与原帧相同。侧面缺口可见，现有步行后斜视被遮挡。
