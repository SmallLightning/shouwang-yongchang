# TEAM-ASSET-001-A · 23 项候选交付与复核 r02

本索引汇集 Issue #1 的 23 项候选。九项追加交付按各自资产版本归档。A 包各候选待团队复核。原有已审分板、未审新衍生样件和技术验收分别记录。正式游戏接入由游戏线确认。

## 九项本轮追加

- [3D-NPC-012_v01 儿童基础](../../../../asset_records/models/3D-NPC-012_v01/REPORT.md)
- [3D-NPC-013_v01 通用发型库](../../../../asset_records/models/3D-NPC-013_v01/REPORT.md)
- [3D-NPC-014_v01 通用服装库](../../../../asset_records/models/3D-NPC-014_v01/REPORT.md)
- [3D-NPC-015_v01 宁村来客](../../../../asset_records/models/3D-NPC-015_v01/REPORT.md)
- [3D-SHR-002_v02 眉眼与表情贴图](../../../../asset_records/models/3D-SHR-002_v02/REPORT.md)
- [3D-SHR-006_v01 布衣上装模块](../../../../asset_records/models/3D-SHR-006_v01/REPORT.md)
- [3D-SHR-007_v01 裤装与裙摆模块](../../../../asset_records/models/3D-SHR-007_v01/REPORT.md)
- [3D-SHR-008_v01 鞋靴模块](../../../../asset_records/models/3D-SHR-008_v01/REPORT.md)
- [3D-SHR-009_v01 头饰与腰饰模块](../../../../asset_records/models/3D-SHR-009_v01/REPORT.md)

## 验收与材料

- 27 套装配使用各自的拟合骨架重跑，175 个模块通过 lint。重建几何、覆盖清单和图集一致。现有 27 骨层级与当前拟合枢轴分别登记，跨母体互换仍待团队复核。
- 原 Dora 1.10.2.7 独立试景中共加载 9 份同哈希 GLB。7 份对应本轮候选，王叔果的另 2 份是原 r01 录像基线。王叔果的最终卷展版见动作验收索引。 归档试景完成同版重播，9 份加载记录、5 段镜头及全部动作事件与实拍记录一致。 [归档重播日志](dora/DORA_REPLAY.txt)
- 农户与商贩的平静、微笑、警觉三层贴图验证可重组。农户微笑 r02 只改口层中的 7 个图集像素，左右远景更易区分，右斜俯单张仍留待目视复核。
- 52 个已有样件补拍 76 张 Blockbench 证据。王叔果和宁村来客另有造型审阅页。已交付的头型、手型和标准姿态各保留原 PR 入口，扩展样件在本轮只随附证据，机读清单以本地来源名与哈希登记其审核基线。

[23 项逐项复核](ASSET_REVIEW.md) · [机读复核表](ASSET_REVIEW.json) · [待签事项](PENDING.md)

[Dora 实机走步定帧](dora/scene/SCREEN_Walk.png) · [原试景和证据](dora/scene/README.md) · [已上传的走步、屈膝和衣摆修订](../../../../asset_records/models/3D-NPC-003_v02/evidence/dora-motion/REPORT.md)

[补拍清单](SUPPLEMENTAL_BLOCKBENCH_QA.json) · [王叔果单列审图](character-reviews/3D-NPC-004.md) · [宁村来客单列审图](character-reviews/3D-NPC-015.md)

[R1 复装记录](R1_RECHECK.json) · [提交前验证](PUBLICATION_QA.json) · [旧基线校验](SOURCE_CHECKSUM_AUDIT.json) · [SHA-256](SHA256SUMS.txt)

[GLB 边界历史记录](GLB_BOUNDS.csv) · [五体型补充测量](FIVE_BODY_MEASUREMENTS.csv)

[Issue #1](https://github.com/SmallLightning/shouwang-yongchang/issues/1) · [PR #6](https://github.com/SmallLightning/shouwang-yongchang/pull/6)
