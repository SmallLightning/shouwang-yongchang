# 3D-ENM-004 敌方将领 · 坡面鞋底方向 v41

在 [v40](../support-transfer-v40-review/REPORT.md) 已控制最低鞋点穿地的两个坡面回放上，沿各自脚踝转轴让靠近地面的鞋逐渐顺坡。两只鞋按各自间距计算转动权重，交换支撑时连续变化。依照 v40 每只鞋实测的相邻采样最大俯仰变化，约束候选鞋角曲线，并保留两端的鞋角。再平滑修正 Hips 高度。候选 GLB 保留 v40 的 25 段动作、骨架和模型数据，追加两个诊断片段。源工程同样在 v40 上追加这两段。

![v40 和 v41 的同机位实拍](SOLE_CAPTURE_COMPARISON.jpg)

## 本机验收

用 Dora 1.10.2.17 读取并播放新增片段。沿原 324 个实跑姿态时点以及相邻时点的四等分细分轨迹，复用同一 Jolt 坡面。516,000 条原生射线包括 v41 两鞋全网格的各 184 点，以及每只鞋在 v40 和 v41 中最底层的各 8 点。统计整段贴合时，每帧按 v40 鞋底最低点先选定同一只鞋，再对照该鞋在两版中入带的点数。

| 同帧核对项 | 14° 坡面收步 | 长坡收步与再起步 |
| --- | ---: | ---: |
| 对照鞋底 8 点都在 ±0.01 Dora 内 | 276 → 392 / 421 | 347 → 840 / 869 |
| 代表帧支撑鞋底入带点数 | 左鞋第 151 帧，2/8 → 8/8 | 右鞋第 199 帧，6/8 → 8/8 |
| 细分时点至少一鞋低于 −0.01 Dora | 0 / 421 | 0 / 869 |
| 细分时点两鞋均高于 +0.01 Dora | 0 / 421 | 0 / 869 |
| 衣摆与腿连续投影间隙下界 | 0.10190 BB | 0.10034 BB |
| 任一鞋相邻原采样的最大俯仰变化 | 约 5.50°，与 v40 相当 | 约 5.57°，与 v40 相当 |

最初只平滑贴坡权重的方案把长坡单帧最大俯仰变化推至约 10.91°。归档版把每只鞋的相邻采样角速度约束在自己 v40 的峰值内。第 151 帧支撑鞋底最大离地从 0.03304 降为 0.00415 Dora。第 199 帧支撑鞋底最大离地从 0.01493 降为 0.00086 Dora，同帧摆动鞋的最低间距仍有 0.09516 Dora，较 v40 的 0.09918 Dora 略降。

两坡各有 29 个细分点的对应鞋底未达八点全入带，全部集中于两条回放进入原收步动作后的前段。14° 坡对应 v36 第 129–136 帧，长坡对应第 101–110 帧。鞋底俯仰会改变鞋尖与鞋跟的水平位置，相对 v40 的鞋底顶点水平位移最大约为 0.02297 和 0.05940 Dora。该代码按重建姿态和原生静态坡面验证距离，仍需看支撑鞋对地滑动。换脚的连续观感、实际承重方向、实时坡面识别和生产控制器接入仍待验证。可编辑 BBMODEL 已做关键帧时间与局部变换检查，仍需 Blockbench 原生重导复验。正式外观和团队批准仍按 [Issue #2](https://github.com/SmallLightning/shouwang-yongchang/issues/2) 流程。

[原始射线与播放日志](DORA_SOLE_ALIGNMENT_R2.txt) · [鞋底与转角结果](NATIVE_SOLE_METRICS.json) · [衣摆连续证据](CONTINUOUS_SKIRT_CLEARANCE.json) · [源文件校验](EDITABLE_SOURCE_CHECK.json) · [六张原图索引](CAPTURE_OUTPUT_SHA256.json)

## 复跑

在 D 盘独立输出目录运行 `python author-sole-alignment.py <资产目录> <输出目录> 1`，再运行 `python author-editable-sole.py <资产目录> <输出目录>`。把 `support-replay.lua` 和 `capture-support.lua` 放入同一输出目录。用 `prepare-support-replay.py <资产目录> <输出目录> <试景目录>` 和 `prepare-sole-capture.py <资产目录> <输出目录> <实拍试景目录>` 分别准备 `SmokeAssets/enm004-sole-alignment-v41-r3` 与 `SmokeAssets/enm004-sole-capture-v41`，按 v40 说明使用隔离宿主，保留 `DORA_SOLE_ALIGNMENT_R2.txt` 和 `DORA_SUPPORT_CAPTURE.txt`。使用 `review-sole-alignment.py`、`check-support-skirt.py` 和 `compose-sole-captures.py` 复读结果。

