# 3D-SHR-003 · R1 复装

在仓库外复制 [R1 工具与模板](../../../standards/ASSET-BASE-001-R1/README.md)。保留原 yc-core-1 骨架和 regions.json。
把本资产的六个模块文件夹和 [NPC-009 v08 的原模块](../../3D-NPC-009_v08/modules/) 中的头、发、衣、鞋和腰带对应版本放入副本的 modules 文件夹。
按以下选版执行。

```powershell
python tools/lint.py
python tools/build.py --name SHR003Relaxed --modules npc009_body_shr003_socket@1 npc009_head@4 npc009_hair@2 npc009_outfit@2 npc009_shoes@2 npc009_belt@2 shr003_relaxed_hand@1
python tools/build.py --name SHR003RodBare --modules npc009_body_shr003_socket@1 npc009_head@4 npc009_hair@2 npc009_outfit@2 npc009_shoes@2 npc009_belt@2 shr003_rod_hand@1
python tools/build.py --name SHR003Rod --modules npc009_body_shr003_socket@1 npc009_head@4 npc009_hair@2 npc009_outfit@2 npc009_shoes@2 npc009_belt@2 shr003_rod_hand@1 shr003_rod_prop@1
python tools/build.py --name SHR003TrayBare --modules npc009_body_shr003_socket@1 npc009_head@4 npc009_hair@2 npc009_outfit@2 npc009_shoes@2 npc009_belt@2 shr003_tray_hand@1
python tools/build.py --name SHR003Tray --modules npc009_body_shr003_socket@1 npc009_head@4 npc009_hair@2 npc009_outfit@2 npc009_shoes@2 npc009_belt@2 shr003_tray_hand@1 shr003_tray_prop@1
```

复装后，从对应的[验收装配源](../assembled/)恢复 animations 字段。按原 R1 的 export.py 导出后，将 glTF 材质显式设为 OPAQUE 和单面。验收 GLB 已内嵌贴图和动作。
正式运行 hand 槽和挂点由项目线复核。
