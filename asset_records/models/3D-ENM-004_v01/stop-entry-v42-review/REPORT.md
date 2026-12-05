# 3D-ENM-004 敌方将领 · 坡面步行到收步 v42

[v41](../sole-alignment-v41-review/REPORT.md) 的鞋底八点未全入带集中在收步入口。按 [v36 的实跑坐标和动作时间](../physics-v36-review/REPORT.md)，普通坡自第 113 帧走到第 129 帧收步 A，长坡自第 85 帧走到第 101 帧收步 B。两个回放各加上真实轨迹的 16 个原采样间隔，提前约 0.267 秒开始调整鞋底方向。长坡实际松键后仍步行约 0.083 秒才进入收步 B，扩展段以动作进入帧为界。候选从扩展窗口第一帧的实测输入姿势开始，保持根/胶囊位置序列。保留 v41 GLB 的 27 段动作并追加两个诊断片段；可编辑源同样追加两段。

![同一收步相位的本机实拍](STOP_ENTRY_CAPTURE.jpg)

Dora 1.10.2.17 读取并播放新片段。脚的位置按导出姿态和测得的胶囊轨迹重建，原采样之间各分四段，再向相同 Jolt 静态坡面发出 567,200 条射线。统计 v41 覆盖的原收步窗口时，以 v41 每帧较低的鞋作为比较对象。

| 核对项 | 14° 坡面收步 A | 长坡收步 B、再起步及停稳 |
| --- | ---: | ---: |
| 原窗口同一只鞋的 8 个鞋底点均在 ±0.01 Dora 内 | 392 → 421 / 421 | 840 → 869 / 869 |
| 原窗口收步入口同一只鞋在带内的点数 | 2/8 → 8/8 | 2/8 → 8/8 |
| 原窗口有穿地或双鞋悬空超带的细分采样 | 0 / 421 | 0 / 869 |
| 扩展步行段同一只鞋的 8 个点均在带内 | 0 → 50 / 64 | 0 → 50 / 64 |
| 扩展步行段至少一只鞋穿地超过 0.01 Dora | 14 / 64 | 14 / 64 |
| 全段衣摆与腿连续投影间隙下界 | 0.10070 BB | 0.10034 BB |

扩展步行段的比较对象来自 v36 原步行姿态。候选保留输入首帧，最早 14 个细分样本仍穿地超带，最深约 0.02614 和 0.02686 Dora。两个原收步窗口内的八点距离达到本轮分析线。表中的八点是鞋底最底层的网格顶点，承重与脚底对地滑动仍待实机验证。衣摆连续证明覆盖 207 和 601 个子区间。

实拍为第 132、104 帧，在 v41 的播放相位为 0.05000010 秒，在 v42 为 0.31666729 秒。两边使用同一实测位置和相机。新增 BBMODEL 在原源工程上写入 5,808 个关键帧，40,555 个关键帧 ID 全部唯一；已核对新增时标及局部变换，Blockbench 原生重导和帧间插值仍待复验。

[本机播放与射线](DORA_STOP_ENTRY_R2.txt) · [按时段计数和逐帧数据](STOP_ENTRY_METRICS.json) · [衣摆连续证明](CONTINUOUS_SKIRT_CLEARANCE.json) · [可编辑源核验](EDITABLE_SOURCE_CHECK.json) · [原始实拍索引](CAPTURE_OUTPUT_SHA256.json)

回查更早的入坡时点，右鞋首次穿地超带分别在第 59 和 52 帧，胶囊的法线第一次读到该坡面分别在第 65 和 60 帧。只等胶囊报告坡面会分别晚 6 和 8 个原采样。前脚落点附近的地面探测值得作为后续实时触发依据。 [普通坡鞋底](../foot-surface-v37-review/DORA_SHOE_R2.txt#L917) · [长坡鞋底](../foot-surface-v37-review/DORA_SHOE_R2.txt#L1349) · [普通坡胶囊](../physics-v36-review/DORA_FINAL_60.txt#L2580) · [长坡胶囊](../physics-v36-review/DORA_FINAL_60.txt#L3050)

## 复跑

在 D 盘独立输出目录运行 `python author-stop-entry.py <资产目录> <输出目录>` 与 `python author-editable-entry.py <资产目录> <输出目录>`。把 `support-replay.lua` 和 `capture-support.lua` 放入该输出目录。运行 `prepare-support-replay.py <资产目录> <输出目录> <试景目录>` 和 `prepare-entry-capture.py <资产目录> <输出目录> <实拍试景目录>`，分别准备独立 Dora 宿主的 `SmokeAssets/enm004-stop-entry-v42-r2` 和 `SmokeAssets/enm004-stop-entry-capture-v42-r2`。用相应 Lua 临时启动宿主并恢复原入口。把实跑日志分别保留为 `DORA_STOP_ENTRY_R2.txt` 和 `DORA_SUPPORT_CAPTURE_R2.txt`，用 `review-stop-entry.py`、`check-support-skirt.py` 和 `compose-entry-captures.py` 回读。

本轮是已知轨迹的本地诊断回放。实际游戏需要根据行走时的地形和脚相进入适配，不能依赖预先知道松键时刻。入坡前端、动态支撑切换、生产控制器、其他地形和正式外观仍待验证。团队审图依 [Issue #2](https://github.com/SmallLightning/shouwang-yongchang/issues/2)。

