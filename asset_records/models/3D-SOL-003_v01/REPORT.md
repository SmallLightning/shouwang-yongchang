# 3D-SOL-003 刀盾兵建模与装配工作稿

2026-12-02 · v01 · TEAM-ASSET-001-B。以[本件候选图与出图记录](REFERENCE_PROMPT.md)为造型依据。宽肩胯、栗灰交领短褂、麻绑护袖与短发束。左脚鞋形外转，额带及背后布尾独立可辨。左盾与右刀另属独立装备，本稿空手。

编辑源朝前 −Z，+Y 向上，脚底取 Y=0。27 个 R1 核心骨的 UUID、父级、原点和默认旋转保持不变。正式挂点、W×H×D、碰撞、朝向和运行路径由游戏线确认。

## 模型与取证

| 检查 | 实际结果 |
| --- | --- |
| 可编辑独立源 | Generic 项目，106 方块与 256×256 临时配色。保存后的静止同向共面检查 0 组，Blockbench 0 错误、0 警告。 |
| 独立预览 | [四视图](previews/3D-SOL-003_REST_DRAFT_v01.png)、[诊断站姿](previews/3D-SOL-003_STANCE_DRAFT_v01.png)、[步行](previews/3D-SOL-003_WALK_DRAFT_v01.png)、[抬臂](previews/3D-SOL-003_ARM_DRAFT_v01.png)、[交叉手](previews/3D-SOL-003_CROSS_DRAFT_v01.png)、[深屈膝](previews/3D-SOL-003_BEND_DRAFT_v01.png)。动作取 0.5 秒，在编辑器中检查。 |
| 独立 GLB | 27 骨、2,544 顶点、一张内嵌 PNG、一个蒙皮网格和图元。七段 R1 动作及本版 `StanceDraft` 诊断站姿均可回读。 |
| R1 试装 | [部位及图集记录](assembly/packing.json)。四个模块通过 lint，与原 R1 body 合装。替换 14 个声明区域，保留标准颈与双手等 5 个区域。装配版 104 方块，256×512 图集。 |
| R1 实拍与 GLB | [静态](assembly/R1_REST_DRAFT_v01.png)、[诊断站姿](assembly/R1_STANCE_DRAFT_v01.png)、[步行](assembly/R1_WALK_DRAFT_v01.png)。装配 GLB 回读为 27 骨、2,496 顶点、单蒙皮和单图元、8 段候选动作、一张内嵌图集。 |

## R1 模块

| 模块 | 槽位 |
| --- | --- |
| [sol003_head](modules/sol003_head/1/module.json) | head |
| [sol003_hair](modules/sol003_hair/1/module.json) | hair |
| [sol003_outfit](modules/sol003_outfit/1/module.json) | outfit |
| [sol003_shoes](modules/sol003_shoes/1/module.json) | shoes |

各目录包含 model.bbmodel、albedo.png 和 module.json。装配版复用母版的颈和手，和自制前臂存在少许肤色过渡差，后续贴图阶段统一。诊断站姿用于轮廓检查。连续运动穿插、运行接口、素材最终造型与团队验收分别取证。

## 独立预审

可继续作为建模工作稿。独立与 R1 装配实拍中，宽肩、栗灰外褂、浅灰麻交领、细额带短发束和双臂麻绑袖保持可辨，未见明显装配缺件。下一版细化下颌到领口、肩袖边角、胯腿与鞋的宽稳轮廓，并统一装配版的手颈肤色。刀盾未试装，正式握点、动态避让和接地仍需测试。

## Dora 独立试景

Dora SSR 1.10.2.17 实际加载本版 [assembly/character.glb](assembly/character.glb)，并播放 Idle 与 Walk，另播放 StanceDraft。试景内静止底部 Y 约为零。检查绑定、正式碰撞和运行集成仍按游戏线与团队验收。

[实机图、运行值与输入哈希](../../../tasks/TEAM-ASSET-001/B/dora-preview-v01/REPORT.md)

## 指挥远景与候选图对照

[角色、衣袖与两侧远景原像素](appearance-review-v01/REPORT.md)显示，上袖外缘、裤腿和双鞋在当前装配中偏窄。31–33 像素的两侧敌我盲辨仍未通过。先以同姿站相分开比较衣裤宽度和足距，表中比例只用于定位差异。

已按上袖判断制作 [v02 可编辑装配与两侧同景复拍](../3D-SOL-003_v02/REPORT.md)。两名读者的首次盲辨没有证实新袖能提高远景敌我辨识。

## 文件校验

| 文件 | SHA-256 |
| --- | --- |
| [3D-SOL-003_gray_DRAFT_v01.bbmodel](3D-SOL-003_gray_DRAFT_v01.bbmodel) | `9ca49ab0e7c037aeb97d63e07c087a4fe4c428d582bc792920bcfc70c640cf7f` |
| [3D-SOL-003_gray_DRAFT_v01.glb](3D-SOL-003_gray_DRAFT_v01.glb) | `4b5c1cbf23746418439a9676f32617a08b4ecb4f020e369cb4459a4e5ae1ef26` |
| [3D-SOL-003_palette_DRAFT_v01.png](3D-SOL-003_palette_DRAFT_v01.png) | `40c08446a3f80cdd271dc6677eee155c835c0aaea1bd88b5d12ea37fd6433ab5` |
| [previews/3D-SOL-003_ARM_DRAFT_v01.png](previews/3D-SOL-003_ARM_DRAFT_v01.png) | `b8ccc0115ede703a9d14b559c9b4771983612c5581e9e105e16b589963e0a43f` |
| [previews/3D-SOL-003_BEND_DRAFT_v01.png](previews/3D-SOL-003_BEND_DRAFT_v01.png) | `af1a6afbf64430ef2082785fec85ba2377b80cc38ef247299ab0af2742de143c` |
| [previews/3D-SOL-003_CROSS_DRAFT_v01.png](previews/3D-SOL-003_CROSS_DRAFT_v01.png) | `00baef97da5ab47a8164ca539c9a4c2472a323ae52813f8e0583768d5a15c468` |
| [previews/3D-SOL-003_REST_DRAFT_v01.png](previews/3D-SOL-003_REST_DRAFT_v01.png) | `287fc7577a830eae1e9c8e68443d4ff5b8e2d3684165df58de5c275022314079` |
| [previews/3D-SOL-003_STANCE_DRAFT_v01.png](previews/3D-SOL-003_STANCE_DRAFT_v01.png) | `93704ca92c84c5416a32f2f1be3b545229aef57cbe07567ffc428437c397ccfd` |
| [previews/3D-SOL-003_WALK_DRAFT_v01.png](previews/3D-SOL-003_WALK_DRAFT_v01.png) | `d13743680572aaa8e7d3c04799852f15d6554b218744f23af1e67b236e2919bd` |
| [assembly/atlas.png](assembly/atlas.png) | `43d8fa31e6a256a9f5b70c58b96dbd326172971742c2d912daa3dadc4ca9474a` |
| [assembly/character.glb](assembly/character.glb) | `1974a6731e1a61bb7dcfab0a6b93e71e34356cfabcc4663763b8a73607d7759a` |
| [assembly/model.bbmodel](assembly/model.bbmodel) | `c02ac154ffc7ea78a93d5247b136fd8b13ec39c2affc65a6a97ab9ae2ae5bb01` |
| [assembly/packing.json](assembly/packing.json) | `bcf4d668d14a9311b12e05f366fcc9b4b5988d8e1b18adbdabb327ea4f14ae3c` |
| [assembly/R1_REST_DRAFT_v01.png](assembly/R1_REST_DRAFT_v01.png) | `7fef7f1f2d3d91999ac6fc4b4bf02e1737ac3530f5c993cdb0f8b1e1d8b43e87` |
| [assembly/R1_STANCE_DRAFT_v01.png](assembly/R1_STANCE_DRAFT_v01.png) | `b5a7f29a6e273640b8d05f63ce353ea036f9df338ed33ddc0e0f5651f119587a` |
| [assembly/R1_WALK_DRAFT_v01.png](assembly/R1_WALK_DRAFT_v01.png) | `52806123ff12c54df85658dc66896930f01b95b672dc0f0225b67aebba200f87` |
| [modules/sol003_hair/1/albedo.png](modules/sol003_hair/1/albedo.png) | `c9c3dd4abfcbf2e612040fd7e4634cae1af183c4a79e235370026fab9f03a769` |
| [modules/sol003_hair/1/model.bbmodel](modules/sol003_hair/1/model.bbmodel) | `b245c57e5adfd71b34ff20bbb0fa97667b1947e1ef6cf9eade8d630febdc497c` |
| [modules/sol003_hair/1/module.json](modules/sol003_hair/1/module.json) | `c0b116ab8124a236f744b974c3c0d9e35ac81c56f73c89a7e5ed79443bbb20d0` |
| [modules/sol003_head/1/albedo.png](modules/sol003_head/1/albedo.png) | `c45241f778b051a91868ffbf48d60e4c8a7487df6902ad2eb2d4debcc65a55cb` |
| [modules/sol003_head/1/model.bbmodel](modules/sol003_head/1/model.bbmodel) | `e3017640e7423d5f9aefb4ff20b04688c9e2820a9f6b9120857e031e2bb2167a` |
| [modules/sol003_head/1/module.json](modules/sol003_head/1/module.json) | `c72f4c756d732d5f913435b71bc36ddc5dba0e21762f17b6696de2ab7c472fcd` |
| [modules/sol003_outfit/1/albedo.png](modules/sol003_outfit/1/albedo.png) | `057028ba5ba382454c9e7e2a9bee57724dd4fc31614aa9adf952cd59670eda8b` |
| [modules/sol003_outfit/1/model.bbmodel](modules/sol003_outfit/1/model.bbmodel) | `dfc998c1b09764ffdc553682200d5061f27207048862fcad23362dd392081b97` |
| [modules/sol003_outfit/1/module.json](modules/sol003_outfit/1/module.json) | `8adbd02bcf31a368536a4eaafdabf4d50af8314203efe7ecce2adc9aa0a22b6f` |
| [modules/sol003_shoes/1/albedo.png](modules/sol003_shoes/1/albedo.png) | `057028ba5ba382454c9e7e2a9bee57724dd4fc31614aa9adf952cd59670eda8b` |
| [modules/sol003_shoes/1/model.bbmodel](modules/sol003_shoes/1/model.bbmodel) | `e81c42efa354a543b75ef4c2a780ede02b47a54709f2f31cb194c3d24880967c` |
| [modules/sol003_shoes/1/module.json](modules/sol003_shoes/1/module.json) | `067d1513a86c5a39e12763bf4d34a37f1f5e10bfa9aaa86d4161c9901e963ecf` |
