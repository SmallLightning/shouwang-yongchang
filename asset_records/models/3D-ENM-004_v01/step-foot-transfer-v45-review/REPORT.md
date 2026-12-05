# 3D-ENM-004 敌方将领 · 低台阶换脚 v45

[v44](../step-jump-support-v44-review/REPORT.md) 在原低台阶试景中消除了超带穿地，但第 68–72 帧两鞋同时悬空。v45 沿用 v44 实跑中第 60–90 帧的位置与相位，将右鞋留在下层，左鞋进入上层后接过支撑。对应修改髋和腿的动作，同时调节两片衣摆角度及少量手臂摆动。GLB 保留 v42 的 29 段原动作，追加一段 0.50 秒的诊断回放；可编辑源同时追加该片段。

![Dora 同相位实拍](STEP_TRANSFER_CAPTURE.jpg)

## 本机验收

| 同一时点核对 | v44 对照 | v45 |
| --- | ---: | ---: |
| 原采样两鞋同时高于 +0.01 Dora | 5 / 31 | 0 / 31 |
| 四等分细分中两鞋同时高于 +0.01 Dora | 23 / 121 | 0 / 121 |
| 四等分细分中至少一鞋低于 −0.01 Dora | 1 / 121 | 0 / 121 |
| 四等分细分中较低鞋的最小间隙 | −0.01335 Dora | −0.00178 Dora |

Dora 1.10.2.17 实际加载并播放新增片段，记录 29 个递增播放时点。使用真实胶囊位置重建两鞋在两版中的去重顶点各 184 个，以 89,056 条原生 Jolt 射线校验原采样及细分时点。第 68–72 帧右鞋在下层保持接近零的最低间距；第 73 帧左鞋转入台阶上方，右鞋仍在下层；第 75 帧左鞋距台阶约 0.00255 Dora，右鞋已抬离下层。

衣摆与腿的连续区间共 267 个，间隙下界 0.10022 BB。右鞋固定支撑段（第 67–73 帧）和左鞋固定支撑段（第 78–81 帧）各含细分姿态的最大水平顶点位移分别约 0.000061 和 0.000037 Dora。按同一台阶几何重建时，两段支撑鞋最底层的 8 个点均在 ±0.01 Dora 内。该计算覆盖指定支撑段的重建几何，真实承重仍待验证。相对原步行对照，手臂调整在原采样中没有加重已有的前臂与衣摆接触；该接触仍存在，未判定为通过。

[实跑完整鞋射线](DORA_STEP_TRANSFER_R2.txt) · [鞋底间距结果](NATIVE_STEP_TRANSFER.json) · [衣摆连续证明](CONTINUOUS_SKIRT_CLEARANCE.json) · [支撑鞋位移](STEP_TRANSFER_DETAIL.json) · [可编辑源记录](EDITABLE_SOURCE_CHECK.json) · [原图索引](CAPTURE_OUTPUT_SHA256.json)

## 复跑与边界

在 D 盘独立目录准备 `author-step-transfer.py`、`fit-step-drape.py`、`guard-step-arm.py` 和 `export-step-transfer.py`，运行 `python export-step-transfer.py <资产目录> <输出目录>`，再以 `author-editable-step.py` 同样接收两个目录生成 BBMODEL。将 `support-replay.lua` 和 `capture-support.lua` 放入输出目录。使用 `prepare-support-replay.py` 和 `prepare-step-capture.py`，各接收资产目录、输出目录、试景目录，准备独立宿主的 `SmokeAssets/enm004-step-foot-transfer-v45-r2` 和 `SmokeAssets/enm004-step-capture-v45`。使用对应 Lua 临时启动后恢复宿主入口。按日志名保留 `DORA_STEP_TRANSFER_R2.txt` 和 `DORA_STEP_CAPTURE.txt`，用核验脚本复读。

本轮达到分析线的是一条上台阶轨迹。实际游戏中不同步速、相位、下台阶和实时触发仍待验证。BBMODEL 文件已通过关键帧与局部变换检查，Blockbench 原生重导与正式外观验收仍待完成。

