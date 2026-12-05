# 3D-VMD-008 · 长枪与盾牌第三人称试装

2026-12-04 · TEAM-ASSET-001-B · 试景工作稿。按[制作任务](../../../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-vmd-008)，沿用[弓、箭囊和刀鞘外置随动验证](../equipment-follow/REPORT.md)，补齐两种本地装备候选。

| 试装 | 来源和检查 |
| --- | --- |
| 长枪兵右手 | [SOL-002](../../../3D-SOL-002_v01/REPORT.md) 与 [WPN-003](../../../3D-WPN-003_v01/REPORT.md) 原候选。沿用枪杆和两端网格，以候选单手在原枪杆上定位。根据三角形相交复核从初稿调方向，保留握点与源几何。 |
| 刀盾兵左手 | [SOL-003](../../../3D-SOL-003_v01/REPORT.md) 与 [WPN-007](../../../3D-WPN-007_v01/REPORT.md) 原候选。保留盾面、边框、背带和横握柄，以横握柄中点定位。使用微调过的侧向角度，保留握点与源几何。 |

[长枪的输入与局部变换](inputs/spear/INPUTS.json) · [盾牌的输入与局部变换](inputs/shield/INPUTS.json)

## Dora 实拍

Dora 1.10.2.17 对两组分别取了待机、步行前斜视、侧面、高位，以及转向后的装备、卸下、装回。36 个装备控制点的最大世界坐标误差为 **0.00000025** 场景单位，装备最低点均高于试景底面。

同一走步时刻、相机和角色姿态下，卸下长枪使 9,488 个像素变化，卸下盾牌使 25,956 个像素变化。两组装回后的画面均与装备原帧逐像素一致。

- 长枪兵 · [七张实拍对照](SPEAR_COMPARISON.png) · [转向](SPEAR_TURN.png) · [卸下](SPEAR_UNMOUNT.png) · [装回](SPEAR_REMOUNT.png)
- 刀盾兵 · [七张实拍对照](SHIELD_COMPARISON.png) · [转向](SHIELD_TURN.png) · [卸下](SHIELD_UNMOUNT.png) · [装回](SHIELD_REMOUNT.png)
- [运行记录](RUNTIME.json) · [Dora 日志](spear-shield.engine.txt) · [SHA-256](SHA256.txt)

## 独立几何复核

首版的枪杆与右腿、盾缘与左大腿有相交。调整朝向后，对两组最终输入各以 41 个均匀时刻检查 Idle 和 Walk 的蒙皮三角面。最终各 5 个 Dora 装配取样也复核了蒙皮三角面。各组在握持手仍有接触，排除对应握持手后均未检出其余表面的相交。已记录的几何结论适用于离散取样。正式连续碰撞、双手持枪、盾上举、刀盾同时持用和正式游戏换装行为仍待确认。

## 复跑

运行[生成脚本](build-spear-shield-follow.py)，输入本仓库的 `asset_records/models` 和一个新目录。将输出中的 `spear`、`shield` 两个子目录放入隔离 Dora 实例的 `SmokeAssets/attachment-probe-v01/spear-shield-follow/`。分别复制 SOL-002、SOL-003 装配体的 `character.glb` 到各子目录并命名为 `actor.glb`，以[试景 Lua](spear-shield-follow.lua)作为该实例入口。
