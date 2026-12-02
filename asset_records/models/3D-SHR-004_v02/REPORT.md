# 3D-SHR-004 · 成人、老人和儿童比例对照 v02

本包纳入柯已确认的 **3D-NPC-012 无包骨点灰模 r01**。成人男、老人男、老人女沿用原 SHR-004 样件。四套共用 12.5 像素 / BB 的正交倍率和 `Y=0` 脚底线。总样件沿 X 排开，各体型保留自己的高度、骨点和绑定站姿。

![四体型同尺度正侧站姿](STAND_COMPARISON.png)

| 体型 | 来源 | 穿着样高 | 双脚鞋底 Y |
|---|---|---:|---:|
| 成人男 | 3D-NPC-009 v08 · SHR-004 成人样件 | 33.52 BB | 0.00 BB |
| 老人男 | 3D-NPC-011 男版 · SHR-004 老人样件 | 31.45 BB | 0.00 BB |
| 老人女 | 3D-NPC-011 女版 · SHR-004 老人样件 | 28.35 BB | 0.00 BB |
| 儿童 | 3D-NPC-012 无包灰模 r01 | 23.46 BB | 0.00 BB |

儿童约为成人样件高度的 70%，左右髋到膝均为 4.30 BB。头颈和四肢枢轴沿用已确认的儿童独立骨点。骨点坐标按各自脚底原点读取，+Y 向上，源正面 −Z。CSV 有四体型各 27 个站姿骨点，并附儿童五个短步帧和三个屈膝帧，共 324 条记录。[儿童骨点标注](CHILD_BONE_LANDMARKS.png) · [四体型骨点测量表](BONE_TABLE.md) · [骨点 CSV](BONE_POINTS.csv)

## 儿童短步与屈膝

短步有两次交替落脚，沿 −Z 前移 3.20 BB。屈膝是双脚支撑的浅蹲，两膝峰值均为 52.14°。在同一固定正交机位查看支撑脚、摆脚和裤腿接合。短步及屈膝的最低鞋底 Y 最大绝对偏差分别为 0.00069 BB 和 0.00017 BB，按已确认灰模的动画采样计算。[短步与屈膝视频](CHILD_MOTION.mp4) · [关键帧板](SHORT_STEP_AND_KNEE.png) · [身高、鞋底和动作采样](MEASUREMENTS.json)

## 可编辑样件

- [四体型站姿总样件](models/SHR004_成人老人儿童_站姿对照_r01.bbmodel)包含四套各自可编辑的模型组。
- [成人男单体](models/3D-SHR-004_成人男_r01.bbmodel) · [老人男单体](models/3D-SHR-004_老人男_r01.bbmodel) · [老人女单体](models/3D-SHR-004_老人女_r01.bbmodel)。
- [儿童无包单体](models/3D-NPC-012_儿童骨点灰模_无包_r01.bbmodel)内含 `ShortStep` 与 `BendKnee` 动作。

五份样件从本目录在 Blockbench 5.2.2 重开，均为零错误、零警告。原模型和已审预览按 SHA-256 核对后归档。儿童比例项已补齐，统一 A/T 绑定姿态、正式运行尺寸和挂点待团队复核。v02 对应已确认的本地 r02，当前提交待团队复核。[成人与老人来源](https://github.com/SmallLightning/shouwang-yongchang/blob/003045e608889b707c52b3b37a0296d3d2abf220/asset_records/models/3D-SHR-004_v01/REPORT.md) · [SHR-004 任务卡](https://github.com/SmallLightning/shouwang-yongchang/blob/ff9f24448f8e667666e39ee1445dc80d47713c8c/tasks/TEAM-ASSET-001/A/PRODUCTION.md#3d-shr-004) · [校验清单](SHA256SUMS.txt)

[来源与授权](PROVENANCE.md) · [Blockbench 重开记录](BLOCKBENCH_CHECKS.json)
