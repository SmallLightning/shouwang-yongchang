# 商贩 · R1 拟合骨架

在仓库外复制 [R1 技术候选](../../../standards/ASSET-BASE-001-R1/README.md) ff9f24448f8e667666e39ee1445dc80d47713c8c。将本目录的 core.json 和 humanoid_base.bbmodel 放到工作副本的 templates/，保留 R1 的 regions.json 和 hero-extensions.json。把本资产 modules/ 放到该副本，保持 ID 与版本目录。

在工作副本的 tools/build.py 中，将体型配对断言中的 yc-core-1 和 yc-boy-1 分别改为 yc-core-fit-007-r01 和 yc-npc-007-r01。其余装配与覆盖判断沿用上游。随后运行以下命令。

```powershell
python tools/lint.py
python tools/build.py --name Merchant_R1 --modules npc007_head@1 npc007_hair@1 npc007_body@1 npc007_outfit@1 npc007_shoes@1 npc007_belt@1 npc007_prop@1
```

重装计算覆盖和图集。发布版动作保存在[同版 BBMODEL](../3D-NPC-007_v01.bbmodel)。以本版动作替换工作副本中的缺省诊断动作后，使用 R1 导出，闭合不透明单面材质与内嵌最近邻图集以[交付 GLB](../3D-NPC-007_v01.glb)为准。
