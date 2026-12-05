# 3D-ENM-004 敌方将领 · Dora 实时脚相探测 v43

[v42](../stop-entry-v42-review/REPORT.md) 的已知收步回放达到了鞋底八点距离分析线，但较早进入坡面时，脚趾先越过坡边，胶囊才识别到坡面。本轮移除对既定跑步轨迹和松键时刻的依赖。在 [v36](../physics-v36-review/REPORT.md) 的隔离宿主中，使用 v34 GLB 的实际播放动作、相位、角色当前朝向和胶囊位置，查询当前两鞋下方的 Jolt 地面。每只鞋使用由源网格抽取的 39 个探针。斜面成立后，按最低点间距限速调整 Model3D 的局部 Y；驱动和胶囊仍使用 v36 逻辑。两种探测模式各实际完成十个用例。

![入坡时的足底间距和识坡时点](LIVE_SUPPORT_COMPARISON.png)

## 同机复验

| 只查当前脚相的检查 | 14° 坡面 | 长坡再起步 | 双向坡站立 |
| --- | ---: | ---: | ---: |
| 脚相首见坡面 / 胶囊首见坡面 | 40 / 64 帧 | 36 / 59 帧 | 10 / 10 帧 |
| 至少一鞋低于 −0.01 Dora 的接地采样 | 143 → 0 / 223 | 204 → 0 / 307 | 106 → 0 / 106 |
| 两鞋均高于 +0.01 Dora 的接地采样 | 0 → 0 | 0 → 0 | 0 → 0 |
| 完整鞋网格的最深间隙 | −0.033429 → −0.000788 Dora | −0.053000 → −0.000788 Dora | −0.040486 → 约 0 Dora |

每种模式用同一批原生运行采样重建每只鞋的 184 个去重顶点，再用原生 Jolt 静态地面测量施加抬升前后。当前脚相记录读回的模型局部 Y，前瞻记录写入模型的 Y 指令。只查当前脚相一组 933,984 条射线。前瞻版另用 931,776 条射线，两个上坡试景同样没有超带穿地或双鞋悬空。两个独立试跑的长坡尾部采样数量差 1，表内对照按各自实跑的同一采样计算。

每个普通接地行走帧只查当前脚相最多 78 条原生射线，前瞻版另查三个时点，最多 312 条。这个隔离宿主中，两条坡面的接地行走采样（指令速度大于 0.04 Dora/s）实时探测耗时中位数由约 0.567／0.578 ms 降至 0.149／0.150 ms。前瞻版分别在第 35／31 帧看到坡面，比只查当前脚相提前 5 帧；当前脚相已能达到这些用例的最低点分析线，归档的下一阶段试用入口选更轻的版本。多人性能需要按正式场景复验。

平地、平地转向、墙边直行、墙边转向和低台阶的两版抬升均为 0。跳跃的离地样本没有施加抬升，所以起跳第 43 帧把上一帧的 0.01624 Dora 视觉偏移一步清零，连续画面仍需要复核。只查当前脚相的十个用例在与 v36 同编号采样比较时，动作、动画名、接地标记均一致，胶囊坐标最大差约 0.00000430 Dora。前瞻版的平地试跑因首段调度差异出现两个采样计数差，位置不能按帧号认定完全一致。低台阶仍有 4 个穿地超带样本、5 个双鞋悬空超带样本。

## 交付与边界

`reactive/` 保留只查当前脚相的可执行试景和结果，`lookahead/` 保留增加 25、50、75 毫秒前瞻的对照试景。两种模式都使用真实 native rays 和实际播放相位。探针裁减不保证所有新地形上的完整鞋底接触；完整鞋测量覆盖本轮六个场景。站立与坡步的最低点改善仍需与 v42 的鞋底姿势改动合并验证。脚底承重、对地滑动、低台阶、Blockbench 原生重导和正式游戏接入仍待检查。已恢复隔离宿主入口，未提交生产分支。

[只查当前脚相原始运行](reactive/DORA_LIVE_SUPPORT.txt) · [完整鞋网格核对](reactive/NATIVE_LIVE_FOOT_METRICS.json) · [前瞻对照原始运行](lookahead/DORA_LIVE_SUPPORT.txt) · [前瞻完整鞋网格核对](lookahead/NATIVE_LIVE_FOOT_METRICS.json)

## 复跑

在 D 盘输出目录运行 `python build-runtime-foot-probes.py <资产目录> <输出目录>`，把生成的 `foot-profile.lua` 和选定模式的 `live-foot-support.lua` 放入该模式的运行场景目录。按该模式 `DORA_LIVE_INPUTS.json` 放入 v34 的 `character.glb`、`root-profile.lua`、`resume-profile.lua` 和 v36 的 `locomotion.lua`、`capsule-driver.lua`。独立宿主目录为 `SmokeAssets/enm004-live-support-current-v43` 或 `SmokeAssets/enm004-live-support-v43`，临时入口使用该模式的 `live-support-fixture.lua`。保留 `DORA_LIVE_SUPPORT.txt`。

在包含实跑日志的输出目录运行 `python build-live-foot-review.py <资产目录> <模式输出目录>`。把该模式的 `full-shoe-replay.lua` 和共用的 `prepare-full-shoe-replay.py` 放入同一输出目录，生成独立宿主的 `SmokeAssets/enm004-live-shoe-current-v43-r2` 或 `SmokeAssets/enm004-live-shoe-replay-v43`。点块数按已归档的 78 块输入运行。使用该 Lua 作为临时入口，保留 `DORA_LIVE_FULL_SHOES_R2.txt`（当前脚相）或 `DORA_LIVE_FULL_SHOES.txt`（前瞻），再运行对应模式的 `review-live-foot-support.py <资产目录> <模式输出目录>`。若新试跑的采样数使点块数变化，需同步更新 Lua 的点块上限。完成后恢复独立宿主入口。

