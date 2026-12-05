# 3D-ENM-004 敌方将领 · 建模工作稿 v01

2026-12-04 · TEAM-ASSET-001-B · P3。以[制作任务卡](../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-enm-004)、[角色档案](../../../docs/character_design/military.md#3d-enm-004)及[腰封方向修订图 v02](REFERENCE_DETAIL_SASH_DRAFT_v02.png)为依据。团队审图与最终验收待回执。

## 当前本机审查

| 要求 | 当前判定与证据 |
| --- | --- |
| 获批设计稿与角色外观 | 审图回执待确认。v45 与设计候选的五视图仍有肩袖、头脸、交领差异，外观未通过。 [五视图和逐项对照](design-v45-comparison/REPORT.md) |
| 同版可编辑源和运行文件 | v45 的 Blockbench 原生 glTF 经 R1 重打包后复现 27 骨和 30 段动作，Dora 5 对同相位截图逐像素一致。 [原生重导报告](native-roundtrip-v45-review/REPORT.md) |
| 接地与台阶动作 | v47 同实例两级台阶的实机测试通过。错相、松键和更广轨迹仍有缺项。 [原生射线与实机报告](repeat-step-transfer-v47-review/REPORT.md) |
| 与精英敌人的远景辨识 | 3H 和 8H 试景换位后仍可区分，15H 独立识别待验，45H 的原尺寸服装轮廓不足以稳定辨别。 [指挥距离对照](enm003-readability-v45-review/REPORT.md) |
| 正式运行接口与最终签收 | 正式大小、碰撞、挂点和关卡接入待游戏线确认，最终验收待负责人回执。 [B 包 Issue #2](https://github.com/SmallLightning/shouwang-yongchang/issues/2) |

## v01 造型和动作

- 长脸、正眉、窄深发巾配阴灰内领、深棕长衣、双色裤脚和黑靴。以笔直站姿、自然垂肩和长衣线区分[精英敌人](../3D-ENM-003_v01/REPORT.md)。将领候选保持空手。
- 源正面为 −Z、+Y 向上。左右存在于角色自身坐标中，左为 −X。腰封正背同为左高右低，左前素色双垂条在 SkirtL 下独立分组，搭接段在 Hips 下。长衣前后开衩与左右下摆各随对应裙骨活动。
- 本体沿用 R1 的 7 个已有取样动作，并有约 1.15 秒的右手示意候选。本轮减薄 8 片衣摆的内侧，修整 Walk 和 DeepBend 的左右裙骨轨迹，腿部和其他骨骼关键帧沿用原版。正式玩法触发、尺寸、碰撞、挂点和武器待确认。

## 交付与验证

| 检查 | 文件及结果 |
| --- | --- |
| 人物模块 | [长脸](modules/enm004_head/1/module.json) · [窄发巾](modules/enm004_headband/1/module.json) · [长衣和腰垂条](modules/enm004_outfit/1/module.json) · [黑靴](modules/enm004_boots/1/module.json)。四模块通过 R1 lint。 |
| 工程与导出 | [Blockbench 源](assembly/model.bbmodel) 131 个方块，5.2.2 原生校验 0 错误、0 警告。[GLB](assembly/character.glb)含 27 骨、3,144 顶点、8 个动作和[256×1024 内嵌图集](assembly/atlas.png)。[装配记录](assembly/packing.json) · [SHA-256](SHA256.txt)。 |
| Blockbench 实拍 | [正面、斜视、背面、俯视](previews/BLOCKBENCH_REST.png) · [左右视图](previews/BLOCKBENCH_SIDES.png) · [步行](previews/BLOCKBENCH_WALK.png) · [示意](previews/BLOCKBENCH_CUE.png) · [精英敌人同机位](previews/BLOCKBENCH_ENM003_COMPARISON.png) · [抬臂检查](previews/BLOCKBENCH_CROSS.png) · [深屈膝检查](previews/BLOCKBENCH_DEEP.png)。 |
| Dora 1.10.2.17 | [待机正面](previews/DORA_FRONT.png) · [待机背面](previews/DORA_REAR.png) · [步行](previews/DORA_WALK.png) · [示意](previews/DORA_CUE.png)。候选底面 Y=0。[实测记录](previews/RUNTIME.json) · [复跑脚本](previews/dora-enm004.lua)。 |

Dora 复跑使用隔离测试实例。把角色 GLB 和 [ground.glb](previews/ground.glb) 放到实例资产目录的 `SmokeAssets/enm004-v01/`，用复跑脚本作实例入口。独立复核确认腰封正背坡向、腰垂条拆分、长衣剪影与右手示意。修整后的深屈膝峰值 0.5 秒，裙腿三角形相交从 1,205 对降到 4 对，仅余右股接触，胫和靴均为 0。Walk 在 0、0.5、1 秒的两个裙片均未检出裙腿相交。两段动作各复核 9 个等间隔相位，各相位都未检出靴部相交，部分插值相位仍有股部和胫部接触。该结果用于比较离散取样，连续避让仍待验收。

[深屈膝修整前后](previews/BLOCKBENCH_COAT_COMPARISON.png) · [步行 0.25 秒衣摆](previews/BLOCKBENCH_WALK_QUARTER.png) · [九相位几何记录](previews/COAT_CLEARANCE.json) · [Dora 深屈膝](previews/DORA_DEEP.png) · [Dora 深屈膝侧面](previews/DORA_DEEP_SIDE.png) · [Dora 实跑日志](previews/dora-enm004-clearance.engine.txt)。
