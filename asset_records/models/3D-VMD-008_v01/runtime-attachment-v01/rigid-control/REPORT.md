# 3D-VMD-008 · 普通动画节点对照

2026-12-03，Dora SSR 1.10.2.17 Windows OpenGL。用自建的无骨架 GLB 复查 [R1 角色挂接试验](../REPORT.md) 的结果是否只出现在角色骨骼上。蓝色是直接带位移动画的 `RigidAnimated` 网格。紫色是同一 GLB 中的预置子节点。红色是用 `attachToNode` 挂接的外部模型，绿色是直接放在场景树的对照。

`hasNode` 和 `attachToNode` 对普通动画节点均返回 true。四个实际动画相位中，蓝、紫同向移动并保持相对位置，红色和绿色的像素中心都保持原位。红色外部件的世界坐标读回一直为自身局部偏移 `(-0.27,0,0)`。绿色场景件读回正确的场景位置 `(-0.95,1.05,0)`。四帧中两点间最大位移为蓝色 239.234 像素、紫色 239.145 像素、红色和绿色均为 0 像素。

这个普通节点也复现了挂接调用成功、外部件却不随动的问题。下一轮应先由游戏线确认能驱动外部件的接入方式，再用批准装备验证持用和卸装。GLB 内置的父子关系在此试验可随动，可作为检查导出时的对照。外置装备的正式接入仍需要保留独立换装能力。

- [相位 1](RIGID_01.png) · [相位 2](RIGID_02.png) · [相位 3](RIGID_03.png) · [相位 4](RIGID_04.png)
- [对照 GLB](rigid-control.glb) · [生成脚本](build-rigid-control.py) · [Dora 试验入口](rigid-control.lua) · [运行日志](rigid-control.engine.txt) · [取样时间、像素位置和 SHA-256](RUNTIME.json)

复跑在 [B 包独立试景副本](../../../../../tasks/TEAM-ASSET-001/B/dora-preview-v01/REPORT.md#试景环境) 的 `SmokeAssets/attachment-probe-v01` 放入本页 GLB 和上一级的 [红色](../hand_right.glb)及[绿色](../control.glb) GLB，使用本页 Lua 作为 `Script/init.lua`。本次不需要项目角色资产。
