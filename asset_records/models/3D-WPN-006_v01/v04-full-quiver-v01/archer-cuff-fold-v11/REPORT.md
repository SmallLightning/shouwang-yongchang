# 3D-SOL-001 弓箭手 v11 浅麻翻边

2026-12-05 · TEAM-ASSET-001-B。v11 从 v10 的袖口净空试件补回外侧布量，保留两侧袖口内衬和开口的顶点坐标。**受测袖口与裸臂净空复验通过，衣装外观仍未完全符合候选稿。** [v10 基线](../archer-cuff-clearance-v10/REPORT.md) · [衣装候选稿](../../../3D-SOL-001_v01/REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png) · [B 包制作要求](../../../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-sol-001)

## 外观与动作

| 核对项 | 结果与证据 |
| --- | --- |
| 浅麻翻边厚度 | 外壁和下沿在可见侧扩出并加厚。按选定的前缘对应截面，三处平均上下跨度从约 0.648 BB 增至 0.957 BB。原生底座试件的两侧袖口闭合网格体积从约 0.000694、0.000695 增至 0.001023、0.001018（GLB 模型单位³），增加约 47%、47%。正面和步行实拍的浅麻边更厚，外挑形态依然明显。 [候选参数](FOLD_CANDIDATES.json) · [待机与步行对照](FOLD_MOTION_COMPARE.png) |
| 屈肘袖内 | 右斜、左斜、低机位的固定框里，按阈值分类的绿色像素从 1,210、426、1,354 降至 1,010、114、1,255。左斜改善最大，右斜和低机位还能看见较大的绿内壁。肘形沿用 v10，参考图的完整围合与自然折角仍有差距。固定框统计颜色可见度。 [屈肘对照](FOLD_DETAIL_COMPARE.png) · [颜色样本](FOLD_PHOTO_SAMPLES.json) |
| 袖口对本侧裸臂 | 实际 Dora 所读 GLB 的七段动作各 961 个时点，左右共 13,454 个侧别采样，严格横穿及非横穿接触候选均为 0。v10 的同口径结果也为 0。 [密集复验](FOLD_DENSE_PAIR.json) |
| 袖口对周边 | 两个改件对邻近衣袄、手臂、护腕及装备按七段各 481 点检查，受测非接合部件对为零事件。与同侧绿袖的原有接合相交仍在。每件袖口的 80 个焊接顶点、160 个三角面形成闭合环，严格自相交检出为 0。 [几何复验](FOLD_GEOMETRY.json) |

## 本机运行输入

v11 可编辑源已在 Blockbench 5.2.2 打开。桌面前台切换期间，使用 v10 原生 GLB 作底座，通过 [网格替换脚本](repack-fold-fixture.py) 严格比对旧版每侧 160 个三角面的坐标与 UV，再只替换对应的 v11 两袖口网格。其余 120 个网格、贴图、节点与七段动画轨道按原导出逐项核对。这个 GLB 是已实跑的本机试件。v11 的独立 Blockbench 原生导出尚未完成。 [可编辑源](3D-SOL-001_v11_FOLD_EDITABLE.bbmodel) · [Dora 试件](3D-SOL-001_v11_FOLD_DORA.glb) · [试件生成及散列](REPACK_EXPORT.json)

Dora SSR 1.10.2.17 保存了 22 张原片，两版同机位、同相位。Idle 和 Walk 保留待机弓，其他测试动作使用去除显示弓的副件。 [截图与相位](FOLD_CAPTURES.json) · [实机日志](DORA_FOLD.txt)

独立复核用原脚本逐字节重建了 Dora 试件，核对 22 张原片、动画数据、仅两个袖口的网格改动及固定框颜色。副本的原 GLB 数据段完整保留。独立复跑左右各七段、每段 961 点的完整袖口净空检查，共 13,454 点，结果与归档一致。

## 复现

- `fit-fold.py <仓库> <v10 BBMODEL> <v09 BBMODEL> <v10 GLB> <v08 pose-clearance.py> <候选 JSON>` 筛查 16 组外侧翻边形态，再用 `build-fold.py <v10 BBMODEL> <v11 BBMODEL> <候选 JSON>` 生成编辑源。
- `repack-fold-fixture.py <仓库> <v10 GLB> <v10 BBMODEL> <v11 BBMODEL> <Dora GLB> <记录 JSON>` 重建本机试件。沿 v10 的地面模型、原装与去弓步骤准备后运行 [Dora 捕获脚本](sleeve-probe.lua)。
- 用 `check-fold.py <仓库> <v10 BBMODEL> <v10 GLB> <本目录>`、`check-cuff-pair-dense.py <仓库> <v10 GLB> <v11 GLB> <v08 pose-clearance.py> <结果 JSON>` 复验。用 `make-comparison.py <本目录> <原参考 PNG>` 重建局部图与固定框计数。 [SHA-256](SHA256.txt)

v11 仅归档到本机 D 盘。衣装侧摆开弧、交领围合、真实镜头兵种辨识及团队正式验收仍待完成。

