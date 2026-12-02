# 3D-ENM-001 基础敌方近战兵建模与装配工作稿

2026-12-02 · v01 · TEAM-ASSET-001-B。以[本件候选图与出图记录](REFERENCE_PROMPT.md)为造型依据。贴头深色束箍、后结、浅灰交领、暗赭叠胸片、大袖前折及紧凑前倾。以总览正视的角色左髋为本版工具带依据，保持单侧。胸片暂按叠布处理，手持物待选，当前为空手。

编辑源朝前 −Z，+Y 向上，脚底取 Y=0。27 个 R1 核心骨的 UUID、父级、原点和默认旋转保持不变。正式挂点、W×H×D、碰撞、朝向和运行路径由游戏线确认。

## 模型与取证

| 检查 | 实际结果 |
| --- | --- |
| 可编辑独立源 | Generic 项目，115 方块与 256×256 临时配色。保存后的静止同向共面检查 0 组，Blockbench 0 错误、0 警告。 |
| 独立预览 | [四视图](previews/3D-ENM-001_REST_DRAFT_v01.png)、[诊断站姿](previews/3D-ENM-001_STANCE_DRAFT_v01.png)、[步行](previews/3D-ENM-001_WALK_DRAFT_v01.png)、[抬臂](previews/3D-ENM-001_ARM_DRAFT_v01.png)、[交叉手](previews/3D-ENM-001_CROSS_DRAFT_v01.png)、[深屈膝](previews/3D-ENM-001_BEND_DRAFT_v01.png)。动作取 0.5 秒，在编辑器中检查。 |
| 独立 GLB | 27 骨、2,760 顶点、一张内嵌 PNG、一个蒙皮网格和图元。七段 R1 动作及本版 `StanceDraft` 诊断站姿均可回读。 |
| R1 试装 | [部位及图集记录](assembly/packing.json)。四个模块通过 lint，与原 R1 body 合装。替换 14 个声明区域，保留标准颈与双手等 5 个区域。装配版 113 方块，256×512 图集。 |
| R1 实拍与 GLB | [静态](assembly/R1_REST_DRAFT_v01.png)、[诊断站姿](assembly/R1_STANCE_DRAFT_v01.png)、[步行](assembly/R1_WALK_DRAFT_v01.png)。装配 GLB 回读为 27 骨、2,712 顶点、单蒙皮和单图元、8 段候选动作、一张内嵌图集。 |

## R1 模块

| 模块 | 槽位 |
| --- | --- |
| [enm001_head](modules/enm001_head/1/module.json) | head |
| [enm001_hair](modules/enm001_hair/1/module.json) | hair |
| [enm001_outfit](modules/enm001_outfit/1/module.json) | outfit |
| [enm001_shoes](modules/enm001_shoes/1/module.json) | shoes |

各目录包含 model.bbmodel、albedo.png 和 module.json。装配版复用母版的颈和手，和自制前臂存在少许肤色过渡差，后续贴图阶段统一。诊断站姿用于轮廓检查。连续运动穿插、运行接口、素材最终造型与团队验收分别取证。

## 独立预审

可继续作为建模工作稿。暗束箍、赭胸叠布和大袖前折可辨，诊断侧视能读出屈膝前倾。工具袋与饰块确实只挂在角色左髋。静态、诊断站姿、步行取样和 R1 装配图未见明显缺件或大块穿插，步行时腰袋与袖口较近，仍需连续动作复验。左髋摆位、布胸片及空手均为候选。

## Dora 独立试景

Dora SSR 1.10.2.17 实际加载本版 [assembly/character.glb](assembly/character.glb)，并播放 Idle 与 Walk，另播放 StanceDraft。试景内静止底部 Y 约为零。检查绑定、正式碰撞和运行集成仍按游戏线与团队验收。

[实机图、运行值与输入哈希](../../../tasks/TEAM-ASSET-001/B/dora-preview-v01/REPORT.md)

## 文件校验

| 文件 | SHA-256 |
| --- | --- |
| [3D-ENM-001_gray_DRAFT_v01.bbmodel](3D-ENM-001_gray_DRAFT_v01.bbmodel) | `9255420ffa9969efca91568ad4fc839bc5c9632748cec8bc13349906abf3a2e2` |
| [3D-ENM-001_gray_DRAFT_v01.glb](3D-ENM-001_gray_DRAFT_v01.glb) | `945304fd05f20acb62fb8d9a9784d5b46d617b32413ce28cdddbf2b3c02d66bc` |
| [3D-ENM-001_palette_DRAFT_v01.png](3D-ENM-001_palette_DRAFT_v01.png) | `23f097309dc9076f937d2dca26d7049259a872f9e53a18cbc294efef5e32e99a` |
| [previews/3D-ENM-001_ARM_DRAFT_v01.png](previews/3D-ENM-001_ARM_DRAFT_v01.png) | `5c0fdf7c593801752a687a0695b2df55d4f95261ce650f73497defda99226ad8` |
| [previews/3D-ENM-001_BEND_DRAFT_v01.png](previews/3D-ENM-001_BEND_DRAFT_v01.png) | `d3f3e378f60f12501daaf7c99a7e11e090137f3a2f9058977af2cbc63d274cce` |
| [previews/3D-ENM-001_CROSS_DRAFT_v01.png](previews/3D-ENM-001_CROSS_DRAFT_v01.png) | `24cf509202824925e6430b3afd1a9b30eb5ff1a1ff3598070a6320b7338a4a11` |
| [previews/3D-ENM-001_REST_DRAFT_v01.png](previews/3D-ENM-001_REST_DRAFT_v01.png) | `b18c9c63992efb11571f3e75cd47a8913d7064d013943a9adf08afbf61e13bd2` |
| [previews/3D-ENM-001_STANCE_DRAFT_v01.png](previews/3D-ENM-001_STANCE_DRAFT_v01.png) | `a598930f8d3ecc9fe92fb3b7443f3e9757c1f9df26118b60f3eda745486094aa` |
| [previews/3D-ENM-001_WALK_DRAFT_v01.png](previews/3D-ENM-001_WALK_DRAFT_v01.png) | `be7e3ebae00f606c568fdc4b1041be9a2f3993b0873a2c374add3ff7980a8ca5` |
| [assembly/atlas.png](assembly/atlas.png) | `44f483348cf2560c6d671b117f40cc111d9877d9494498e0019764ab6f3ce099` |
| [assembly/character.glb](assembly/character.glb) | `f9508979aca6a7a5a64d6e60e80a87c967fb863957133a11ba4f4721fe4cb3e9` |
| [assembly/model.bbmodel](assembly/model.bbmodel) | `1aaabf4ed052bb4f0fd943ad5146745db7d476bd3db61c296b25595f68fe8b8b` |
| [assembly/packing.json](assembly/packing.json) | `2725e1a44f41b146aff8033b5e5bb5afb8a0b7ae6593eb1d4ce7bf6acb244198` |
| [assembly/R1_REST_DRAFT_v01.png](assembly/R1_REST_DRAFT_v01.png) | `9193fee9d08b08a7684a9ecd47fb40a842f763ab00dee906026a5ce0e4491ba0` |
| [assembly/R1_STANCE_DRAFT_v01.png](assembly/R1_STANCE_DRAFT_v01.png) | `fba1e1643c9fd3dc22d93379de201c14f2469191fda419423ff96bb1c61dbc26` |
| [assembly/R1_WALK_DRAFT_v01.png](assembly/R1_WALK_DRAFT_v01.png) | `936484c7e8e2c81a99d245da1c5fe16fe741bea620e15724523a815aad786051` |
| [modules/enm001_hair/1/albedo.png](modules/enm001_hair/1/albedo.png) | `42baf4964ea8d63bf3850644f9ecc61858801dfdb571c0493cb99cdfa64109b0` |
| [modules/enm001_hair/1/model.bbmodel](modules/enm001_hair/1/model.bbmodel) | `e77c141de6f5593baf4edea25b90f237c9e5e80f2d461fb0a3d83c5b805f849f` |
| [modules/enm001_hair/1/module.json](modules/enm001_hair/1/module.json) | `fd920e7c6c6834298936a5548f72e5a7b4805a9a68d50e48491ceddde45fdefc` |
| [modules/enm001_head/1/albedo.png](modules/enm001_head/1/albedo.png) | `29299fabdc97aeaf75b5f81dee5a253447f8af45db861df21f1236c3c19dca93` |
| [modules/enm001_head/1/model.bbmodel](modules/enm001_head/1/model.bbmodel) | `23f96241cecdd22b4fa45f475de5712fce8deda169375dc4378c9213e65af932` |
| [modules/enm001_head/1/module.json](modules/enm001_head/1/module.json) | `cdb648a60b582ac352891781690097c1a330662dca90da8db012aa93d3615ae2` |
| [modules/enm001_outfit/1/albedo.png](modules/enm001_outfit/1/albedo.png) | `29299fabdc97aeaf75b5f81dee5a253447f8af45db861df21f1236c3c19dca93` |
| [modules/enm001_outfit/1/model.bbmodel](modules/enm001_outfit/1/model.bbmodel) | `83bced3e4e6243c2fbe587f75625375e9dcc6681cc8431ce56e229cf05c314e0` |
| [modules/enm001_outfit/1/module.json](modules/enm001_outfit/1/module.json) | `6f653620cb5867787f33a7bfdc32d374edffccc19ba41517ad9b71d00afc9fc8` |
| [modules/enm001_shoes/1/albedo.png](modules/enm001_shoes/1/albedo.png) | `63553183bf33c59daa73af8db21f022177cac904b92b20ba9767813f15c90a7a` |
| [modules/enm001_shoes/1/model.bbmodel](modules/enm001_shoes/1/model.bbmodel) | `567204db7061811173ed6c81e3493d51331a234cc865342cd262afe564770ade` |
| [modules/enm001_shoes/1/module.json](modules/enm001_shoes/1/module.json) | `d579afb8433be5fe13275a8cc1832978c9681317c2473d8ebf9840ca66331a35` |
