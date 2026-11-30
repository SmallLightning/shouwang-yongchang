# TEAM-ASSET-001-A · 四位居民 R1 装配与 Dora 验收 r01

[Dora 实机演示](DORA_DEMO.mp4) · [同尺度截图](DORA_PREVIEW.png) · [实机记录](DORA_RUNTIME.json) · [验收录制日志摘录](DORA_ENGINE.txt)

| 角色 | 模块数 | 装配源 | 引擎候选 | 检查记录 |
| --- | --- | --- | --- | --- |
| 老船家（005） | 7 | [BBMODEL](../../3D-NPC-005_v01.bbmodel) | [GLB](../../3D-NPC-005_v01.glb) | [报告](../../REPORT.md) |
| 王沛（001） | 6 | [BBMODEL](../../../3D-NPC-001_v01/3D-NPC-001_v01.bbmodel) | [GLB](../../../3D-NPC-001_v01/3D-NPC-001_v01.glb) | [报告](../../../3D-NPC-001_v01/REPORT.md) |
| 王德（002） | 7 | [BBMODEL](../../../3D-NPC-002_v01/3D-NPC-002_v01.bbmodel) | [GLB](../../../3D-NPC-002_v01/3D-NPC-002_v01.glb) | [报告](../../../3D-NPC-002_v01/REPORT.md) |
| 王叔杲（003） | 7 | [BBMODEL](../../../3D-NPC-003_v01/3D-NPC-003_v01.bbmodel) | [GLB](../../../3D-NPC-003_v01/3D-NPC-003_v01.glb) | [报告](../../../3D-NPC-003_v01/REPORT.md) |

## R1 装配

采用上游 ff9f24448f8e667666e39ee1445dc80d47713c8c 的 R1 工具与槽位规则。四人均保留 27 骨命名和父子层级。每人单列拟合枢轴，保留 rig_delta.json 和对应骨架模板。各自的本地装配工具只调整体型与骨架 ID 匹配断言，保留原有校验和覆盖逻辑。四个拟合版本需独立复核，模块按各自版本装配。

27 个模块均通过 lint，四个装配均通过 build。已逐条对照被覆盖的基础方块、同骨替换件和保留区。装配源的 11,334 个面与获批贴图源逐像素一致。GLB 经 Blockbench 导出及 R1 合包，闭合方块使用不透明单面材质。

## Dora 独立试景

使用 Dora 1.10.2.7，在同一 1H 标尺下加载四个 GLB。站姿鞋底对齐 Y=0，源面向的 180° 转换在每个视觉节点应用一次。视频展示同台、各自近景、转头、对话手势和原地 Walk。

原地 Walk 的支撑相采样最多下探约 0.005H、上浮约 0.007H。草笠等方块接缝在近景仍能看见。正式地面移动、碰撞、交互、动画重定向与原版枢轴互换待验。

[独立试景入口](scene/init.lua)读取同目录的四个 GLB。在本机 Dora 启动后通过 Dora cli run -p 加试景目录可运行。试景地面沿用此前独立测试的灰色模型，只调整展示色。

四份发布候选均待复核。正式地图与占位绑定交由游戏线复核。

实机演示为 20 秒、24 fps。日志摘录和运行记录来自验收录制，随包 Lua 用于重开独立试景。四个试景 GLB 的 SHA-256 与正式交付文件逐一相同。

[老船家近景](frames/PREVIEW_Boatman.png) · [王沛近景](frames/PREVIEW_WangPei.png) · [王德近景](frames/PREVIEW_WangDe.png) · [王叔杲近景](frames/PREVIEW_WangShugao.png) · [原地步态](frames/PREVIEW_WalkCheck.png)
