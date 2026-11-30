# TEAM-ASSET-001-A · 走步接地、独立屈膝与衣摆修订

这份索引对应同一个 Dora 1.10.2.7 试景的四轮实拍和八份终版样件。每段保留当轮录制实际使用的 GLB，方便复现前后对照。复核最终候选时，王叔杲、王叔果卷图和展图看 v05，其余五份看 v03。

| 本地轮次 | 实机视频 | 对照与数值 | 重播入口 |
|---|---|---|---|
| v02 走步接地 | [Dora 视频](01-walk-grounding/DORA_DEMO.mp4) | [定帧](01-walk-grounding/stills/story_feet.png) · [数据](01-walk-grounding/GROUNDING_QA.json) · [抽样 CSV](01-walk-grounding/sole_y.csv) | [init.lua](01-walk-grounding/scene/init.lua) · [引擎日志](01-walk-grounding/DORA_ENGINE.txt) · [配对记录](01-walk-grounding/DORA_QA.json) |
| v03 八份独立屈膝 | [Dora 视频](02-bend-knee/DORA_DEMO.mp4) | [定帧](02-bend-knee/stills/history_back.png) · [数据](02-bend-knee/BENDKNEE_QA.json) · [抽样 CSV](02-bend-knee/sole_samples.csv) | [init.lua](02-bend-knee/scene/init.lua) · [引擎日志](02-bend-knee/DORA_ENGINE.txt) · [配对记录](02-bend-knee/DORA_QA.json) |
| v04 长衣内覆片 | [Dora 视频](03-inner-lining/DORA_DEMO.mp4) | [定帧](03-inner-lining/stills/inner_lining.png) · [数据](03-inner-lining/HEM_CLEARANCE_QA.json) · [抽样 CSV](03-inner-lining/contact_samples.csv) | [init.lua](03-inner-lining/scene/init.lua) · [引擎日志](03-inner-lining/DORA_ENGINE.txt) · [配对记录](03-inner-lining/DORA_QA.json) |
| v05 左侧外摆下层 | [Dora 视频](04-left-outer-hem/DORA_DEMO.mp4) | [定帧](04-left-outer-hem/stills/outer_hem_inside.png) · [数据](04-left-outer-hem/SIDE_HEM_QA.json) · [抽样 CSV](04-left-outer-hem/contact_samples.csv) | [init.lua](04-left-outer-hem/scene/init.lua) · [引擎日志](04-left-outer-hem/DORA_ENGINE.txt) · [配对记录](04-left-outer-hem/DORA_QA.json) |

## 验收结果

- v02 校正王沛、王德、王叔杲、老船家及王叔果展图的 Walk 支撑点。修后最低脚底在试景单位为 −0.000047 至 +0.000083，保留原步频、水平位移和展图动作。卷图及宁村来客仅作为这段实拍的对照。
- v03 的八份独立屈膝均为 2.08 秒。两脚分别在 201 个时刻抽样，试景单位最大偏差约 0.000030。各版保持原 Walk 和持物动作。王德有少量约 0.00022 BB 的衣摆接触，保留在此作为复核项。
- v04 三份长衣的目标内覆片最小净空至少 0.0124 BB。v05 对应左侧外摆下层内侧让位，三份修掉屈膝新增蹭点，目标部位最小净空约 0.0127 BB。原有两处隐藏搭接保留，屈膝未加深。各动作轨道与 v03、v04 逐条一致。两轮各记录了含完整衣装的侧后镜头及诊断近景。
- 八份最终文件与相应实拍 GLB 的 SHA-256 一致。三份长衣的最终 BBMODEL 来自 v05 的 Blockbench 校验，其余五份来自 v03。中间轮的证据文件保留当轮口径，机器本地路径已换成仓库内路径或离线来源名称。模型和录像按原字节提交。v05 试景脚本清理了文件末尾的空行。

## 最终样件入口

- [3D-NPC-001_v02 王沛](../../../3D-NPC-001_v02/REPORT.md)
- [3D-NPC-002_v02 王德](../../../3D-NPC-002_v02/REPORT.md)
- [3D-NPC-003_v02 王叔杲](../../REPORT.md)
- [3D-NPC-004_v01 王叔果卷图、王叔果展图](../../../3D-NPC-004_v01/REPORT.md)
- [3D-NPC-005_v02 老船家](../../../3D-NPC-005_v02/REPORT.md)
- [3D-NPC-011_v02 男老人不持杖、女老人不持杖](../../../3D-NPC-011_v02/REPORT.md)

[最终八份模型校验与 SHA-256](FINAL_MODELS_QA.json) · [衣摆与后腰检查 v03](02-bend-knee/SEAM_QA.json) · [起身回位检查 v03](02-bend-knee/DORA_MOTION_RETURN.json)

在 Dora 1.10.2.7 的开发环境运行各轮 scene/init.lua。入口使用各自 scene 下的地面和角色文件，正常运行按原速播放。录像是已完成的独立试景验收，正式游戏内导航、碰撞、地图和剧情接入留待游戏线确认。
