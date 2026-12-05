# 3D-ENM-004 · Blockbench v45 原生重导复验

**可编辑源的原生重导和 R1 运行文件复现通过。** 在 Blockbench 5.2.2 中单独打开 v45 的 `model.bbmodel` 工作副本，副本和原文件 SHA-256 均为 `363876c810467fe45201e714e9be94132976ea49a0af3eeb898e098cae7e72f5`。当前 Blockbench MCP 工具未暴露且本地服务端口未监听，使用已核验的 Computer Use 操作 Blockbench 原生导出界面。验证产物位于 D 盘。

## 导出结果

| 核对项 | 结果 |
| --- | --- |
| 直接导出二进制 GLB | 比例 16，内嵌贴图、组转骨架和导出动画开启。得到 70 个骨骼节点，其中 43 个是模块辅助组。这个文件超过 R1 核心骨架约定。 [原生直出](ENM004-v45-Blockbench-native.glb) |
| 仓库 R1 打包流程 | 同一副本导出 ASCII glTF，保留比例 16、内嵌贴图和动画，关闭组转骨架。经仓库 `pack_glb.py` 打包后为 27 骨、7,032 顶点、3,516 三角面。 [Blockbench 中间文件](ENM004-v45-native-copy.gltf) · [R1 重导文件](ENM004-v45-R1-repacked.glb) |
| 几何、贴图及权重 | R1 重导与 v45 运行候选的顶点位置、法线、UV、三角面索引、按骨名对应的顶点权重和 256×1024 RGBA 图集完全一致。逆绑定矩阵按同名骨骼逐项相同。 [数据对照](ROUNDTRIP_EVIDENCE.json) |
| 30 段动作 | 两边的动作名、时长及 390 个节点通道匹配。对每段两版关键时刻的并集和相邻中点检验全部顶点，共 3,007 个关键时刻和 2,977 个中点。以下差值限于这些采样时点。重建位移最大约 `2.12e-8 Dora`，低台阶片段最大约 `7.31e-9 Dora`。 [逐动作差异](ROUNDTRIP_EVIDENCE.json) |
| Dora 实机 | 分别加载现有候选和 R1 重导文件，刚加载模型时，脚底和模型顶部的静态包围范围读回一致。Idle、Walk、DeepBend、坡停和低台阶各取一对相同时刻、机位、布光的 1080×720 原帧，5 对逐像素零差异。 [实际播放日志](DORA_ROUNDTRIP.txt) · [图像差异](DORA_IMAGE_DIFFERENCES.json) · [换脚时的原生重导实拍](dora-frames/STEP_R1.png) |

此项验收覆盖可编辑源复现现有运行候选。外观仍有[五视图差异](../design-v45-comparison/REPORT.md)，正式审图、正式运行尺寸与碰撞、关卡接入和团队签收仍待完成。Dora 五对帧使用隔离试景，已有台阶在真实物理中的试验见 [v47](../repeat-step-transfer-v47-review/REPORT.md)。

复验时，用仓库 R1 的 `tools/pack_glb.py` 接收本目录 glTF 与新输出路径。运行 `verify-native-roundtrip.py <资产目录> <本目录>` 重新读取模型与动作，运行 `compare-dora-frames.py <本目录>` 回读实际图像。Dora 复跑用 `dora-roundtrip.lua` 和 `SmokeAssets/enm004-v45-native-roundtrip` 独立试景，输入散列见 [Dora 试景清单](DORA_ROUNDTRIP_SHA256.txt)。
