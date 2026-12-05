# 3D-ENM-004 敌方将领 · 单膝抬起衣摆修订 v03

2026-12-04 · TEAM-ASSET-001-B · 本地工作稿。以[衣摆动作 v02](../coat-motion-v02/REPORT.md)为基础，调整一秒的 BendKnee，右膝抬起时同侧衣摆提前张开，落回后两端接同一姿势。工程序列只更新右裙骨的一条旋转轨，共 25 个关键帧。

[Blockbench 模型](model.bbmodel) · [蒙皮 GLB](character.glb) · [Blockbench 同相位前后对照](BLOCKBENCH_COMPARISON.png) · [Dora 实拍](DORA_MOTION.png)

## 验收

使用两份 GLB 的刚性蒙皮方块，按每秒 120 次均匀采样，包含 0 秒和 1 秒，共 121 个采样点。统计各侧衣摆与左右腿、胫、靴方块的相交。数字是相交方块对数的累计。

| 衣摆 | v02 → v03 方块对累计 | v02 → v03 单点最大值 | v02 → v03 检出相交的采样点 |
| --- | ---: | ---: | ---: |
| 右侧 | 1,783 → 11 | 33 → 1 | 121 → 11 |
| 左侧 | 121 → 121 | 1 → 1 | 121 → 121 |

右侧仍有少量接触，左侧延续原版接触。曲线调整使抬腿一侧的长衣更早向外张开。离散结果用于比较两份动作候选。

- Blockbench 5.2.2 校验 0 错误、0 警告。几何、纹理、骨架、腿部关键帧及其余七段动作在文件对照中一致。步行、深屈膝沿用 v02，v02 原验收结果同样复跑通过。
- Dora 1.10.2.17 用本版 GLB 单独加载，站姿脚底 Y=0。实测抬膝 0.291735 秒、最大幅度 0.500001 秒、落回 0.750002 秒。[引擎日志](DORA_ENGINE.txt)
- 团队参考图回执、正式运行接口和验收待项目方确认。模型和实拍图的 SHA-256 见 [SHA256.txt](SHA256.txt)。

## 复跑

在本目录用 R1 工具要求的 Python 和 NumPy 执行 `python verify_bendknee.py`。[逐相位记录](CLEARANCE.json)

Dora 可用 [dora-bendknee.lua](dora-bendknee.lua) 作隔离试景入口。将本版 GLB 和[原试景地台](../previews/ground.glb)放到实例资产目录的 `SmokeAssets/enm004-bendknee-v03/`。
