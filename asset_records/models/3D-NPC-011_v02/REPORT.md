# 3D-NPC-011 · 男女老人不持杖 · v02

TEAM-ASSET-001-A，Issue #1。柯制作，泠朔技术复核，浮风最终验收。状态为**待复核**。仓库资产版本 v02 对应本地动作修订 v03。

[v01 装配、获批参考、独立模块与来源](../3D-NPC-011_v01/REPORT.md)。沿用两套 v01 老人体型及慢走，补入独立 BendKnee。

最终模型保留 27 关节，GLB 为单网格、单图元、单材质，贴图内嵌且与 BBMODEL 逐像素一致。源文件脚底为 Y=0，+Y 向上，正面朝 −Z。Dora 试景沿用原 1H 标尺，视觉节点旋转 180° 对齐 +Z。正式路径、碰撞、挂点和任务触发由游戏线确认。

| 样件 | 编辑源 | 运行候选 | Blockbench | 同哈希 Dora 回放 |
|---|---|---|---|---|
| 男老人不持杖 | [BBMODEL](variants/elder_man/model.bbmodel) | [GLB](variants/elder_man/character.glb) | [屈膝](variants/elder_man/BEND_KNEE.png) · [站姿](variants/elder_man/STAND.png) | [v03 GLB](../3D-NPC-003_v02/evidence/dora-motion/02-bend-knee/scene/models/011m.glb) |
| 女老人不持杖 | [BBMODEL](variants/elder_woman/model.bbmodel) | [GLB](variants/elder_woman/character.glb) | [屈膝](variants/elder_woman/BEND_KNEE.png) · [站姿](variants/elder_woman/STAND.png) | [v03 GLB](../3D-NPC-003_v02/evidence/dora-motion/02-bend-knee/scene/models/011f.glb) |

[Dora 四轮实机视频与复验索引](../3D-NPC-003_v02/evidence/dora-motion/REPORT.md) · [最终模型结构及哈希](../3D-NPC-003_v02/evidence/dora-motion/FINAL_MODELS_QA.json) · [本版 SHA-256](SHA256SUMS.txt)
