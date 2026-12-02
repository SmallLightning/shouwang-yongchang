# 三份长衣模块复装

| 样件 | 模块选版 | 内覆片净空 BB | 左外摆净空 BB | 本地验收文件 |
|---|---|---:|---:|---|
| 王叔杲 | npc003_outfit@2 | 0.0124 | 0.0127 | [新版衣装](../../../../../asset_records/models/3D-NPC-003_v03/variants/uncle/modules/npc003_outfit/2/module.json) · [装配 BBMODEL](../../../../../asset_records/models/3D-NPC-003_v03/variants/uncle/model.bbmodel) · [新导出 GLB](../../../../../asset_records/models/3D-NPC-003_v03/variants/uncle/character.glb) · [Blockbench](../../../../../asset_records/models/3D-NPC-003_v03/variants/uncle/Blockbench.png) |
| 王叔果卷图 | 3dnpc004_main_outfit@2 | 0.0130 | 0.0127 | [新版衣装](../../../../../asset_records/models/3D-NPC-004_v02/variants/rolled_map/modules/3dnpc004_main_outfit/2/module.json) · [装配 BBMODEL](../../../../../asset_records/models/3D-NPC-004_v02/variants/rolled_map/model.bbmodel) · [新导出 GLB](../../../../../asset_records/models/3D-NPC-004_v02/variants/rolled_map/character.glb) · [Blockbench](../../../../../asset_records/models/3D-NPC-004_v02/variants/rolled_map/Blockbench.png) |
| 王叔果展图 | 3dnpc004_spread_map_outfit@2 | 0.0130 | 0.0127 | [新版衣装](../../../../../asset_records/models/3D-NPC-004_v02/variants/spread_map/modules/3dnpc004_spread_map_outfit/2/module.json) · [装配 BBMODEL](../../../../../asset_records/models/3D-NPC-004_v02/variants/spread_map/model.bbmodel) · [新导出 GLB](../../../../../asset_records/models/3D-NPC-004_v02/variants/spread_map/character.glb) · [Blockbench](../../../../../asset_records/models/3D-NPC-004_v02/variants/spread_map/Blockbench.png) |

原 R1 的 lint 和 build 使用只含可见面的临时投影。可编辑源保留 Blockbench 的禁用面字段。每件的 R1 离线复装目录含各自的拟合骨架、既有模块和所用脚本。用安装了 NumPy 和 Pillow 的 Python 运行随包的离线复装脚本，参数依次为样件编号 003、004 或 004map，以及一个新输出目录。脚本产出可编辑 BBMODEL、图集和覆盖清单。

三份新导出的几何、材质和蒙皮均与 v05 一致。原有动作的时间和值缓冲按骨名装回新导出，两脚在 201 个时刻完全一致。内覆片和左外摆净空按重导 GLB 的姿态重新计算。站姿已有的隐藏搭接在抽样中没有加深。

[v05 对照定帧](../实机对照/01_长衣复装.png) · [Dora 实拍](../实机对照/01_长衣复装.mp4) · [重建脚本](离线复装.py) · [净空重算](净空复验.json) · [Blockbench 与 GLB 校验](BLOCKBENCH_QA.json)
