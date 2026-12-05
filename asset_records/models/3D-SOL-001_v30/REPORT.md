# 3D-SOL-001 v30 衣摆轮廓与侧开口

**衣摆中段在站姿下更平，两侧收束，侧口更容易辨认。整件外观仍未通过。**

![参考稿及 v29、v30 的 Dora 同机位对照](HEM_PROFILE_COMPARISON.png)

[总览参考稿](../3D-SOL-001_v01/REFERENCE_MAIN_DRAFT_v02.png)和[衣装参考稿](../3D-SOL-001_v01/REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png)的正面下摆中段偏平，侧口露出一块较深的楔形。v30 整理前后四片衣摆下半部，保留顶排和原侧片。调整前摆中性形状，深屈峰值仍用 v29 的原前摆顶点。后摆的同一轮廓调整用于两个端点。

| 核对项 | 证据与结论 |
| --- | --- |
| 站姿轮廓 | 以骨盆坐标量实际导出的 GLB。最宽衣摆从 8.275 收至 7.882 个 Blockbench 单位，约为腰带宽的 1.348→1.284 倍。左右前摆中段高低差各约 0.217，降至 0.103 和 0.113 个单位。独立看站姿和步行原片，中段更平，侧口更容易看到。[量测记录](HEM_MEASUREMENTS.json) · [22 张原帧和动作时点](FOLLOW_CAPTURES.json) |
| 左前摆内外层 | 初版在左前摆开口处有内外层自穿。最终只改四个内层顶点，最大内移 0.044 个 Blockbench 单位，保留已经验证的外缘形状。[修正输入](HEM_HIPS_REFINED.json) · [初版与修正版对照记录](INNER_REFINEMENT.json) |
| 动作和接合 | 七段动作各 481 点，每段核对 478 对网格。未检出新增严格横穿或四片摆的自相交。侧片和腰带处的接合保留。深屈峰值前摆的世界坐标顶点和 v29 完全一致。[几何记录](HEM_GEOMETRY.json) |
| 文件与动画 | 中性和峰值 BBMODEL 在 Blockbench 5.2.2 实际打开并原生导出。原 78 条动作轨、其余 118 件网格以及 5 张贴图的解码像素均一致。Dora 动态 GLB 由两端点组装。[原生组装记录](HEM_EXPORT.json) · [Dora 日志](DORA_FOLLOW.txt) |

[中性 BBMODEL](3D-SOL-001_v30_NEUTRAL_EDITABLE.bbmodel) · [峰值 BBMODEL](3D-SOL-001_v30_PEAK_EDITABLE.bbmodel) · [中性原生 GLB](3D-SOL-001_v30_NEUTRAL_BLOCKBENCH_NATIVE.glb) · [峰值原生 GLB](3D-SOL-001_v30_PEAK_BLOCKBENCH_NATIVE.glb) · [Blockbench 预览](NEUTRAL_BLOCKBENCH_PREVIEW.png) · [Dora 动态 GLB](3D-SOL-001_v30_HEM_DORA.glb) · [文件散列](SHA256SUMS.txt)

参考稿的侧口更深，模型正面一侧仍可见较硬的折点，深屈前摆仍有硬折。正式游戏内的瞄准、放箭和挂点及团队验收仍待核验。
