# 3D-WPN-006 · 满载箭囊动态佩戴试景 v01

2026-12-04 · TEAM-ASSET-001-B · 本地工作稿。按[箭囊任务](../../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-wpn-006)，将[满载排布 v02](../full-quiver-check-v02/REPORT.md)的囊体、原背带和五支箭装到 [SOL-001 弓箭手](../../3D-SOL-001_v01/REPORT.md) 的试景。沿用[外置节点随动](../../3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/REPORT.md)的 Chest 轨迹。本次穿戴件保留全部七个根网格。

原挂位的囊体及五箭未检出人体相交。旧布带会进入胸、脊及髋部，并在步行循环起止接触右前臂。保留原角度、比例和各件几何，仅将试景 Chest 局部 Z 从 0.230 调为 0.250，向背后移动 0.020 个场景单位。转身侧视中背带仍在躯干近侧。离线 Idle 0.5 秒背带抽样点到躯干表面的最小距离约为 0.00183 个场景单位。

| 检查 | 结果 |
| --- | --- |
| Dora 1.10.2.17 | [七个实拍姿势](DORA_WEAR_COMPARISON.png)覆盖待机、起步、行走、抬臂、屈臂、转头和同相位转身 75°。21 个外置节点控制点的最大世界坐标误差为 0.00000006 个场景单位。 |
| 独立几何复核 | Idle、Walk、RaiseHand、CrossArms、TurnHead 各取 5 点，共 25 个离线相位。另用 Dora 实际记录的七个相位复验。全部取样中囊体、背带、五支箭均未检出与角色相交。 |
| 实际源与记录 | [输入和试景局部变换](INPUTS.json) · [独立外置 GLB](wear-quiver.glb) · [引擎运行记录](RUNTIME.json) · [运行日志](engine.txt) · [SHA-256](SHA256.txt)。 |

本次覆盖候选角色的离散视觉和几何取样。正式挂点、全步态连续碰撞、抽箭和正式角色替换仍待游戏线验收。

复跑使用[输入生成脚本](build-quiver-wear.py)，将本仓库的 `asset_records/models` 及一个新输出目录作为参数。将生成的 GLB 和 Lua 轨迹置入隔离 Dora 实例的 `SmokeAssets/quiver-wear-motion-v01/`，把弓箭手装配 GLB 复制为 `actor.glb`，然后运行[试景 Lua](quiver-wear.lua)。
