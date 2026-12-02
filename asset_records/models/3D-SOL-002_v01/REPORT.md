# 3D-SOL-002 长枪兵建模与装配工作稿

2026-12-02 · v01 · TEAM-ASSET-001-B。按用户指令以现有候选图先行建模。团队审图与游戏线接口仍分别记录。

## 本版造型

- 以[总览 v01](REFERENCE_MAIN_DRAFT_v01.png)定窄直轮廓和较平的背摆。衣装板里的中缝、背结与双垂片保留给负责人取舍。
- 用[头脸](REFERENCE_DETAIL_HEAD_HAIR_DRAFT_v01.png)、[衣装](REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png)和[配饰](REFERENCE_DETAIL_ACCESSORIES_DRAFT_v01.png)细化长脸淡须、短灰巾、深靛短襟、灰麻交领、褐腰封、左腰素袋与绑腿。站姿采用空手，WPN-003 持具形制和双手握点另验。
- 采用 R1 现有 27 骨候选，读回检查标准骨名、UUID、父子关系和原枢轴。编辑源 −Z 正面、+Y 朝上，脚底 Y=0。运行尺寸、正式朝向、碰撞、挂点与路径留 TBD。

## 已检查内容

| 检查 | 实际结果 |
| --- | --- |
| 独立 Blockbench 源 | 111 方块、22 个新部件组、256×256 临时配色。着色前审计并消除腰摆、袖口和小腿的 5 组同向共面，最终保存版静止审计为 0 组。修补步态侧视的腰下透空，Blockbench 验证返回 0 错误、0 警告。 |
| 独立实拍 | [四视图](previews/3D-SOL-002_PREVIEW_DRAFT_v01.png)、[抬臂](previews/3D-SOL-002_RaiseHand_DRAFT_v01.png)、[步行](previews/3D-SOL-002_Walk_DRAFT_v01.png)、[交叉手](previews/3D-SOL-002_CrossArms_DRAFT_v01.png)、[深屈膝](previews/3D-SOL-002_DeepBend_DRAFT_v01.png)。动作图均取 0.5 秒。 |
| 独立 GLB 草案 | 原生导出经 R1 打包后读回 27 骨、2,664 顶点、一个蒙皮网格、一张内嵌贴图与七段母版动作。 |
| R1 装配草案 | [装配结果](assembly/packing.json)显示四件自制模块成功与母版 body 合装，替换 14 个声明区域，保留标准颈与双手等 5 个区域。109 方块，256×512 图集。 |
| R1 出图和 GLB | Blockbench 打开装配源并验证通过。实拍含[静态](assembly/R1_REST_DRAFT_v01.png)、[步行](assembly/R1_WALK_DRAFT_v01.png)和[深屈膝](assembly/R1_DEEP_DRAFT_v01.png)。装配 GLB 回读为 27 骨、2,616 顶点、单蒙皮、单图元、七段母版动作、内嵌图集。 |

## R1 模块

| 模块 | 槽位 | 本版 |
| --- | --- | --- |
| [sol002_head](modules/sol002_head/1/module.json) | head | 1 · 长脸淡须 |
| [sol002_headwrap](modules/sol002_headwrap/1/module.json) | hair | 1 · 短灰巾和后结 |
| [sol002_outfit](modules/sol002_outfit/1/module.json) | outfit | 1 · 靛襟、裤腿、腰袋、护腕和绑腿 |
| [sol002_shoes](modules/sol002_shoes/1/module.json) | shoes | 1 · 灰布鞋 |

四个版本均通过仓库 R1 lint，包含可编辑模型、独立 albedo 和模块元数据。配色仍为工作稿，装配版复用的标准手与自制前臂存在肤色过渡差。独立预审确认工作稿可继续推进。复看装配静态和步行图，所示取样未见明显缺面、缺件或新增穿插。后续检查肩口明缝、淡须的近景读感与同装备动作。连续动作穿插、正式挂点和团队验收仍待完成，Dora 独立试景已通过。

## Dora 独立试景

Dora SSR 1.10.2.17 实际加载本版 [assembly/character.glb](assembly/character.glb)，并播放 Idle 与 Walk。试景内静止底部 Y 约为零。检查绑定、正式碰撞和运行集成仍按游戏线与团队验收。

[实机图、运行值与输入哈希](../../../tasks/TEAM-ASSET-001/B/dora-preview-v01/REPORT.md)

## 文件校验

| 文件 | SHA-256 |
| --- | --- |
| [3D-SOL-002_gray_DRAFT_v01.bbmodel](3D-SOL-002_gray_DRAFT_v01.bbmodel) | `dfadd2c8a9ac7dc32a6e6cfe1a189423c5fa6a74c779f41203233bf462eacb74` |
| [3D-SOL-002_gray_DRAFT_v01.glb](3D-SOL-002_gray_DRAFT_v01.glb) | `120a97d200eb4ec864875fc82017a7947b1a555ef51134538eb8d532df486eb0` |
| [3D-SOL-002_palette_DRAFT_v01.png](3D-SOL-002_palette_DRAFT_v01.png) | `952d045e6fe3973390d8cfcbc8ebb7f3024dbb66ebb63ec4169d948233062b48` |
| [previews/3D-SOL-002_CrossArms_DRAFT_v01.png](previews/3D-SOL-002_CrossArms_DRAFT_v01.png) | `0bde81ca23f8e21eb1d45dd30cd6e4e6a8ddf16ec66f20a1fe3543662cfd4e15` |
| [previews/3D-SOL-002_DeepBend_DRAFT_v01.png](previews/3D-SOL-002_DeepBend_DRAFT_v01.png) | `daca5830bd42b4bcf1cc05362525c2950615f65f6390515e4332fd43866c90d9` |
| [previews/3D-SOL-002_PREVIEW_DRAFT_v01.png](previews/3D-SOL-002_PREVIEW_DRAFT_v01.png) | `ef3fcbfd941a228eac6bf03c0293d63e28495727e7cf5d1699db60180bf0cd34` |
| [previews/3D-SOL-002_RaiseHand_DRAFT_v01.png](previews/3D-SOL-002_RaiseHand_DRAFT_v01.png) | `ce232f95994477a25d2be85b90804809f3bf8b6e30c89e05d5494117b9cc3ef0` |
| [previews/3D-SOL-002_Walk_DRAFT_v01.png](previews/3D-SOL-002_Walk_DRAFT_v01.png) | `ee818eb1e16749a7deabcc06d82c56faec8058ca124e5e12bcce4f8fc94be697` |
| [assembly/atlas.png](assembly/atlas.png) | `5ba207ffb86d4adac95742ce13b6c8ec263d5c2e9f455699260262e81122e553` |
| [assembly/character.glb](assembly/character.glb) | `10f8c487c39194b034620553673e596e10790225e6fe494266dd44ad4cf91af3` |
| [assembly/model.bbmodel](assembly/model.bbmodel) | `9f57b50ba4e319972abb4ede2a5e460889200b1f1eb2f073e0e7e1ca12e4806d` |
| [assembly/packing.json](assembly/packing.json) | `711d85be68ab6ceb47a0f07424147057880fd277650a52a10fb804f18c7c90f3` |
| [assembly/R1_DEEP_DRAFT_v01.png](assembly/R1_DEEP_DRAFT_v01.png) | `a658eb6ac831a1ff36caa64bbcaa17b6585c480e85f1816e72c27a393509248d` |
| [assembly/R1_REST_DRAFT_v01.png](assembly/R1_REST_DRAFT_v01.png) | `0213309c3ff8e2473b16b5749b18b7007702f48229f8901a1a8e1f20939a718c` |
| [assembly/R1_WALK_DRAFT_v01.png](assembly/R1_WALK_DRAFT_v01.png) | `19d4c065120a58f6758fe526aaa94a707dc50dd1500138ff0bcf82008f5f4096` |
| [modules/sol002_head/1/albedo.png](modules/sol002_head/1/albedo.png) | `3ebe0edfc15d38c7f80328ceab76b426daafd90eaed13f0424b602526acb3cbf` |
| [modules/sol002_head/1/model.bbmodel](modules/sol002_head/1/model.bbmodel) | `f03435d84a4549fcf38a5beaa4ab60243a22f8b14b5849466c5957f9e61c87fc` |
| [modules/sol002_head/1/module.json](modules/sol002_head/1/module.json) | `a5b9fa17fd79f775d519ca0736c9479316cb5fc251991cc6218e81a13fc096ac` |
| [modules/sol002_headwrap/1/albedo.png](modules/sol002_headwrap/1/albedo.png) | `3ebe0edfc15d38c7f80328ceab76b426daafd90eaed13f0424b602526acb3cbf` |
| [modules/sol002_headwrap/1/model.bbmodel](modules/sol002_headwrap/1/model.bbmodel) | `a7cbda3e68c5490b353043de7baf6eb2faf57b79fd4a711a7a7dc39bff07688c` |
| [modules/sol002_headwrap/1/module.json](modules/sol002_headwrap/1/module.json) | `d590f802c2a568a610497537b2287f4266e4847661554729e2e69d8afca2bd71` |
| [modules/sol002_outfit/1/albedo.png](modules/sol002_outfit/1/albedo.png) | `5d6f31ed6cf6da8d34fa677b8a7efdc8ae3bddd1fb58201e4b21866de23c4903` |
| [modules/sol002_outfit/1/model.bbmodel](modules/sol002_outfit/1/model.bbmodel) | `388dacda5ef22d1f105e55d3cbc0085e70034d64a37f9049ad15484f51853184` |
| [modules/sol002_outfit/1/module.json](modules/sol002_outfit/1/module.json) | `83ab7dd8a7e149cf92462e38dd4fcd6e60360f2a15fd147a9c7f282cb68e18ff` |
| [modules/sol002_shoes/1/albedo.png](modules/sol002_shoes/1/albedo.png) | `70f99a98c4f9f90288f3d1e3b76b51df9c7b7e55aa3fc766c5759d0ee9c2241b` |
| [modules/sol002_shoes/1/model.bbmodel](modules/sol002_shoes/1/model.bbmodel) | `89b9d2acffd18aa397985651309c7a005cc0544f028eec4afa90d83b60d4adc6` |
| [modules/sol002_shoes/1/module.json](modules/sol002_shoes/1/module.json) | `b8baead82ae4ea347623a40e9fa97415263bea292aeca0b98a8779f81e530bd7` |
