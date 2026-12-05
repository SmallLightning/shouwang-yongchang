# 3D-VMD-008 · Dora R1 挂接试验 v01

2026-12-03，Dora SSR 1.10.2.17 Windows OpenGL，项目 B 包装配候选。试验检验公开 API 能否让外部节点随已导入角色的骨骼运动。选用 R1 的手、胸、髋和脚节点作为探测对象。正式挂点、持具偏移和卸装行为由游戏线确定。

| 试验 | 实测结果 |
| --- | --- |
| 导入节点识别和挂接返回 | 弓箭手、长枪兵、刀盾兵、基础敌方近战兵的 `HandL`、`HandR`、`Chest`、`Hips`、`FootL`、`FootR` 均由 `hasNode` 和 `attachToNode` 返回 true。四个 `character` 网格节点也返回 true。四个不存在节点对照均为 false。 |
| 播放期间的坐标 | 每件按 Idle、Walk 各取六次实际动画时间。336 条 `convertToWorldSpace` 的探针原点均为 `(0,0,0)`。这一通道未提供随角色移动的世界坐标。 |
| 弓箭手可见标记复核 | 角色实际播放 Walk，记录 4 个正侧相位。手、胸、髋的 4 个彩色标记共用局部偏移 `(0,0,-0.14)`，读回原点一直为该数值。场景树上的绿色对照读回其设定世界位置 `(-0.82,1.12,0.22)`。画面上绿色对照可见，脚边可见黄色标记，四个挂接探针的坐标读回相同，手、胸和髋的预期位置没有出现跟随标记。 |

本次未验证装备能够随骨骼跟随。API 的成功返回可以用来检查候选节点存在，挂载验收还要以实际装备持续跟随手、背或腰为准。进一步验证需要游戏线确认可用挂接入口与正式偏移，再用已批准的装备测正侧背顶、步行和卸装。上述结果限于本版 Windows OpenGL 导入器、列明的四个 GLB、调用写法和两个动作。

- [正面 A](FRONT_A.png) · [正面 B](FRONT_B.png) · [侧面 A](SIDE_A.png) · [侧面 B](SIDE_B.png)
- [数值探针脚本](attachment-probe.lua) · [可见标记脚本](attachment-visual.lua) · [数值运行日志](attachment-probe.log) · [可见标记运行日志](attachment-visual.log) · [输入和取样摘要](RUNTIME.json)
- [任务记录](../REPORT.md) · [正式任务卡](../../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-vmd-008)

复跑使用 [B 包独立试景环境](../../../../tasks/TEAM-ASSET-001/B/dora-preview-v01/REPORT.md#试景环境)。将四个输入 GLB 按 `RUNTIME.json` 中的资产 ID 命名，连同本目录的五个诊断 GLB 放进副本的 `SmokeAssets/attachment-probe-v01`。选一个 Lua 脚本作为副本 `Script/init.lua`。可见标记脚本在输入目录写出四张截图。

[普通动画节点对照](rigid-control/REPORT.md)在无骨架 GLB 上复现了外部件留在原位，同时该 GLB 的预置子节点正常随动。

[外置位置跟随试景](sidecar-follow/REPORT.md)用原动画轨迹驱动场景中的独立件，已验证弓箭手 Walk 四相位右手位置跟随与同相位卸下。

[外置件轴向与转向试景](axis-follow/REPORT.md)加入四元数，验证了同一弓箭手 Walk 相位在转向 45° 前后的外置件两端定位。

[手背腰实体装备随动](equipment-follow/REPORT.md)用弓、箭囊与刀鞘补验三个试景挂位，包括待机、步行、转向、同姿卸下与装回。

[长枪、盾牌实装随动试验](spear-shield-follow/REPORT.md)在各自兵种上验证实际装备、同姿卸装和离散几何间隙。

[v04 直行三兵种持具复验](equipped-walk-v04/REPORT.md)对 v03、v04 的试装结果取样联检，并在 Dora 对刀鞘原挂位、调整、卸下及装回做同姿复验。
