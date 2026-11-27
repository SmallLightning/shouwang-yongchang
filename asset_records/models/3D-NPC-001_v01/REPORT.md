# 3D-NPC-001 · 王沛 · R1 装配 v01

TEAM-ASSET-001-A，P1，Issue #1。柯（Octidote）负责，泠朔复核，浮风最终验收。当前状态为**待复核**。

v01 对应已确认的贴图 r01 和 R1 装配验收 r01。

![Blockbench 正侧背及斜俯](PREVIEW.png)

[Dora 联合实机演示与验收记录](../3D-NPC-005_v01/evidence/dora-residents-r01/REPORT.md) · [来源与授权](PROVENANCE.md) · [SHA-256](SHA256SUMS.txt)

依据已确认的正式分板和 Blockbench 贴图 r01，保留获批站姿方块和逐面像素。

- 6 个模块，2,412 个面逐像素相同，替换 12 个基础区域。替换件按同骨挂接，颈部及手的登记区保留。各模块另有可编辑源、albedo 和元数据。
- 保留 R1 的 27 骨父子层级，独立版本为 yc-core-fit-001-r01。共有 24 个枢轴有差异。 [骨点对照](rig_delta.json)
- 装配图集 256 × 512。GLB 为 27 关节、单网格、单图元、单不透明材质，内嵌最近邻 PNG。
- 右手作安抚示意，长衣双摆随腿部少量摆动。试景核对 Idle、Talk、Gesture、TurnHead 和 Walk 的播放。
- 原地 Walk 的 61 次采样中，最低支撑鞋底相对平地为 -0.0048 至 +0.0054H。手势骨 HandR 向前最大抬出 0.106H。
- 既有视觉槽为 pei。试景源正面 −Z，Dora 视觉节点转 180° 对齐 +Z。正式碰撞、挂点、地图锚与运行时替换待游戏线确认。

[装配源](3D-NPC-001_v01.bbmodel) · [GLB](3D-NPC-001_v01.glb) · [装配覆盖](packing.json) · [静态图](PREVIEW.png) · [走姿](evidence/WALK.png) · [手势](evidence/GESTURE.png) · [导出检查](evidence/GLB_QA.json)

[装配图集](atlas.png) · [装配核对记录](assembly_qa.json) · [对话帧](evidence/IDLE_TALK.png) · [获批贴图头脸](evidence/approved-texture/DETAIL.png) · [获批贴图顶肩与右侧](evidence/approved-texture/TOP_AND_RIGHT.png) · [获批贴图高位斜俯](evidence/approved-texture/HIGH_ANGLE.png)

[角色设计卡与正式分板](ROLE_DESIGN_CARD.md) · [逐图生成提示词](REFERENCE_PROMPT.md) · [独立模块](modules/README.md) · [拟合骨架与复装](r1_fit/README.md) · [对应灰模接口](../../../tasks/TEAM-ASSET-001/YC012A_CONTRACT_REVIEW.md#3d-npc-001)
