# 独立头型模块

每条记录链接至一个 head 槽的模块清单。同目录可直接取 `model.bbmodel` 和 `albedo.png`。复用件保留母体原 ID 和版本，成人脸型候选各用自己的 ID。同一母体每次装配选择一件 head 槽模块，并沿用其余五个原配槽。

| 母体 | 骨架 / 体型 | 原配模块 | 方脸 | 椭圆脸 | 圆脸 |
|---|---|---|---|---|---|
| 成人男 | `yc-core-1` / `yc-boy-1` | [npc009_head@4](npc009_head/4/module.json) | [npc009_head_square@1](npc009_head_square/1/module.json) | [npc009_head_oval@1](npc009_head_oval/1/module.json) | [npc009_head_round@1](npc009_head_round/1/module.json) |
| 成人女 | `yc-core-fit-010-r01` / `yc-npc-010-r01` | [npc010_head@1](npc010_head/1/module.json) | [npc010_head_square@1](npc010_head_square/1/module.json) | [npc010_head_oval@1](npc010_head_oval/1/module.json) | [npc010_head_round@1](npc010_head_round/1/module.json) |
| 老人男 | `yc-core-fit-011m-r01` / `yc-npc-011m-r01` | [npc011m_head@1](npc011m_head/1/module.json) | — | — | — |
| 老人女 | `yc-core-fit-011f-r01` / `yc-npc-011f-r01` | [npc011f_head@1](npc011f_head/1/module.json) | — | — | — |

装配时从母体的 `packing.json` 取六个显式版本，将原 head ID 替换成此表所需项。成人男用 R1 核心模板，成人女和两套老人分别沿用母体的 `r1_fit` 模板与对应骨架、体型 ID。原配发型、身体、衣装、鞋和腰带沿用母体版本。

几何验收 JSON 的 `mounted/` 字段记录当时的单体装配路径。独立头型按本表重装即可得到同一组审阅几何。六款同屏可编辑场景随动态验收提供。[动态试景](../evidence/motion/REPORT.md)

[成人男原配](../../3D-NPC-009_v08/REPORT.md) · [成人女原配与拟合](../../3D-NPC-010_v01/REPORT.md) · [男女老人原配与拟合](../../3D-NPC-011_v01/REPORT.md) · [逐模块 R1 验证](../evidence/R1_CHECKS.json)
