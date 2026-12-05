# 3D-VMD-008 · 外置件轴向与转向试景

2026-12-03，Dora SSR 1.10.2.17 Windows OpenGL。用 [3D-SOL-001 R1 弓箭手](../../../3D-SOL-001_v01/assembly/character.glb) 的 Walk 验证 [外置位置跟随](../sidecar-follow/REPORT.md) 能否扩展到轴向和角色转向。

从原装配 GLB 按 120 Hz 采样 `HandR` 参考点的位置和四元数。Lua 用播放时间插值，把变换施加到普通场景树中的独立外置件。黄色和红色是外置件两端，青色和紫色是同一诊断角色中由右手骨骼 100% 蒙皮的两端。外置件在世界 X 方向额外平移 −0.27 个试景单位，便于并排复核。角色原 GLB 的骨架与动画沿用原数据，诊断件只加入单独导出的副本。

六帧包含正面和转向 45° 后的 Walk。第三帧暂停动作，转向后在同一实际动画时间取第二张，便于核对朝向变化。Lua 对比位置轨迹推算的世界坐标与外置件实际坐标，扣除并排偏移后最大误差为 0.00000007 场景单位。另用截图比较外置与蒙皮端点的像素中心，扣除各端点对应的透视偏移后，最大差值为 0.174 像素。像素中心取对应纯色像素的平均坐标，PNG 的青、紫、黄、红分别为 RGB (41,223,240)、(209,40,238)、(240,205,38)、(240,58,39)。横距按相机深度计算，使用 `0.27 × 360 ÷ tan(35° ÷ 2) ÷ (4.3 − z)` 像素。

本次覆盖一个角色、一个动作中的位置和两端连线朝向。尚需验证绕该轴转动、动画切换与混合、双手约束和正式装备。两端位置及横向展示偏移属于试景，正式挂点由团队审批。原生外部挂接的观察结果另见 [R1 探针](../REPORT.md) 和 [普通节点对照](../rigid-control/REPORT.md)。

- [正面 1](FRONT_01.png) · [正面 2](FRONT_02.png) · [转向前](FRONT_03.png) · [同相位转向后](TURN_03.png) · [转向后 4](TURN_04.png) · [转向后 5](TURN_05.png)
- [实测数据与 SHA-256](RUNTIME.json) · [引擎日志](axis-follow.engine.txt) · [生成脚本](build-axis-fixture.py) · [试景 Lua](axis-follow.lua)

复跑时在 [B 包独立试景副本](../../../../../tasks/TEAM-ASSET-001/B/dora-preview-v01/REPORT.md#试景环境) 的 `SmokeAssets/attachment-probe-v01/axis-fixture` 放置 [轴向轨迹](axis_track.lua)、[外置诊断件](axis-external.glb) 和 [蒙皮诊断角色](axis-reference.glb)。将本页的试景 Lua 用作副本 `Script/init.lua`，截图写回试景目录。生成脚本以原装配 GLB 和一个已有的空目录为参数。
