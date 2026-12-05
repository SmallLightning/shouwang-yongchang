# 3D-SOL-001 v29 垂带比例

**正面站姿的短带已越过衣摆，长带的露出比例接近两份参考稿。两条带子下段更宽，整件外观仍未通过。**

![两份参考及 v28、v29 的同机位对照](SASH_LENGTH_COMPARISON.png)

用[总览参考稿](../3D-SOL-001_v01/REFERENCE_MAIN_DRAFT_v02.png)和[衣装参考稿](../3D-SOL-001_v01/REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png)的正面画面，沿各图的腰带宽度粗量比例。v29 只调整两条垂带下段，短带尾端局部 Y 延长 1.03 个 Blockbench 单位，长带延长 2.03。长带还做了小幅纵深和横向调整，避让步行时的前摆。两带下端逐渐加宽，原带根的顶两排顶点保留。短带下端偏前微调，以保留深屈时的两带净空。

| 核对项 | 证据与结论 |
| --- | --- |
| 站姿正面长度 | 按两幅实拍共同的 179 像素腰带宽度归一。短带从高于衣摆 11 像素变为低于衣摆 21 像素，归一后约 0.12 倍腰带宽。长带从露出 18 增至 80 像素，约 0.45 倍腰带宽。参考稿的粗量范围分别约为 0.12–0.16、0.43–0.51。短带接近衣装稿，长带落在两稿取样之间。[标注、取样方法和原帧散列](LENGTH_LANDMARKS.json) |
| 正面宽度与动作 | 带尾上方七条扫描行的投影宽度中位数，短带 14→25 像素，长带 19→35 像素。深屈及步行实拍两带从同一腰结接出，未见明显脱开。深屈正面两带局部贴得较近，投影会读成一块浅色，但两个末端仍可辨。持弓镜头会遮住部分带尾。[同机位和相位记录](FOLLOW_CAPTURES.json) |
| 接合、穿插和自相交 | 七段动作各 481 个时点，分别核对 241 对涉及垂带的网格。未检出新增严格横穿或垂带自相交，长、短带各自与腰结的接合保留。粗筛时，只加长的直移试件在步行中会与前摆横穿，未经避让的加宽短带在深屈时会与长带横穿。[密集几何记录](LENGTH_GEOMETRY.json) · [加长候选](LENGTH_FIT.json) · [加宽候选](WIDTH_FIT.json) |
| 原生与运行件 | 在 Blockbench 5.2.2 原生打开、导出中性与峰值源。78 条动画轨、其余 120 个网格、5 张贴图的解码像素与 v28 一致。Dora 使用的运行件由同版双端点组装。[构建记录](LENGTH_EXPORT.json) · [Dora 日志](DORA_FOLLOW.txt) |

[中性 BBMODEL](3D-SOL-001_v29_NEUTRAL_EDITABLE.bbmodel) · [峰值 BBMODEL](3D-SOL-001_v29_PEAK_EDITABLE.bbmodel) · [中性原生 GLB](3D-SOL-001_v29_NEUTRAL_BLOCKBENCH_NATIVE.glb) · [峰值原生 GLB](3D-SOL-001_v29_PEAK_BLOCKBENCH_NATIVE.glb) · [Blockbench 原图](NEUTRAL_BLOCKBENCH_PREVIEW.png) · [Dora 动态 GLB](3D-SOL-001_v29_SASH_LENGTH_DORA.glb) · [文件散列](SHA256SUMS.txt)

参考稿的带体和腰结色温更暖，横截面与层次更清楚。模型衣摆仍较圆，深屈时仍有硬折。正式游戏内的挂点、瞄准、放箭和团队验收仍待核验。
