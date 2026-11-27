# 王叔杲 · R1 拟合骨架与复装

在仓库外复制 [R1 技术候选](../../../standards/ASSET-BASE-001-R1/README.md) ff9f24448f8e667666e39ee1445dc80d47713c8c。将本目录 core.json 与 humanoid_base.bbmodel 放进工作副本 templates/，保留 R1 的稳定 regions.json 和 hero-extensions.json。把本资产的 modules/ 放到该副本，保持模块 ID 及版本目录。

在工作副本的 tools/build.py 里，把体型配对断言中的 yc-core-1 与 yc-boy-1 分别换成 yc-core-fit-003-r01 与 yc-npc-003-r01。其余装配、覆盖及校验规则沿用上游。随后运行以下命令。

```powershell
python tools/lint.py
python tools/build.py --name WangShugao_R1 --modules npc003_body@1 npc003_outfit@1 npc003_shoes@1 npc003_head@1 npc003_hair@1 npc003_belt@1 npc003_prop@1
```

复装重新计算覆盖和图集。交付版中的 5 段动作保存在[同版 BBMODEL](../3D-NPC-003_v01.bbmodel)。将已审动作保留在源内后再导出。闭合不透明单面材质与内嵌最近邻图集以[交付 GLB](../3D-NPC-003_v01.glb)为准。
