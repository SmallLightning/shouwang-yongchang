# 3D-ENM-004 · 步行接地候选 v14

本轮沿用 [v13 源模型](../appearance-v13-review/model.bbmodel) 的造型和骨架。为 `Walk` 的 `Hips` 添加一条局部 Y 平移曲线，按每一相位较低的脚底修正髋部高度。120 Hz 生成 121 个线性关键帧，首尾值一致。导出的最大下调约 0.450 Blockbench 单位，最大上调约 0.576。GLB 的网格、UV、材质、图集、权重、绑定矩阵和原有 38 条动画通道逐项相同。网格节点的显示名随导出文件名变化。

| 核对项 | 证据与结果 |
| --- | --- |
| 源与运行格式 | Blockbench 5.2.2 打开 D 盘独立源标签并校验，0 错误、0 警告。GLB 打包校验 27 个骨骼、5,088 个顶点。 |
| 步行下穿 | 用最终 GLB 在 Dora 试验尺度以 479 Hz 独立计算脚底，遍历整秒循环的 480 个采样点。较低脚底的最小值由 −0.01663465 改善到 −0.00001427。 |
| 步行腾空 | 相同采样中较低脚底的最大高度由 0.01298426 降至 0.00018853。数值相对于站姿脚底面，单位为该 Dora 试验的世界单位。 |
| 衣摆动态 | 在最终 GLB 对 Walk、DeepBend、BendKnee 各采 121 相位，裙片对大腿、小腿、鞋靴包围盒的相交样本均为 0。 |
| Dora 同版实拍 | Dora 1.10.2.17 装载与保存交付哈希相同的 GLB。v13 和 v14 在同机位与相同播放相位分别捕获 0.144000、0.316667、0.750002 秒。两版均报告静态脚底为零、材质 1 个。 |

[实机对比](WALK_V13_V14.jpg) · [原始帧](dora-frames/) · [引擎日志](DORA_ENGINE.txt) · [实机输入哈希](DORA_INPUTS.json) · [接地逐样本](WALK_CONTACT.json) · [衣摆逐样本](CLEARANCE.json) · [校验摘要](BLOCKBENCH_VALIDATION.json) · [SHA-256](SHA256.txt)

接地数据只覆盖垂直距离与这些采样时刻。实拍为独立试验场，横向滑步、Idle 切换、游戏地图与正式碰撞仍待检查。服饰与鞋靴的视觉差异沿用 v13 返修记录。团队参考图审批、最终尺寸和挂点、模块回写、项目机位及正式美术审批仍待完成。交付状态为返修候选。

`ground-walk.py generate` 从 v13 的 BBMODEL 和 GLB 再生成源稿，`ground-walk.py verify` 对两版 GLB 重算接地。两者使用随附的 `probe-foot-contact.py`。衣摆使用 `fit-coat-motion.py`。Dora 复跑脚本 `dora-walk-contact.lua` 使用 SmokeAssets/enm004-walk-v14 下的 baseline.glb、candidate.glb 和 ground.glb。
