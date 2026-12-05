# 3D-SOL-001 v26 深屈前摆上段

**深屈时左前摆上段的硬折有所缓和，右片变化较小。整体外观仍未通过。**

![v25 与 v26 在 Dora 的同机位实拍](DRAPE_COMPARISON.png)

[衣装参考稿](../3D-SOL-001_v01/REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png)展示站姿衣摆和跨步时的侧开口。深屈膝的衣摆形状由本轮试作验证。腰线顶排和侧开口边缘保留，左右前摆各修整 36 个峰值顶点。站姿源沿用 v25。

| 核对项 | 证据和结论 |
| --- | --- |
| 峰值折面 | 在深屈 0.500 s 读取运行件骨盆局部平面。腰线往下的相邻两段的倾角差，左片从 42.75° 降至 20.86°，右片从 45.03° 降至 32.05°。左下缘再下降约 0.065 个 Blockbench 单位，右下缘高度基本相同。斜侧实拍仍可见上掀。[运行件量测](DRAPE_MEASUREMENTS.json) |
| 腰部接合 | 首次密扫发现左前摆与前腰折片在第 238、242 个采样时点新增横穿。首次局部试算用 Blockbench 单位，未复现完整 GLB 的两处横穿。改用运行件单位求解并把交界处两个顶点的改动缩到初次拟合的 2% 后，两处新增横穿消失。七段动作各 481 个时点、每段 228 对部件，最终未检出新增严格横穿或前摆自相交。既有腰部接合相交仍在。[首次记录](FIRST_WAIST_CROSSINGS.json) · [几何复验](DRAPE_GEOMETRY.json) |
| Dora 动作和带弓 | 五组站姿、步行、普通单膝原帧均为 0 像素差。深屈正面有弓和隐藏弓的 v25/v26 比对均变化 6,214 像素，差异区域逐像素相同。这个机位的弓未遮住本次改动，另有带弓斜俯和回位斜侧原帧。[构图和像素核验](TRACKS_AND_HELD_VISIBILITY.json) · [22 张原帧散列](FOLLOW_CAPTURES.json) · [Dora 日志](DORA_FOLLOW.txt) |
| 模型和动画 | 中性、峰值源均在 Blockbench 5.2.2 打开并原生导出。Dora GLB 用两端点组装，v25 的 78 条动画轨及节点均一致，其中包括六段动作的显式归零轨。形变目标的数据变化限于两片前摆。[原生组装记录](DRAPE_EXPORT.json) · [归零记录](MORPH_RESET.json) |

[中性 BBMODEL](3D-SOL-001_v26_NEUTRAL_EDITABLE.bbmodel) · [峰值 BBMODEL](3D-SOL-001_v26_PEAK_EDITABLE.bbmodel) · [中性原生 GLB](3D-SOL-001_v26_NEUTRAL_BLOCKBENCH_NATIVE.glb) · [峰值原生 GLB](3D-SOL-001_v26_PEAK_BLOCKBENCH_NATIVE.glb) · [Blockbench 实际预览](PEAK_BLOCKBENCH_PREVIEW.png) · [Dora 动态 GLB](3D-SOL-001_v26_DRAPE_DORA.glb) · [散列](SHA256SUMS.txt)

本地试景沿用旧模型内的弓与箭囊位置。实际游戏的瞄准、放箭、正式挂点和状态机仍待接入核验。服装整体仍有前摆上掀、腰带布层和腰结侧别差异。v26 保存在本机，首批候选的草稿 PR 继续按原范围送审。
