# 3D-SOL-001 弓箭手 v08 交叉臂动作

2026-12-05 · TEAM-ASSET-001-B。本轮修订 v07 的本机 CrossArms 测试动作。交叉姿势及袖口对胸腰、护腕的指定横穿筛查取得进展。**肩袖视觉接合仍有缺陷，完整人物外观未通过。** [v07 外观基线](../archer-jacket-v07/REPORT.md) · [衣装候选设计板](../../../3D-SOL-001_v01/REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png) · [B 包制作要求](../../../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-sol-001)

## 动作改动及证据

| 核对项 | v07 与 v08 的证据 |
| --- | --- |
| 手臂真正交叠 | v07 峰值两拳竖在身体两侧。v08 在前臂抬离胸腰后内收，双手错高。原生导出在 0.5 秒时，左手掌表面伸过正中线约 0.652 BB，右手掌表面伸过正中线约 0.690 BB。两腕枢轴各在本侧，Y 高差约 1.95 BB。 [峰值对照](CROSSARMS_PEAK_COMPARE.png) · [左侧实拍](frames/PEAK_L_NEW.png) · [高俯实拍](frames/PEAK_TOP_NEW.png) |
| 动作过渡 | 用原 R1 上臂及前臂的四条旋转轨重排起手、内收峰值和回位，保留 0、1 秒原端点。Blockbench 时间线的峰值为 0.50 秒。Dora 跨过起手、抬臂、交叠、回落到接近中立位，保存相等播放时点的两版截帧。 [过渡对照](CROSSARMS_TRANSITION_COMPARE.png) · [Blockbench 峰值](BLOCKBENCH_PEAK.png) |
| 袖口与胸腰和护腕 | 两侧袖口对胸襟分别从 567 个检出时点降到 0，对腰袄分别从 326 降到 0，对主护腕左右分别从 47、95 降到 0。受测上护边的 143、187 个时点也降到 0。各版本包含同一动作的 961 个等距取样，含两端。 [原生 GLB 数值证据](NATIVE_CROSSARMS_RESULTS.json) |
| 接合残留 | 两边袖口对本侧裸前臂和旧绿袖仍在全部 961 点有表面横穿。肩部上衣搭接也在全部时点有相交。肩部三角面对数的整段累计左侧由 7,308 增至 11,751，右侧由 7,690 增至 11,304。此数反映离散面相交数量。斜侧仍能看见较大的三角形袖内开口，方肘和翻口过渡偏硬。 [袖臂接合](ARM_SEAMS.json) · [左斜原片](frames/PEAK_L_NEW.png) |
| 其余模型和动画 | 两版实际 GLB 的 122 个网格、节点、顶点和纹理一致，Idle、RaiseHand、BendKnee、TurnHead、Walk、DeepBend 的轨道字节一致。Dora 原片的持弓 Idle、Walk 各自逐像素一致。CrossArms 的两版试件均移除了显示弓的分组，保留背囊与五箭。实际持弓抱臂、换弓交互和正式挂点不在本轮动作试件范围内。 [GLB 导出记录](NATIVE_EXPORT.json) · [实机日志](DORA_CROSSARMS.txt) |

独立复核逐份核对 22 张原片与 Dora 宿主输出，复算两套 961 点脚本，与归档数据一致。独立目视确认双手错高交叠，也确认袖内开口与偏硬肘线仍可见。

## 复现

1. `fit-pose.py` 从 v07 原生 GLB 校验四个枢轴，筛选两侧袖口避让、双手越过正中线且错高的候选角度。采用 [候选角度与估计结果](POSE_CANDIDATE.json) 生成 [可编辑模型](3D-SOL-001_v08_CROSSARMS_EDITABLE.bbmodel)。
2. 在 Blockbench 5.2.2 用原生 glTF 导出功能，选择二进制、比例 16、嵌入贴图、保留动画、分件节点 [原生 GLB](3D-SOL-001_v08_CROSSARMS_NATIVE.glb)。用 v06 已有的分件脚本生成去显示弓副件，在隔离 Dora 用 [实机脚本](crossarm-probe.lua) 采集 22 张 1280×720 原片。
3. 用 `check-native-crossarms.py <仓库> <v07 BBMODEL> <v07 GLB> <本目录>` 复算导出一致性、受测部件的横穿时间和多机位原片。用 `check-arm-seams.py <仓库> <v07 GLB> <v08 GLB> <输出 JSON>` 单独量测同侧袖口接合。过渡视觉证据为实机定格，采样结果只覆盖受测部件和时点。 [SHA-256](SHA256.txt)

v08 只落盘本地候选。下一轮按抬臂和交叉臂共同约束修袖内支撑及肩袖交界，并在同样动作下近看肘部连续感。侧摆开弧和交领外观仍需按原候选图复核。

