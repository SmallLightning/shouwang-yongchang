# 3D-ENM-004 敌方将领 · 坡面站姿过渡 v38

沿用 [v34 模型和骨架](../locomotion-v34-review/REPORT.md)，把 [v37 的两个静态试算](../foot-surface-v37-review/REPORT.md#两个静态站姿试算) 做成两个 0.25 秒的诊断片段。原有 19 段动作的轨道、骨架、网格、权重和贴图数据保持一致。两个新片段从原 Idle 的首帧进入，世界矩阵与原姿势的最大逐元素差为 2.39×10⁻⁸。用与前一版相同的姿势重建方法写入候选 GLB，同时生成可编辑 BBMODEL；BBMODEL 仍需用 Blockbench 原生打开并与 GLB 复核。

![两种坡面上的鞋底最低间距](STANCE_TRANSITION.png)

## 本机验证

Dora 1.10.2.17 实际从候选 GLB 加载两段新增动作，各记录 14 个递增的播放时间点，结束时间均为 0.25000045 秒。在相同 Jolt 静态地形重放这两个片段的导出鞋网格坐标，每场景取 61 个离线姿态，两鞋各 184 个去重顶点，共 44,896 条原生射线。这里测的是网格顶点到射线命中表面的有符号高度差。

| 场景 | 起点最深穿地 | 末帧最深穿地 | 至少一鞋低于 −0.01 的样本 | 两鞋同时高于 +0.01 的样本 | 连续区间衣摆与腿间隙下界 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 14° 坡面 | 0.016240 Dora | 0.000000026 Dora | 28 / 61 | 0 / 61 | 0.16833 BB |
| 双向倾斜坡面 | 0.040486 Dora | 0.000000242 Dora | 44 / 61 | 0 / 61 | 0.10032 BB |

两段的衣摆与腿均通过现有 0.10 BB 技术检查线。全段鞋底接触仍未通过。两段从已经穿地的 Idle 起始，分别到 0.117 秒和 0.183 秒才持续进入原先选用的 0.01 Dora 分析带。双向坡的右鞋在局部还比起点下沉约 0.000761 Dora。修复切入前的问题需要在进入待机或换支撑脚时应用地面信息，再复验坡上收步、再起步和低台阶。原检查线用于诊断，本轮未据此批准模型或正式接口。

[运行原始日志](DORA_STANCE_TRANSITION_R2.txt) · [原生射线结果](NATIVE_TRANSITION_METRICS.json) · [衣摆连续区间](CONTINUOUS_SKIRT_CLEARANCE.json) · [导出与采样脚本](author-stance.py) · [文件校验](SHA256.txt)

## 外观和正式交付

本轮沿用 [v29 外观](../appearance-v29-review/CROWN_DESIGN_V28_V29.jpg)。候选设计对照仍显示肩冠弧度、袖窿和宽袖口层次有差异。[B 包 Issue #2](https://github.com/SmallLightning/shouwang-yongchang/issues/2) 当前唯一评论是首轮送审请求，未覆盖这名 P3 将领，未取得其图版审批。正式镜头下外观核对、Blockbench 原生预览、生产场景中的动作切换和浮风结论仍待补证。

## 复跑

在 D 盘准备空的输出目录和独立的 Dora 测试目录。依次运行 `python author-stance.py <资产目录> <输出目录>`、`python prepare-stance-replay.py <资产目录> <本复核目录> <输出目录> <试景目录>`。试景目录指向独立 Dora 宿主的 `SmokeAssets/enm004-stance-transition-v38`。用 `stance-transition-replay.lua` 启动该宿主的测试入口，结束后恢复原测试启动文件。输入清单应与 [本轮实跑哈希](DORA_INPUT_SHA256.json) 逐项一致。胶囊坐标及坡面来自 v37。

