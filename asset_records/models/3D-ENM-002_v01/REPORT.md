# 3D-ENM-002 敌方远程兵 · 建模工作稿 v01

2026-12-03 · TEAM-ASSET-001-B · P2。按本次开始建模的指示，从 [v02 候选参照](REFERENCE_PROMPT.md#v02-修订候选)制作角色本体。团队审图与最终验收另待回执。设计依据为 [角色档案](../../../docs/character_design/military.md#3d-enm-002)和[制作任务](../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-enm-002)。

## 造型与拆分

- 工程沿用 R1 核心候选。以同包 [基础敌方近战兵](../3D-ENM-001_v01/REPORT.md)的头脸、局部衣块和鞋作为起点，重新编辑体块和贴图，缩窄外袖、裤腿和鞋，去掉近战兵的胸前厚叠层与左髋工具组。
- 采用扁顶包发布巾、短后结、灰米交领、砂赭短衫、深灰裤、浅麻双道袖绳及右后腰单袋。按总览和后侧图确定候选侧别。项目源正面 −Z、+Y 向上，腰袋在源 +X／+Z，底面 Y=0。制作坐标仅用于工作稿。
- 工作稿保留站直、空手的装配基准，走姿来自 R1 现有动作。宽肩精英对比和最终持具叠加仍需正式验收。独立目视复核确认扁布巾和右后单袋可辨。初稿布巾顶阶较平整，围布与发层的边界比 v02 弱；腰袋偏方，麻绳扣和后结在背光下偏暗。

| 模块 | 版本与范围 |
| --- | --- |
| [头脸](modules/enm002_head/1/module.json) | v1，普通眉眼、窄脸及原颈保留 |
| [扁布巾](modules/enm002_headwrap/1/module.json) | v1，横向布纹、低顶、两短后带 |
| [衣装](modules/enm002_outfit/1/module.json) | v1，交领、短摆、袖绳和右后腰袋 |
| [窄鞋](modules/enm002_shoes/1/module.json) | v1，左右独立，复用原脚部覆盖契约 |

## 交付与验证

四个模块包含独立 BBMODEL、albedo.png 和 module.json，通过团队 R1 `lint`。 [装配源](assembly/model.bbmodel)在 Blockbench 5.2.2 保存，122 个方块，原生校验 0 错误、0 警告。[GLB](assembly/character.glb)有 27 骨、2,928 顶点、单蒙皮和单图元，使用 [256×1024 图集](assembly/atlas.png)，内嵌 RGBA 回读与图集一致。每个顶点都为单骨权重，导出保留 7 个 R1 动作。 [装配记录](assembly/packing.json)与 [SHA-256](SHA256.txt)随包。

- Blockbench 实拍 [站姿多视图](previews/BLOCKBENCH_REST.png) · [步行](previews/BLOCKBENCH_WALK.png) · [抬臂](previews/BLOCKBENCH_RAISE.png) · [屈膝](previews/BLOCKBENCH_DEEP.png)。
- 实际 Dora 1.10.2.17 载入 [正面](previews/DORA_FRONT.png) · [背面](previews/DORA_REAR.png) · [Walk](previews/DORA_WALK.png)。静态包围盒底边为 Y=0；两张待机帧和一张 Walk 取样见[运行记录](previews/RUNTIME.json)，复跑入口为 [dora-enm002.lua](previews/dora-enm002.lua)。
- 正式尺寸、碰撞、挂点、运行路径、佩装及玩法写入仍待游戏线确认。本轮保留空手，动作检查覆盖所列取样。成品授权随团队审批登记。
