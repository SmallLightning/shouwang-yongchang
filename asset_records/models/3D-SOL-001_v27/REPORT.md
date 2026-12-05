# 3D-SOL-001 v27 腰带布层

**站姿正面与斜侧已能分辨浅麻搭接和深褐底层。腰带局部层次有改善，整件外观仍未通过。**

![参考稿与 v26、v27 的 Dora 实拍](SASH_COMPARISON.png)

[衣装参考稿](../3D-SOL-001_v01/REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png)的浅麻带下方露出较连续的深褐层。v26 的对应区域是一整块浅色。v27 将原腰带做成闭合网格，浅麻上段沿用原颜色，叠边内收，底层沿用原图集的褐色布条色。腰带最高点、最大宽度和深度沿用原件，深褐色部分底部略收。首个试件的褐层高 0.340 个 Blockbench 单位，正面露出过窄，最终提高到 0.515。

| 核对项 | 证据与结论 |
| --- | --- |
| 可见层次 | 同一站姿时点和相机下，指定正面腰带区域有 1,001 像素由浅色变为暖褐色。正面和斜侧可见折边，背面的箭囊仍挡住中央，小幅露出的两侧可辨。普通单膝仍能看见底层。深屈右斜侧前摆边缘有一小块楔形露底，仍有明显的硬直折线。[像素定义和取样区域](SASH_VISIBILITY.json) · [22 张原帧和时点](FOLLOW_CAPTURES.json) |
| 网格与接合 | 原腰带从 12 个三角面改成 52 个三角面，焊接后有 28 个顶点、78 条共享边，闭合、朝外、无自相交。七段动作各 481 个时点，与其余 121 个网格比对，未检出新增严格横穿。每段与腰结和腰带上沿的已有接合均保留。深屈时左、右后摆和腰带的交叠采样点分别由 481 减为 252、224。裤腿的既有相交仍在。[导出拓扑](SASH_TOPOLOGY.json) · [逐动作几何](SASH_GEOMETRY.json) |
| 原生和运行件 | 中性、峰值 BBMODEL 在 Blockbench 5.2.2 原生打开并导出。Dora 动态 GLB 从两端点组装，另外 121 个网格、5 张贴图解码像素及 78 条动作轨数据与 v26 一致。[原生组装](SASH_EXPORT.json) · [归零组装](MORPH_RESET.json) · [Dora 运行日志](DORA_FOLLOW.txt) |

[中性 BBMODEL](3D-SOL-001_v27_NEUTRAL_EDITABLE.bbmodel) · [峰值 BBMODEL](3D-SOL-001_v27_PEAK_EDITABLE.bbmodel) · [中性原生 GLB](3D-SOL-001_v27_NEUTRAL_BLOCKBENCH_NATIVE.glb) · [峰值原生 GLB](3D-SOL-001_v27_PEAK_BLOCKBENCH_NATIVE.glb) · [Blockbench 原图](NEUTRAL_BLOCKBENCH_PREVIEW.png) · [Dora 动态 GLB](3D-SOL-001_v27_SASH_DORA.glb) · [文件散列](SHA256SUMS.txt)

参考稿里的腰带偏暖，褶带和结体更厚，腰结位于正面图的另一侧。v27 的褶线仍较直，深屈上掀仍可见。正式瞄准、放箭、挂点和团队审图仍待核验。
