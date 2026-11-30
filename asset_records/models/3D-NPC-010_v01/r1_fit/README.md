# 3D-NPC-010 · R1 拟合骨架与复装

在仓库外复制 [R1 技术候选](../../../standards/ASSET-BASE-001-R1/README.md) ff9f24448f8e667666e39ee1445dc80d47713c8c。将本目录的 core.json 和 humanoid_base.bbmodel 放到副本的 templates/，保留原 regions.json 与 hero-extensions.json。复制本资产 modules/，保持模块 ID 与版本目录。

在工作副本的 tools/build.py 中将体型配对断言里的 yc-core-1 和 yc-boy-1 分别改为 yc-core-fit-010-r01 和 yc-npc-010-r01。

```powershell
python tools/lint.py
python tools/build.py --name NPC010_R1 --modules npc010_body@1 npc010_head@1 npc010_hair@1 npc010_outfit@1 npc010_shoes@1 npc010_belt@1
```

复装可重建绑定、图集和覆盖记录。发布版动作保存在[同版 BBMODEL](../3D-NPC-010_v01.bbmodel) 的 animations 中。复装后的模型使用同一组骨架 UUID，可从交付 BBMODEL 复制完整 animations 字段再按 R1 流程导出。闭合不透明单面与内嵌近邻图集以[交付 GLB](../3D-NPC-010_v01.glb)为准。
