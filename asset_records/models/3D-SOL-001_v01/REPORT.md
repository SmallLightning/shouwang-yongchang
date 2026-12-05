# 3D-SOL-001 弓箭手建模工作稿

2026-12-02 · v01 · TEAM-ASSET-001-B。按用户指令以当前候选图先制作工作稿。团队审图、角色模块接入和 Dora 实机验收单独记录。

## 造型依据

- [总览 v02](REFERENCE_MAIN_DRAFT_v02.png) 用于正侧背比例、低束发、短袖肘线与左肩至右腰的背挂。
- [头脸 v01](REFERENCE_DETAIL_HEAD_HAIR_DRAFT_v01.png)、[衣装 v01](REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png) 和[配饰 v01](REFERENCE_DETAIL_ACCESSORIES_DRAFT_v01.png) 用于发梢、交领、护腕、分摆和窄纹鞋。
- [持具 v02](REFERENCE_DETAIL_WEAPON_DRAFT_v02.png) 用于读图时区分手边道具和背部挂件。本工作稿采用空手站姿，装配中把箭囊、挂带和角色衣装分组。
- 以 [ASSET-BASE-001-R1 核心骨架](../../standards/ASSET-BASE-001-R1/README.md) 为编辑起点。+Y 向上，源正面 −Z，脚底 Y=0。母版的 27 个骨名、UUID、枢轴与父子关系经保存后回读一致。W×H×D、碰撞、正式挂点、运行朝向与路径均待游戏线确认。

## Blockbench 与导出检查

| 检查 | 实际结果 |
| --- | --- |
| 编辑源 | Generic 模型，129 个立方体、25 个角色部件组，774 个面已映射至 256×256 临时配色。Blockbench 校验返回 0 错误、0 警告。 |
| 静态轮廓 | [四视图实拍](previews/3D-SOL-001_PREVIEW_DRAFT_v01.png)。修正鞋口间隙及五组同向共面；重新审计后，静止姿态未发现同向共面重叠。 |
| R1 动作抽查 | [抬臂](previews/3D-SOL-001_RaiseHand_DRAFT_v01.png)、[步行](previews/3D-SOL-001_Walk_DRAFT_v01.png)、[交叉手](previews/3D-SOL-001_CrossArms_DRAFT_v01.png)、[深屈膝](previews/3D-SOL-001_DeepBend_DRAFT_v01.png)，各取 0.5 秒关键帧。下摆和大腿在深屈膝时接近，仍需连续动作与装备避让检查。 |
| GLB 草案 | Blockbench 导出后由仓库 R1 脚本打包，回读通过。27 骨、3,096 顶点、一个蒙皮网格及图元、7 段母版动画、一张内嵌 PNG。单文件结构与绑姿/刚性权重验证通过，Dora 独立试景通过，见下节。 |

工作稿中的色块用于材质区分。R1 模块与装配记录见下节。自由第三人称、战役观察镜头和正式装备接口仍待验收。

## 独立预审

正、侧、背和斜俯可读出低束发、短袖、交领与左肩至右腰的背挂。结论为可继续使用的灰模工作稿。下一版优先调整偏方的头壳边角，以及偏窄直的裤腿和鞋形，再细化袖口、下摆和箭囊入口。四个动作截图只覆盖取样时刻，正式挂点、连续动作穿插和足底锁定仍需验证。

## Dora 独立试景

Dora SSR 1.10.2.17 实际加载本版 [3D-SOL-001_gray_DRAFT_v01.glb](3D-SOL-001_gray_DRAFT_v01.glb)，并播放 Idle 与 Walk。试景内静止底部 Y 约为零。检查绑定、正式碰撞和运行集成仍按游戏线与团队验收。

[实机图、运行值与输入哈希](../../../tasks/TEAM-ASSET-001/B/dora-preview-v01/REPORT.md)


## R1 模块与装配工作稿

[头脸](modules/sol001_head/1/module.json)、[低束发](modules/sol001_lowtie/1/module.json)、[衣装](modules/sol001_outfit/1/module.json)和[鞋靴](modules/sol001_shoes/1/module.json)均有同版三件套，通过 R1 lint。[装配记录](assembly/packing.json)显示替换 14 个区域、保留标准颈和双手的 5 个区域。[装配源](assembly/model.bbmodel)含 107 个方块、256×512 图集，Blockbench 校验 0 错误、0 警告。与箭囊相连的占位几何留在独立工作稿，本装配版以空手空背交角色基础件。

[站姿](assembly/R1_REST_DRAFT_v01.png) · [步行](assembly/R1_WALK_DRAFT_v01.png) · [深屈膝](assembly/R1_DEEP_DRAFT_v01.png) · [抬臂](assembly/R1_RAISE_DRAFT_v01.png) · [交叉手](assembly/R1_CROSS_DRAFT_v01.png)。动作实拍均为 0.5 秒取样。站姿可见标准颈、手与自制皮肤色的过渡差，肩口和步态接缝随后在正式角色配置中复看。

[装配 GLB](assembly/character.glb)经 R1 回读检查为 27 骨、2,568 顶点，并保留七段标准动作。Dora SSR 1.10.2.17 另行实际加载该版，Idle 与 Walk 均返回 1.0 秒，试景高度 1.0346880，静止脚底 Y=0。[Dora 正面](assembly/DORA_R1_FRONT.png) · [背面](assembly/DORA_R1_REAR.png) · [步行](assembly/DORA_R1_WALK.png) · [脚本](assembly/dora-archer-r1.lua) · [装配和模块 SHA-256](assembly/SHA256.txt)。
## 文件校验

| 文件 | SHA-256 |
| --- | --- |
| [3D-SOL-001_gray_DRAFT_v01.bbmodel](3D-SOL-001_gray_DRAFT_v01.bbmodel) | `2e2c66526e3a9bf39936c4d1bc6908139ffb1d1891c96a8b0e67a17016f334d7` |
| [3D-SOL-001_gray_DRAFT_v01.glb](3D-SOL-001_gray_DRAFT_v01.glb) | `d59231b0aa21808f047acc4eba50cfb6638061f4245dfbd6d04f4a89efc1dc4c` |
| [3D-SOL-001_palette_DRAFT_v01.png](3D-SOL-001_palette_DRAFT_v01.png) | `b32a08b28b5d105b9e401fc93ffa359028867eb7af41d9aaf49fff707eb72c9e` |
| [3D-SOL-001_CrossArms_DRAFT_v01.png](previews/3D-SOL-001_CrossArms_DRAFT_v01.png) | `abab65c19e6b67abd80f56e90cc35cc67ccc8bdbb1599fad318694063bd13d40` |
| [3D-SOL-001_DeepBend_DRAFT_v01.png](previews/3D-SOL-001_DeepBend_DRAFT_v01.png) | `8a4a778491396ea35dc083f108099bee4fc71f14076e2d5bfc4b7cd336fbf135` |
| [3D-SOL-001_PREVIEW_DRAFT_v01.png](previews/3D-SOL-001_PREVIEW_DRAFT_v01.png) | `626af23d4ea318f3f04a92f8dbaa61c8f3059b8413146985cf135b815169251a` |
| [3D-SOL-001_RaiseHand_DRAFT_v01.png](previews/3D-SOL-001_RaiseHand_DRAFT_v01.png) | `f61b32642ec29e31a1088bb226505c5f0557f2298f4d310e633c4ff6ff2688d8` |
| [3D-SOL-001_Walk_DRAFT_v01.png](previews/3D-SOL-001_Walk_DRAFT_v01.png) | `35a6a85fede1fea4029d86cfe9457f971c3b04238afc77498058a657ea776375` |

