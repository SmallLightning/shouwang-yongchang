# 3D-NPC-008 · 铁匠 · R1 装配 v01

TEAM-ASSET-001-A，P1，Issue #1。柯（Octidote）负责，泠朔复核，浮风最终验收。当前状态为**待复核**。

v01 为仓库交付版本，对应已确认的贴图 r01 和 R1 装配验收 r01。

[Dora 实机演示与三人同尺度对照](../3D-NPC-006_v01/evidence/dora-occupations-r01/REPORT.md) · [来源与授权](PROVENANCE.md) · [文件校验](SHA256SUMS.txt)

![Blockbench 成品正侧背及高位斜俯](PREVIEW.png)

[装配 BBMODEL](3D-NPC-008_v01.bbmodel) · [运行候选 GLB](3D-NPC-008_v01.glb) · [装配图集](atlas.png) · [骨点差异](rig_delta.json) · [覆盖与像素检查](assembly_qa.json) · [GLB 检查](evidence/GLB_QA.json)

- 6 个模块均通过 lint，按各自版本 @1 显式装配。实际移除 10 个内部覆盖区，保留颈、手及其余列明的露肤区。逐面核对 2,766 个可见源面，纹理与获批贴图 r01 一致。稳定覆盖区 UUID 对照见装配检查。
- 骨架 yc-core-fit-008-r01 保留 R1 的 27 骨命名、父级和局部零轴，24 个拟合枢轴单列。局部工作区仅将体型和骨架配对校验改成该角色 ID。原版 yc-core-1 的枢轴互换需泠朔、浮风复核。
- GLB 为一个网格、一个 primitive 和一个不透明材质，图集内嵌并采用最近邻。源正面 −Z，试景视觉节点转一次 180° 朝 +Z。统一缩放 16 / 33.585，站姿鞋底实测 Y=0.00000000 H。
- Dora 1.10.2.7 播放待机、点头、抬手示意、转头与原地行走。原地步态在 GLB 采样中，较低鞋底 Y 范围为 0.00047 到 0.00245 H。
- 锤、钳及敲击动作待 E 包，跨步与围裙的正式运动范围待游戏线。正式地图上的站位、碰撞和触发按现有接口单独确认。

[正侧背与斜俯](PREVIEW.png) · [动作抬手](evidence/Smith_R1-RaiseHand.png) · [诊断屈膝](evidence/Smith_R1-BendKnee.png) · [动作走姿](evidence/Smith_R1-Walk.png) · [角色设计卡、分板及提示词](ROLE_DESIGN_CARD.md)

[装配覆盖清单](packing.json) · [19 个登记基础区与现有槽位](../../../tasks/TEAM-ASSET-001/YC012A_CONTRACT_REVIEW.md#3d-npc-008) · [独立模块目录](modules/README.md) · [拟合骨架与复装](r1_fit/README.md)
