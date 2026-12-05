# 3D-ENM-004 敌方将领 · 衣摆动作修订 v02

2026-12-04 · TEAM-ASSET-001-B · 本地工作稿。沿用[角色工作稿及参照](../REPORT.md)，修订 Walk 和 DeepBend 的左右衣摆旋转。每条裙骨轨迹按 24 个时间区间调整，两段动作各长一秒。Walk 起止衣摆姿势一致，DeepBend 回到原休止姿势。 修订后的正面衣摆在迈步和屈膝过渡时张开更多。

[Blockbench 工程](model.bbmodel) · [蒙皮 GLB](character.glb) · [Blockbench 修订前后同相位对照](BLOCKBENCH_COMPARISON.png) · [Dora 实拍](DORA_MOTION.png)

## 验收结果

| 动作 | 检出相交的采样点 | 各采样点相交方块对数之和 | 单点最多相交方块对数 |
| --- | ---: | ---: | ---: |
| Walk | 100 → 0 / 121 | 294 → 0 | 7 → 0 |
| DeepBend | 117 → 51 / 121 | 575 → 107 | 13 → 3 |

统计以导出的 GLB 每秒 120 次采样，检查裙骨下的刚性方块与大腿、小腿、脚部的包围盒体积重叠。两版使用同一分离轴算法。指标按方块对计数，[上一版报告](../REPORT.md)的九相位结果按三角面对计数。DeepBend 仍有局部接触，离散采样无法证明整段动作处处无接触。

- Blockbench 5.2.2 原生模型校验 0 错误、0 警告。源文件差分和 GLB 回读均核实只调整这四条旋转轨。131 个方块、27 根运行骨、3,144 个导出顶点、贴图和八段动作均保留。
- Dora 1.10.2.17 读取此版 GLB，站姿脚底 Y=0，实拍步行 0.377629 秒、深屈膝 0.350001 和 0.500001 秒。[引擎日志](DORA_ENGINE.txt)。
- 团队参考图回执、正式运行接口及交付验收仍待项目方确认。本稿可用于审阅衣摆和腿部动作。

## 复跑

安装项目 R1 工具要求的 Python 与 NumPy 后，在本目录比较两版源文件和 GLB。完整的左右衣摆逐相位统计在 [CLEARANCE.json](CLEARANCE.json)。

```powershell
python verify_clearance.py ../assembly/character.glb character.glb ../assembly/model.bbmodel model.bbmodel CLEARANCE.json
```

Dora 使用 [dora-coat-v02.lua](dora-coat-v02.lua) 作隔离试景入口。将本目录的 `character.glb` 与[原试景地台](../previews/ground.glb)放入实例资产目录的 `SmokeAssets/enm004-coat-motion-v02/`。模型和实拍图的 SHA-256 记录见 [SHA256.txt](SHA256.txt)。
