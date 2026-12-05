# 3D-SOL-001 v25 深屈前摆与动作切换

**深屈时前摆下缘弯折更明显。Dora 测试场景中，从深屈切回站姿、步行和普通单膝后的变形残留已消除。整体外观仍未通过。**

![v24 与 v25 的 Dora 同机位对照](FOLD_COMPARISON.png)

| 核对项 | 证据和结论 |
| --- | --- |
| 前摆形状 | 深屈峰值 0.500 s，左右前摆各调整 42 个峰值顶点。相对水平面向下的下段倾角，左片从 39.25° 增至 51.99°，右片从 25.57° 增至 30.25°。下缘平均下降约 0.214 和 0.026 个 Blockbench 单位。正面和斜侧画面里，上段仍明显抬起，右片改善有限。[测量](FOLD_MEASUREMENTS.json) · [参考稿与前一版实拍](../archer-sash-knot-v24/KNOT_COMPARISON.png) |
| 几何净空 | 七段动作各采样 481 个时点。每段比较 228 对部件，未检出新增严格横穿或前摆自相交。深屈时左右前摆与腰部前折片的既有相交分别从 44 处采样时点减至 40、从 42 减至 38。骨骼姿态和贴图沿用 v24。[几何记录](FOLD_GEOMETRY.json) |
| 其他动作 | 两个版本都在测试副本中启用显式归零。站姿四个机位、步行两个时点、普通单膝一个时点，共七组 Dora 同机位原帧的 RGB 完全相同。原 v24 文件保留。拍摄时临时隐藏弓。[帧相位与原图散列](FOLLOW_CAPTURES.json) · [v24 测试副本记录](BASELINE_RESET.json) |
| 原生与运行资产 | 中性和峰值 BBMODEL 均由 Blockbench 5.2.2 原生导出。两端点组装后为 54 轨，显式归零后为 78 轨。最终运行件与从两端点重建的 SHA-256 一致。[端点组装](FOLD_EXPORT.json) · [归零记录](MORPH_RESET.json) · [轨道和网格复验](RESET_EQUIVALENCE.json) |

![同一个角色切出深屈膝，比较未归零及显式归零的原帧](STATE_RECOVERY_COMPARE.png)

Dora 同一实例播放至深屈峰值后，随后动作省略权重轨道会保留此前的前摆与垂带变形。在六段其他动作中，为左右前摆和两条垂带增加共 24 条恒为 0 的权重轨道。原 54 条轨道与网格数据在归零组装中完整保留。

| 同机位同相位切回动作 | 未归零时差异像素 | 显式归零后 |
| --- | ---: | ---: |
| 站姿，0.250 s | 8,971 | 0 |
| 步行，0.050 s | 14,782 | 0 |
| 普通单膝，0.500 s | 13,842 | 0 |

再次切回步行得到相同结果。重复站姿的播放时点有约 0.00073 s 的偏差，表格只采用相位一致的首轮。独立复验从 22 张暖机原帧重新计算 RGB 差异，并核对测试文件与最终运行件的 SHA-256。[切换像素记录](STATE_RECOVERY_RGB.json) · [原帧散列](STATE_RECOVERY_CAPTURES.json) · [Dora 运行日志](STATE_RECOVERY_DORA.txt) · [测试脚本](state-reset-probe.lua)

[中性 BBMODEL](3D-SOL-001_v25_NEUTRAL_EDITABLE.bbmodel) · [峰值 BBMODEL](3D-SOL-001_v25_PEAK_EDITABLE.bbmodel) · [中性原生 GLB](3D-SOL-001_v25_NEUTRAL_BLOCKBENCH_NATIVE.glb) · [峰值原生 GLB](3D-SOL-001_v25_PEAK_BLOCKBENCH_NATIVE.glb) · [Dora 动态 GLB](3D-SOL-001_v25_FOLD_DORA.glb) · [文件散列](SHA256SUMS.txt)

外观复核还需处理深屈时前摆上段的板状抬升，以及参考稿中的腰带布层与腰结位置。正式游戏状态机、弓装备同场的视觉表现和团队验收仍待验证。本版保存在本机。
