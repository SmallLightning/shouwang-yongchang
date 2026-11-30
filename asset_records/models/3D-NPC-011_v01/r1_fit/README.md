# 3D-NPC-011 · R1 拟合与复装

在仓库外复制 [团队 R1](../../../standards/ASSET-BASE-001-R1/README.md) ff9f24448f8e667666e39ee1445dc80d47713c8c，为两套体型分别准备副本。把对应体型目录的 core.json 和 humanoid_base.bbmodel 放入 templates/，沿用 regions.json 和 hero-extensions.json。按下列模块列表复制当前体型的 ID 与版本目录。

## 老人男

在工作副本 tools/build.py 的配对断言中，将 yc-core-1 和 yc-boy-1 改为 yc-core-fit-011m-r01 和 yc-npc-011m-r01。使用 [elder_man 模板](elder_man/core.json)。

```powershell
python tools/lint.py
python tools/build.py --name NPC011M_R1 --modules npc011m_body@1 npc011m_head@1 npc011m_hair@1 npc011m_outfit@1 npc011m_shoes@1 npc011m_belt@1
```

复装会重建几何、挂骨、覆盖和图集。以[交付源](../variants/elder_man/3D-NPC-011M_v01.bbmodel)的 animations 字段恢复已验收动作后再导出，同版 [GLB](../variants/elder_man/3D-NPC-011M_v01.glb) 采用不透明单面和近邻采样。

## 老人女

在工作副本 tools/build.py 的配对断言中，将 yc-core-1 和 yc-boy-1 改为 yc-core-fit-011f-r01 和 yc-npc-011f-r01。使用 [elder_woman 模板](elder_woman/core.json)。

```powershell
python tools/lint.py
python tools/build.py --name NPC011F_R1 --modules npc011f_body@1 npc011f_head@1 npc011f_hair@1 npc011f_outfit@1 npc011f_shoes@1 npc011f_belt@1
```

复装会重建几何、挂骨、覆盖和图集。以[交付源](../variants/elder_woman/3D-NPC-011F_v01.bbmodel)的 animations 字段恢复已验收动作后再导出，同版 [GLB](../variants/elder_woman/3D-NPC-011F_v01.glb) 采用不透明单面和近邻采样。
