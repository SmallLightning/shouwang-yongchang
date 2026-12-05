# 3D-VMD-008 · Dora 第三人称实体装备随动

2026-12-04 · TEAM-ASSET-001-B · 试景工作稿。依据 [VMD-008 制作任务](../../../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-vmd-008)和 [D046 镜头方向](../../../../../docs/CAMERA_DIRECTION_AND_CINEMATIC_GUIDE.md)，将[朝向诊断](../axis-follow/REPORT.md)扩展到项目现有可见装备。

| 挂位 | 本次输入和检查 |
| --- | --- |
| 左手 · HandL | [WPN-004 弓](../../../3D-WPN-004_v01/REPORT.md)。保留原弓身、握段和视觉弦。用握段几何中点作试景原点，取样待机与走步时的手部随动。 |
| 背部 · Chest | [WPN-006 箭囊](../../../3D-WPN-006_v01/REPORT.md)。沿用角色已有布带，加载囊体和可见箭尾。Chest 在这版 Walk 未含独立动画通道，背挂取证包括 Idle 和整角色转向。 |
| 右腰 · Hips | [WPN-002 刀鞘](../../../3D-WPN-002_v01/REPORT.md)。从并排展示版按网格组取刀鞘，以鞘口归零。这版 Hips 在 Idle 和 Walk 均无独立动画通道，取证覆盖整角色转向和平移。 |

角色使用 [SOL-001 弓箭手未改动的 R1 装配](../../../3D-SOL-001_v01/REPORT.md)。三件的局部原点、试用偏移、折算比例、源文件哈希与动画通道数量见 [INPUTS.json](INPUTS.json)。弓箭手同时佩鞘用于覆盖三个测试挂位，正式装备组合由游戏线确认。

## 实测

Dora 1.10.2.17 播放 Idle 和 Walk，读取从原 GLB 以 120 Hz 采样的挂位姿态。装备是可从场景树取下的外置节点。测试分别对每件装备的三个局部控制点读回世界坐标，与沿同一 GLB 骨骼链逐级计算的参考值比较。

测得 54 个控制点，最大运行变换误差为 0.00000009 场景单位。角色转向 45° 并平移后，在同一 Walk 时刻比较装备、卸下和装回。卸下前后有 28,064 个像素变化，装回与原装备帧逐像素一致。

- [七张实拍合图](DORA_EQUIPMENT_COMPARISON.png) · [待机背面](REST_REAR.png) · [步行前斜视](WALK_FRONT.png) · [步行侧面](WALK_SIDE.png) · [步行高位](WALK_HIGH.png)
- [转向后装备](TURN_EQUIPPED.png) · [同姿卸下](TURN_REMOVED.png) · [同姿装回](TURN_REEQUIPPED.png)
- [运行记录](RUNTIME.json) · [Dora 日志](dora-equipment.engine.txt) · [SHA-256](SHA256.txt)

上一版弓体在取样中与左臂及躯干存在非握持相交。本版保留原弓几何、握段原点、左手偏移和缩放，将局部旋转按 Y、X、Z 调为 12°、−45°、0°。独立几何复核对 Idle 和 Walk 各取 41 个均匀相位，左手握持接触保留，弓体与其余表面未检出三角形相交。复算新版 5 个 Dora 装配时刻得到相同结论，箭囊和刀鞘也未检出与身体相交。Dora 六个装备观测中，弓的最低点约为 0.150 个场景单位。

本页检查覆盖单个候选角色、录制姿态和外置节点方案。刀鞘正式挂带、连续运动碰撞和正式挂点仍待确认。[长枪和盾牌试装](../spear-shield-follow/REPORT.md)另有记录，Dora 原生挂接入口的限制见[原探针](../REPORT.md)。

## 复跑

用[生成脚本](build-equipment-follow.py)读取本仓库 `asset_records/models` 并生成到一个新目录。将生成的弓、箭囊、刀鞘 GLB 及轨迹文件放入隔离 Dora 的 `SmokeAssets/attachment-probe-v01/equipment-follow/`，把原弓箭手 GLB 复制为 `actor.glb`。运行[试景脚本](equipment-follow.lua)后，截图写回试景目录。
