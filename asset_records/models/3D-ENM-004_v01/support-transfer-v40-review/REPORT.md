# 3D-ENM-004 敌方将领 · 坡上支撑脚 v40

在 [v39](../ramp-contact-v39-review/REPORT.md) 的两个坡面回放上，给 Hips 增加经过平滑处理的竖向位移。根据每个记录样本较低鞋底到地面的距离，求能避免穿地、并限制抬升过量的曲线。保留 v39 的脚踝前后位置、骨骼旋转及已验证的衣摆。沿用 v39 GLB 的 23 段动作及全量模型数据，在同一文件追加两个候选片段。另交基于 v38 源工程的可编辑 BBMODEL，补入 v39 与 v40 共四个诊断片段。

![同机位实拍](SUPPORT_CAPTURE_COMPARISON.jpg)

## 逐项复验

Dora 1.10.2.17 加载 25 段动作并播放两段新增片段。播放日志分别记录 105、217 个递增时点。沿同一胶囊轨迹，以实际记录的 324 个坐标为基准，把原时间间隔各分四段，线性插值中间胶囊位置，在本机 Jolt 静态地面对 GLB 的鞋顶点发出 474,720 条射线。这些细分姿态来自导出的动画和重建的胶囊轨迹。

| 检查项 | 14° 坡面收步 | 长坡收步与再起步 |
| --- | ---: | ---: |
| 原实跑时点，至少一只鞋低于 −0.01 Dora | 10 → 0 / 106 | 69 → 0 / 218 |
| 细分时点，至少一只鞋低于 −0.01 Dora | 0 / 421 | 0 / 869 |
| 细分时点，两鞋同时高于 +0.01 Dora | 0 / 421 | 0 / 869 |
| 衣摆与腿的连续投影间隙下界 | 0.10190 BB | 0.10034 BB |
| 相对 v39 的最大额外抬升 | 0.01658 Dora | 0.05300 Dora |
| 额外抬升的采样差分峰值速度 | 0.09256 Dora/s | 0.27562 Dora/s |
| 额外抬升的采样差分峰值加速度 | 1.29401 Dora/s² | 4.34620 Dora/s² |

支持脚最低处在长坡第 199 帧由 −0.053000260 Dora 变为约 0。另一只鞋同帧由离地 0.04618 Dora 变为 0.09918 Dora。同机位画面看得见支撑鞋不再沉入坡面，也看得见抬高另一只鞋的代价。重建比较中，两鞋网格的水平坐标与 v39 一致。衣摆连续证明覆盖 160、556 个子区间；文件级源检查核实 29,451 个唯一关键帧 ID 和新增轨道局部变换。差分数值用于描述动作变化，身体抬升与抬脚观感仍需在连续运行画面里验收。

两个关键帧还分别复算了支撑鞋最底层八个去重顶点。14° 坡第 151 帧左鞋有 2/8 个顶点在 ±0.01 Dora 内，最高点离地 0.03304 Dora。长坡第 199 帧右鞋有 6/8 个在带内，最高点离地 0.01493 Dora。两帧均无鞋底深穿，仍能看到鞋底部分区域离开坡面。数值由 GLB 最底层顶点和原生射线拟合的坡面计算，详见[鞋底接触面补查](CAPTURE_OUTSOLE_METRICS.json)。

[原始本机射线日志](DORA_SUPPORT_REPLAY.txt) · [逐帧结果](NATIVE_SUPPORT_METRICS.json) · [衣摆连续证明](CONTINUOUS_SKIRT_CLEARANCE.json) · [抬升曲线](SUPPORT_PROFILE.json) · [可编辑源校验](EDITABLE_SOURCE_CHECK.json) · [原始截图索引与哈希](CAPTURE_OUTPUT_SHA256.json)

## 复跑与验收边界

在 D 盘空的输出目录运行 `python author-support-height.py <资产目录> <输出目录>` 和 `python author-editable-support.py <资产目录> <输出目录>`。复制 `support-replay.lua` 及 `capture-support.lua` 到输出目录。用 `python prepare-support-replay.py <资产目录> <输出目录> <试景目录>` 准备独立宿主的 `SmokeAssets/enm004-support-transfer-v40`，用 `support-replay.lua` 临时启动，保留 `DORA_SUPPORT_REPLAY.txt`，随后恢复宿主入口。用 `python prepare-support-capture.py <资产目录> <输出目录> <实拍试景目录>` 准备 `SmokeAssets/enm004-support-capture-v40`，以 `capture-support.lua` 临时启动。输入和实拍均留有 SHA-256。回读用 `review-support-replay.py`、`check-support-skirt.py`、`check-support-sole.py` 和 `compose-support-captures.py`。

本轮鞋底结论覆盖两个指定坡面回放与已有 0.01 Dora 分析带。双向坡、坡上转向、台阶、反向行进、实时支撑切换和生产控制器接入仍须验证。BBMODEL 的原生 Blockbench 重导对照仍待完成，尤其要核对关键帧之间的插值。将领正式外观沿用候选状态，未取得 [Issue #2](https://github.com/SmallLightning/shouwang-yongchang/issues/2) 对应图版回执。

