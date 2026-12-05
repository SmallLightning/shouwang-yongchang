# 3D-ENM-004 敌方将领 · 低台阶与坡面起跳 v44

基于 [v43 的实时脚相探测](../live-foot-support-v43-review/REPORT.md)，增加低台阶双高度支撑面识别。只在鞋底探针同时命中两个不同的水平地面，且高差落在本试景范围时，允许台阶分支校正模型局部 Y。起跳时停止地面探测，保留上一帧的模型偏移，再用约 0.10 秒的缓动释放。Dora 使用 v34 角色模型和 v36 胶囊驱动，在独立宿主完成 10 个用例。模型局部 Y 从原生对象读回。

![低台阶鞋底间距与起跳偏移对照](STEP_JUMP_COMPARISON.png)

| 复验项 | 实跑结果 |
| --- | --- |
| 低台阶鞋底穿地超过 0.01 Dora | 4 → 0 / 229 帧。最深由 0.02703 降至 0.00840 Dora。 |
| 低台阶两鞋悬空超过 0.01 Dora | 5 → 5 / 229 帧。第 68–72 帧仍超带。 |
| 坡面起跳首帧视觉偏移 | v43 从 0.01624 Dora 降到 0，v44 第 43 帧继续保持 0.01624，第 49 帧归零。离地期没有发出地面探针射线。 |
| 斜坡和平地回归 | 两条坡道及双向坡站立未复现超带穿地或新增双脚悬空。平地、转向、墙边用例没有触发视觉高度校正。 |

使用同一实跑的胶囊坐标、动画相位与局部 Y，重建两鞋各 184 个去重顶点，再对有、无视觉偏移的两组点执行 **1,057,632 条** Jolt 静态地面射线。静态比较覆盖七个场景；真实宿主另记录了全部 10 个场景的胶囊事件、模式与射线数。普通已接地帧使用 78 条探针，低台阶预测分支最多 312 条。实际离地期保留的是起跳前的偏移余量。

第 72→73 帧，未校正的最低鞋底间距由 +0.07611 跳到 −0.02506 Dora。若试图用一个整体竖向位移同时让两帧都进入 ±0.01 Dora，至少要在约 16.7 毫秒内改变 0.08118 Dora，相当于 4.87 Dora/s。在保留原胶囊轨迹和现有速度上限的前提下，同时消除这段悬空与后续穿地需要调整两只鞋的落点与换脚动作。v44 的台阶上升上限为试景所选的 1.0 Dora/s，斜坡沿用 0.70 Dora/s。

[原生运行日志](DORA_LIVE_SUPPORT.txt) · [完整鞋网格回放](DORA_LIVE_FULL_SHOES.txt) · [逐帧结果](NATIVE_LIVE_FOOT_METRICS.json) · [台阶与起跳边界计算](TRANSITION_DETAILS.json)

## 复跑

在 D 盘准备独立输出目录，运行 `python build-runtime-foot-probes.py <资产目录> <输出目录>`。按 `DORA_LIVE_INPUTS.json` 把探针表、脚相模块、v34 模型及位移曲线、v36 驱动和动作控制器放到独立 Dora 宿主的 `SmokeAssets/enm004-step-support-v44-r2`，用 `live-support-fixture.lua` 临时启动。还原入口并保存 `DORA_LIVE_SUPPORT.txt` 后，运行 `build-step-review.py <资产目录> <输出目录>`。使用 `prepare-full-shoe-replay.py` 准备 `SmokeAssets/enm004-steps-full-shoes-v44`，按 `DORA_FULL_SHOE_INPUTS.json` 复跑 `full-shoe-replay.lua`，保留 `DORA_LIVE_FULL_SHOES.txt`，用 `review-live-foot-support.py` 和 `review-step-transition.py` 读回结果。

本轮确认的是隔离宿主里的视觉高度与鞋底距离。低台阶整段、鞋底朝向和承重、生产控制器接入、Blockbench 原生重导及正式外观验收仍待完成。

