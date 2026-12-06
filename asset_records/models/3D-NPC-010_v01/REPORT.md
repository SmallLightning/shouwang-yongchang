# 3D-NPC-010 成年女性母体 · R1 装配与 Dora 验收 v01

TEAM-ASSET-001-A · P1 · Issue #1 · **待复核**。柯（Octidote）负责，泠朔复核，浮风最终验收。仓库 v01 对应获批的贴图与独立试景 r01。

![Blockbench 装配站姿](PREVIEW.png)

第一章 P1 居民母体候选。制作范围为已获批的直裤和短前围片版。六个模块按 R1 工具装配，交付同版可编辑源和单文件 GLB。

[Dora 走步定帧](evidence/dora-npc010-r01/frames/PREVIEW_WALK.png) · [装配源 BBMODEL](3D-NPC-010_v01.bbmodel) · [GLB](3D-NPC-010_v01.glb)

## R1 模块与骨架

| 槽位 | 模块 | 分件 |
| --- | --- | --- |
| body | [npc010_body@1](modules/npc010_body/1/module.json) | 颈、骨盆内衬、手和鞋口内可见脚踝 |
| head | [npc010_head@1](modules/npc010_head/1/module.json) | 头脸与眉眼 |
| hair | [npc010_hair@1](modules/npc010_hair/1/module.json) | 中分前发、后发、低髻和独立素木簪 |
| outfit | [npc010_outfit@1](modules/npc010_outfit/1/module.json) | 交领短衫、内领、袖口、前后摆、短前围片和直裤 |
| shoes | [npc010_shoes@1](modules/npc010_shoes/1/module.json) | 低帮布鞋与薄鞋底 |
| belt | [npc010_belt@1](modules/npc010_belt/1/module.json) | 窄腰带与搭接 |

每个模块包含 model.bbmodel、albedo.png 和 module.json，六套均通过 R1 lint 与显式选版 build。装配图集为 256 × 512，589 个方块的 3,534 个面与获批贴图逐像素一致。按 ID 移除 13 个有对应过渡件的内部覆盖样块，保留 6 个登记区以及原有可见鞋口。body 模块是本次着装组合的底层，覆盖样块用于驱动装配删件。独立换装须针对本体型重新核验覆盖关系。[装配记录](assembly_qa.json) · [图集与删件清单](packing.json)

使用独立候选 `yc-core-fit-010-r01` / `yc-npc-010-r01`。沿用 R1 的 27 个骨名、父级和局部轴。26 个枢轴采用本角色的拟合结果，空置的 Tassel 用作短前围片，位置和动画轨道取获批灰模的 FrontWrap。工具副本只改了 build 中骨架与体型 ID 的配对断言。与标准母版的正式互换性待复核。[骨轴差异](rig_delta.json)

## 动态复核

- 后视发现原试姿中外衫后摆会卷入裤腿。把 20 个后摆方块挂到髋骨，前摆、侧摆和短围片继续按原支点动作。保留获批站姿几何、贴图和走步、屈膝、屈肘关键帧。
- 对所选方块做有向包围盒筛查。原后摆与裤腿最大交叠为走步 1.123 BB、屈膝 1.493 BB。修正后 97 帧走步与 61 帧屈膝的最大值均为站姿已有的内部搭接 0.150 BB。短前围片在这些采样中无交叠。背面与背斜视检查确认裤腿未再露出后摆外侧。[筛查数据](evidence/GARMENT_QA.json) · [走步背面](evidence/NPC010_R1-Walk-rear.png) · [屈膝背面](evidence/NPC010_R1-BendKnee-rear.png)
- 基准站姿两只鞋底均为 Y=0。GLB 动画数值复核中，走步采样支撑脚最低点约为 −0.00041 BB，屈膝约为 −0.00418 BB。两项在试景尺度均低于 0.00013H。屈膝使用获批右膝约 69° 的动作，屈肘用获批试姿检查浅色袖口。[GLB 动作记录](evidence/GLB_QA.json) · [屈肘图](evidence/NPC010_R1-ElbowCheck.png)
- R1 随包 CrossArms 和 DeepBend 保留为压力试姿。DeepBend 采样中支撑脚最高离地约 2.10 BB，极限深屈膝接地未通过。这两项未作为 Dora 成品动作验收。

## Blockbench 和 Dora 独立试景

Blockbench 5.2.2 校验 0 错误、0 警告。GLB 独立读回为 27 关节、1 网格、1 primitive、1 材质，蒙皮 inverse bind 回读通过，近邻采样，内嵌 PNG 与装配图集逐像素一致。GLB 保留编辑源的 −Z 正面和 +Y 向上，试景视觉节点绕 Y 转 180° 转为 +Z。

Dora 1.10.2.7 在独立试景实际加载同一哈希的 GLB，验证站姿 Y=0、1H 展示高度、待机、原地走步、右膝抬起及对话点头。实机影像 1280 × 720、24 fps、12.5 秒，300 帧一一对应原生截图。试景灯光、相机、展示底台和字幕只用于审阅。向前移动、正式导航和运行时足底锁定待验。[原生录制日志](evidence\dora-npc010-r01/DORA_ENGINE.txt) · [运行记录](evidence\dora-npc010-r01/DORA_RUNTIME.json) · [独立试景](evidence\dora-npc010-r01/scene/init.lua)

## 尺寸与接入

| 口径 | 宽 × 高 × 深 |
| --- | --- |
| 穿着绑定站姿 | 11.926 × 32.400 × 7.775 BB |
| GLB 原始 | 0.745375 × 2.025000 × 0.485937 |
| Dora 试景 1H | 0.368086 × 1.000000 × 0.239969 H |

原点为双鞋底基准 (0, 0, 0)。试景缩放为 16 / 32.4 = 0.49382716。Dora +Z 方向下的试景端点依 X、Y、Z 排列，最小端 (−0.184043, 0, −0.145062)，最大端 (+0.184043, 1, +0.094907) H。NPC-009 v08 的 33.520 BB 和 R1 裸身技术样高 33.585 BB 单列用作成人比例对照。NPC-010 尚无签署的放置实例，正式运行尺寸、碰撞体、挂点、路径均为 TBD，由游戏线和浮风、泠朔、柯复核。

## 来源与交付

基线为上游固定提交 `ff9f24448f8e667666e39ee1445dc80d47713c8c` 的 R1 工具。几何、美术与获批的分板来源为同一聊天的原创 r01 交付。参照 PNG、角色设计卡与逐图提示词原样随附，审图批准单列。试景地面复用了团队前一批职业居民的独立试景底板。团队评审材料集中在本资产目录。

[获批参照与来源](REFERENCE_PROMPT.md) · [批准记录](APPROVAL.md) · [完整 SHA-256](SHA256SUMS.txt)

[独立模块目录](modules/README.md) · [复装说明](r1_fit/README.md) · [Dora 回放和截图](evidence\dora-npc010-r01/REPORT.md) · [来源与授权](PROVENANCE.md)
