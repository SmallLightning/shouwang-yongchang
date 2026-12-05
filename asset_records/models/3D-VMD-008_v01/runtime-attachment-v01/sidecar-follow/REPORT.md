# 3D-VMD-008 · 外置位置跟随试景

2026-12-03，Dora SSR 1.10.2.17 Windows OpenGL。以 B 包的 [3D-SOL-001 R1 弓箭手装配稿](../../../3D-SOL-001_v01/assembly/character.glb) 检查外置件的位置能否随右手移动并独立卸下。

离线从原 GLB 动画通道按 120 Hz 计算 `HandR` 局部点 `(0,-0.14,-0.055)` 经父链变换后的模型空间位置。该点是试景标记。Dora 按 `Model3D.elapsed` 插值，将位置转到普通场景树中的红色外置件。红色向世界左侧额外移 0.20 个场景单位，让它与紫色对照分开可见。紫色对照是同一 R1 GLB 的诊断副本新增的一个 100% 权重绑在 `HandR` 上的网格。两者在不同链路下呈现同一参考点的位移。原 R1 装配文件与现有动画保持原样。

实测使用 Walk 的四个相位。红色和紫色标记均随右手位置上下移动。每帧两标记的垂直像素中心相差至多 0.16 像素，水平间距与按设定偏移计算的投影值相差至多 0.11 像素。最后一次拍摄保持同一 Walk 时间，将红色件从场景树移除并检查父节点为空。后续截图中红色消失，紫色与角色姿态保持原样。

本试景验证单个角色、单个动作的位置随动与卸下。装备的完整旋转、动画切换或混合、双手约束、人物转向、碰撞和实际持用仍需按项目接口验证。轨迹必须和发布 GLB 及动作版本匹配。所用偏移只服务图像对照，正式握点、部件规格和游戏线入口仍待审定。

- [步行相位 1](FOLLOW_01.png) · [相位 2](FOLLOW_02.png) · [相位 3](FOLLOW_03.png) · [卸下前](FOLLOW_04.png) · [同相位卸下后](DETACHED.png)
- [运行证据和校验值](RUNTIME.json) · [引擎日志](sidecar-follow.engine.txt) · [导出脚本](build-follow-fixture.py) · [试景脚本](sidecar-follow.lua)

复跑时在 [B 包独立试景副本](../../../../../tasks/TEAM-ASSET-001/B/dora-preview-v01/REPORT.md#试景环境) 的 `SmokeAssets/attachment-probe-v01/follow-fixture` 放 [轨迹](hand_track.lua) 和 [诊断角色](archer-skinned-control.glb)，在上一级放 [红色标记](../hand_right.glb)。用本页试景脚本作副本 `Script/init.lua`，五张截图写回 `follow-fixture`。导出脚本输入原装配 GLB 和一个已有的空目录。
