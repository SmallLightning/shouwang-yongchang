# 3D-ENM-004 敌方将领 · 坡上收步与再起步 v39

从 [v36 实跑](../physics-v36-review/REPORT.md) 提取两个坡面上已经接地的 324 个原始样本，按相同胶囊位置、朝向和动画时点，与 [v37 鞋底回放](../foot-surface-v37-review/REPORT.md) 逐帧比较。14° 坡从进入收步 A 开始，长坡从第一次进入收步 B 开始。试验沿用 [v38](../stance-transition-v38-review/REPORT.md) 的所有 21 段动作，在同一 GLB 追加两段整段诊断回放。

用两段腿的逆运动学调整脚踝高度、鞋底俯仰与必要的髋部落差，保留原始脚踝前后位置。在完全按地面校正的试算里，最差采样的衣摆投影间隙分别为 −1.01 BB 和 −2.45 BB。归档版逐帧限制校正量，使衣摆保有间隙，并限制相邻样本的校正权重变化。两段回放跟随各自已测坡面与时间轨迹，生产环境需要实时选择支撑脚和坡面切入时点。

![两个坡面上的同帧鞋底对照](RAMP_CONTACT_COMPARISON.png)

## 逐项验收证据

| 同帧检查 | 14° 坡收步 | 长坡收步、再起步与停稳 |
| --- | ---: | ---: |
| 至少一鞋低于 −0.01 Dora 的样本 | 90 → 10 / 106 | 168 → 69 / 218 |
| 两鞋均高于 +0.01 Dora 的样本 | 0 → 0 | 0 → 0 |
| 最深穿入地面 | 0.016335 → 0.016266 Dora | 0.0530003 → 0.0530003 Dora |
| 衣摆与腿连续投影间隙下界 | 0.10190 BB | 0.10034 BB |
| 末帧最低鞋底间距 | +0.000000265 Dora | −0.000000219 Dora |

Dora 1.10.2.17 实际加载 23 段动作并播放新两段，日志各记录 104、217 个递增时点。回放结束后，在同一宿主内用静态 Jolt 地形对导出 GLB 重建的鞋顶点做 119,232 条射线。衣摆间隙额外用导出关键帧间的连续计算核验，分别覆盖 160 和 556 个子区间，均达到 0.10 BB 检查线。臂腿间隙仅做了样本检查。

长坡再起步片段有 25/39 个样本仍低于分析线。扫描到最深穿地处为第 199 帧，右鞋在再起步 0.51667 秒的间距约 −0.053 Dora，校正权重为 0。后续行走也有 15/20 帧低于分析线。原曲线脚踝沿用固定前后位置时，把脚底抬到坡面需要较大屈膝，衣摆约束限制了修正量。后续应同时改坡上换支撑脚姿势与脚踝路径，并核验重新接地时的连续性。双向坡与低台阶沿用较早记录，本轮的回放没有覆盖它们。

[实跑日志](DORA_RAMP_CONTACT.txt) · [逐帧差值](NATIVE_CONTACT_COMPARISON.json) · [连续衣摆证据](CONTINUOUS_SKIRT_CLEARANCE.json) · [GLB 核验](EXPORTED_TRACES.json) · [源输入哈希](DORA_INPUT_SHA256.json)

## 复跑

使用 D 盘独立目录。复制 `solve-ramp-contact.py`、`export-ramp-traces.py` 和 `prepare-ramp-replay.py` 到输出目录，运行 `python solve-ramp-contact.py <资产目录> <输出目录> .04 1 --no-rays`，再运行 `python export-ramp-traces.py <资产目录> <输出目录>`。复制 `ramp-contact-replay.lua` 到同一输出目录，运行 `python prepare-ramp-replay.py <资产目录> <输出目录> <试景目录>`。试景路径为独立 Dora 宿主的 `SmokeAssets/enm004-ramp-contact-v39`。把归档的 Lua 用作该宿主的临时测试入口，恢复原入口后将实跑日志保存为输出目录中的 `DORA_RAMP_CONTACT.txt`，运行 `python review-ramp-replay.py <资产目录> <输出目录>` 和 `python verify-ramp-clearance.py <资产目录> <输出目录>`。

本轮交付是本机可播放的诊断候选。Blockbench 源动画、生产控制器接入和整段鞋底贴地仍待验证；外观继续沿用 v29 候选，团队审图状态以 [Issue #2](https://github.com/SmallLightning/shouwang-yongchang/issues/2) 为准。

