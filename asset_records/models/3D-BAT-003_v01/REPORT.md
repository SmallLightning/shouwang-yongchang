# 3D-BAT-003 军旗与队旗工作稿 v01

2026-12-02 · TEAM-ASSET-001-B。根据[制作说明](../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-bat-003)和[候选参照板](REFERENCE_DRAFT_v01.png)制作。参照板已送 [Issue #2](https://github.com/SmallLightning/shouwang-yongchang/issues/2#issuecomment-7335457184) 审图，等待负责人回执。

大军旗采用细长旗面和分阶下缘，队旗采用较矮较宽的旗面。每款分别拆旗杆、空白旗面、挂环三组。

大军旗与队旗分别有正背两个 UV 区，均与各自下摆连续。旗面使用独立材质。当前源文件和 GLB 内嵌中性图，另交[褪靛色](3D-BAT-003_cloth_faded_indigo_DRAFT_v01.png)与[暗赭色](3D-BAT-003_cloth_dark_ochre_DRAFT_v01.png)两张同布局替换图。图面留白，待审批后可绘制独立正背图案。128×128 旗面 UV 像素区域分别为大军旗正面 `[4,10,32,114]`、背面 `[35,10,63,114]`、队旗正面 `[67,34,93,90]`、背面 `[98,34,124,90]`。

| 交付 | 实际检查 |
| --- | --- |
| [Blockbench 源文件](3D-BAT-003_flags_DRAFT_v01.bbmodel) | Generic，43 个方块，6 个可编辑分组。原生校验 0 错误、0 警告 |
| [GLB 工作稿](3D-BAT-003_flags_DRAFT_v01.glb) | 6 个刚体网格，1032 顶点，516 三角形，两张内嵌 PNG |
| [调色贴图](3D-BAT-003_palette_DRAFT_v01.png) · [中性旗面](3D-BAT-003_cloth_blank_DRAFT_v01.png) | 同版 128×128 |
| [Blockbench 总览](previews/BLOCKBENCH_MAIN.png) · [细节](previews/BLOCKBENCH_DETAIL.png) | 同版编辑器实拍 |
| [Dora 实拍](previews/DORA.png) · [运行数据与哈希](../../../tasks/TEAM-ASSET-001/B/dora-preview-v01/EQUIPMENT_RUNTIME.json) | Dora SSR 1.10.2.17 实际加载，静态取样 |

独立复核解读 GLB 的位置、法线与贴图坐标，确认正背与分阶下摆连续。四组旗杆与挂环使用单独材质，在 Dora 中实际加载的是中性旗面。

源文件以 +Y 向上，底边 Y=0，展示面沿源 −Z。正式尺寸、碰撞、运行方向、路径和持用接口继续保留 TBD。纹样、阵营配色、挂点、持用镜头及风动由负责人和游戏线确认。

[参照图生成链](REFERENCE_PROMPT.md) · [文件 SHA-256](SHA256.txt)。成品授权随团队审批登记。

[编队原帧与队旗摆位对照](formation-readability-v01/REPORT.md)新增五个战役机位。15 前斜试景中，队侧队旗显著减少遮挡。接近旗面侧缘时仍只见细条，高空总览仍不足以辨识兵种。
