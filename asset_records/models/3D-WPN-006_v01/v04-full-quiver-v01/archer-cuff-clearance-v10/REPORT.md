# 3D-SOL-001 弓箭手 v10 袖口活动净空试作

2026-12-05 · TEAM-ASSET-001-B。v10 是本机净空试件。袖口内侧抬高、翻沿向外退让，肘端顶缘收短 0.14 BB。**浅麻袖口与裸臂的指定净空检查通过，整体衣装外观未通过。v09 保留为外形对照。** [v09 基线](../archer-sleeve-junction-v09/REPORT.md) · [衣装候选稿](../../../3D-SOL-001_v01/REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png) · [B 包制作要求](../../../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-sol-001)

## 原生几何与动作取证

| 核对项 | 结果与证据 |
| --- | --- |
| 按动作定位袖口余量 | 把 v09 实际 GLB 裸臂的边投到袖口局部坐标，对七段动画各取 121 个时点，测十层截面的八个方向范围。在交叉臂，前臂远端也会横切低位截面，测量用于定位折弯方向。用该方向设定内高外低的轮廓，试了 15 组，剔除 7 组外壁会折回的方案。采用的试件保持三角面方向一致、环形开口及各层外壁顺序。 [v09 运动包络](BASELINE_ARM_ENVELOPE.json) · [候选筛查](CUFF_CANDIDATES.json) |
| 同侧浅麻袖口与裸臂 | 按原生导出逐段复验，七段动作每侧各 961 点。v09 的 13,454 个侧别时点均检出严格表面横穿，v10 在同一范围检出 0 个，非横穿接触候选也为 0。采样与实际对照均保持原动作与原枢轴。 [密集复验](CUFF_DENSE_PAIR.json) |
| 周边与原接合 | 四个修改网格对选定衣身、对侧臂、护腕及装备做七段各 481 点扫查，局部接合表所列部件之外未检出相交。袖口与同侧绿袖、裸臂与其同侧绿袖及部分本侧腕手接合中的既有相交仍在。肩袖接合沿用 v09，完整角色的穿插需要逐项继续复验。 [全量部件明细](CUFF_GEOMETRY.json) |
| 版本与可编辑性 | Blockbench 5.2.2 原生打开及导出。两侧袖口每件 80 个焊接顶点、160 个三角面，均为闭合环形网格，实际 GLB 自相交筛查没有横穿。实际分件仍为 122 个，其余 118 件、骨架节点、图集及七段轨迹原样。 [编辑源](3D-SOL-001_v10_CUFF_EDITABLE.bbmodel) · [Blockbench 待机预览](BLOCKBENCH_PREVIEW.png) · [GLB](3D-SOL-001_v10_CUFF_NATIVE.glb) · [导出散列](NATIVE_EXPORT.json) |

## 图对图外观审查

Dora SSR 1.10.2.17 保存 22 张原片，对应 11 组同机位、同动作时点。待机与步行使用持弓版，交叉臂、抬手和屈膝使用去除显示弓的试件。 [原片与时点散列](CUFF_CAPTURES.json) · [实拍日志](DORA_CUFF.txt)

- **袖口贴服感下降。** 内侧翻边抬高后，站姿正面两只袖口都显得薄、硬、向内侧上翘。候选稿的浅麻束口更厚、随肘弯折。不同方向看到的浅麻边厚薄差加大。 [待机与步行对照](CUFF_MOTION_COMPARE.png)
- **屈肘时露出更多内壁。** 交叉臂右斜、左斜和低机位，固定图框中色阈分类出的绿色像素分别从 716、93、705 增至 1,210、426、1,354。该计数衡量实拍颜色可见度。肘端仍偏圆，旧 v09 的袖内覆盖更好。 [屈肘设计与实拍](CUFF_DETAIL_COMPARE.png) · [颜色与图框参数](CUFF_PHOTO_SAMPLES.json) · [低机位新原片](frames/CROSS_LOW_NEW.png)

独立复核完整复算了袖口与裸臂的 14 组 961 点结果，核对了 22 张宿主原图、四个改件及固定框颜色计数。目视确认翻边起翘、厚度下降及袖内壁露出增多。

## 本机复现

- `measure-envelope.py <仓库> <v09 GLB> <v08 pose-clearance.py> <包络 JSON>` 测量局部截面。 `fit-clearance.py <仓库> <v09 BBMODEL> <v09 GLB> <v08 pose-clearance.py> <候选 JSON>` 筛选，再运行 `build-clearance.py <v09 BBMODEL> <v10 BBMODEL> <候选 JSON>`。两侧沿用原有分件、贴图和骨架。
- 在 Blockbench 原生导出嵌入贴图和动作的二进制 GLB，比例 16，分件节点。沿 v09 的同份地面和去弓步骤搭隔离 Dora 试件，运行 [实机脚本](sleeve-probe.lua)。
- `check-clearance.py <仓库> <v09 BBMODEL> <v09 GLB> <本目录>` 核对同版几何、动画、实拍和 481 点扫查。 `check-cuff-pair-dense.py <仓库> <v09 GLB> <v10 GLB> <v08 pose-clearance.py> <结果 JSON>` 核对 961 点袖口／裸臂。 [SHA-256](SHA256.txt)

v10 归档于 D 盘。后续可保留内侧净空，沿外侧补回较厚的麻口并收平翘边，重新复验内壁暴露和交叉臂。交领、侧摆开弧、整体配色和项目正式运行仍未完成验收。

