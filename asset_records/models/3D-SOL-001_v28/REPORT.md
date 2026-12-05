# 3D-SOL-001 v28 腰结换侧

**正面看，腰结改到画面右侧，短带在长带左边，与总览和衣装参考稿一致。整件外观仍未通过。**

![两份参考与 v27、v28 的 Dora 同机位对照](KNOT_SIDE_COMPARISON.png)

[总览参考稿](../3D-SOL-001_v01/REFERENCE_MAIN_DRAFT_v02.png)与[衣装参考稿](../3D-SOL-001_v01/REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png)的正面均采用这一侧。v27 的腰结在画面左侧，与胸前斜带收端相邻。v28 把结面及两条垂带在 Blockbench 的 X 轴一起移了 −2.460 个单位，也上提 0.275、向前移 0.148 个单位以保留接合。削短结背下缘，轻调长带下端，避让新侧前摆。

| 核对项 | 证据与结论 |
| --- | --- |
| 侧别与顺序 | Dora 站姿正面能分辨斜带收端与另一侧的布结。独立复查看了站姿、深屈正面和步行斜侧原片，两条垂带仍从同一结面接出，原片未见明显脱开或悬空。纯背面对照为 0 像素差。[22 张原帧和动作时点](FOLLOW_CAPTURES.json) |
| 接合与穿插 | 七段动作各采样 481 个时点，每段比较 360 对相关网格。未检出新增严格横穿或三件变形件自相交。腰结对腰带、短带、长带的接合在每段各 481 点均保留。原侧前摆与腰结在步行从 321 点降为 0，其余六段从 481 降为 0。深屈时原侧裤腿与腰结从 37 点降为 0。[逐段几何记录](SIDE_GEOMETRY.json) |
| 动作和原生导出 | 两个 BBMODEL 在 Blockbench 5.2.2 原生打开并导出。78 条动画轨中有 72 条逐值相同，另外 6 条只是两条垂带整体换位的恒定偏移，取样时点和原有摆动保留。其余 119 个网格以及 5 张贴图的解码像素一致。[位置轨核对](SASH_OFFSET_TRACKS.json) · [原生组装](SIDE_EXPORT.json) |

[中性 BBMODEL](3D-SOL-001_v28_NEUTRAL_EDITABLE.bbmodel) · [峰值 BBMODEL](3D-SOL-001_v28_PEAK_EDITABLE.bbmodel) · [中性原生 GLB](3D-SOL-001_v28_NEUTRAL_BLOCKBENCH_NATIVE.glb) · [峰值原生 GLB](3D-SOL-001_v28_PEAK_BLOCKBENCH_NATIVE.glb) · [Blockbench 原图](NEUTRAL_BLOCKBENCH_PREVIEW.png) · [Dora 动态 GLB](3D-SOL-001_v28_KNOT_SIDE_DORA.glb) · [文件散列](SHA256SUMS.txt)

参考稿的长带垂得更低，布结和腰带的反差也更强。v28 的长带在衣摆以下露出偏短，深屈前摆仍有硬折。正式挂点、瞄准、放箭及团队验收仍待核验。
