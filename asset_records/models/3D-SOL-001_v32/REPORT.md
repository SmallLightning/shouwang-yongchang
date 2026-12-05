# 3D-SOL-001 v32 弓箭手眉眼

**近景里能分出弧形眉、深色上眼睑、暖棕虹膜、瞳孔和高光。眼形仍比参考稿偏圆，整件外观仍未通过。**

![头脸参考与 v31、v32 的同机位实拍](EYES_COMPARISON.png)

[头脸参考稿](../3D-SOL-001_v01/REFERENCE_DETAIL_HEAD_HAIR_DRAFT_v01.png)使用较收的眼形、清楚的上睑和有明暗层次的棕色虹膜。v32 重做左右眉、眼白与虹膜共六件网格。保留既有眼位，眼角收尖，上睑用深色边，虹膜使用原图集里的两档棕色，外加暗瞳和一处浅色高光。

| 核对项 | 证据与结论 |
| --- | --- |
| 实拍可读性 | 正面、斜侧和转头原片能分辨眉与上眼睑、棕色虹膜与暗瞳。独立复查未见明显悬空。高位全身能辨眉眼形状，高光在该距离不稳定。交臂时现有弓模型会遮住部分眉眼。[22 张原帧与动作时点](FOLLOW_CAPTURES.json) · [交臂原帧](frames/CROSS_LID_NEW.png) |
| 网格与接合 | 初版眉弓的三角形接合有误，最终重新划分封面。六个新网格均闭合、无自相交。七段动作各 481 个时点，每段核对 699 对部件，未检出新增严格横穿。左右眉与脸、左右眼白与脸、左右虹膜与眼白共六组接合逐段保留。[几何与拓扑](EYES_GEOMETRY.json) |
| 交臂弓侧净空 | 试件在左上睑与弓体之间多出第 228、252 两个横穿时点。局部下压并内收上睑后，两处新增时点消除，原有第 229 至 251 的 23 个相交时点仍在。[上睑修正](EYELID_CLEARANCE.json) · [最终重复检查](EYES_GEOMETRY.json) |
| 运行件与保留内容 | 两份 BBMODEL 在 Blockbench 5.2.2 打开并原生导出。78 条动画轨、其余 114 个网格、5 张贴图的解码像素和总计 120 个网格的结构对照可复验。眉弓改用实际折面表达形状，替代了先前长方体的静态转角。[构建记录](EYES_EXPORT.json) · [颜色和轮廓来源](EYES_SHAPE.json) · [Dora 日志](DORA_FOLLOW.txt) |

[中性 BBMODEL](3D-SOL-001_v32_NEUTRAL_EDITABLE.bbmodel) · [峰值 BBMODEL](3D-SOL-001_v32_PEAK_EDITABLE.bbmodel) · [中性原生 GLB](3D-SOL-001_v32_NEUTRAL_BLOCKBENCH_NATIVE.glb) · [峰值原生 GLB](3D-SOL-001_v32_PEAK_BLOCKBENCH_NATIVE.glb) · [Dora 动态 GLB](3D-SOL-001_v32_EYES_DORA.glb) · [文件散列](SHA256SUMS.txt)

参考稿的眼裂更长、更收，外眼角与下睑的过渡更细，当前模型斜侧近眼仍有略睁圆的观感。发块、衣装和正式游戏内的瞄准、放箭、挂点仍须按项目流程核验。
