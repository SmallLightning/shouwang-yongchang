# 3D-SHR-002 · 农户闭口微笑 r02

复用柯已确认的 r01 分板和 PR #6 的 NPC-006 成年农户头部模块。两次试拍后保留延长嘴角的候选。正面嘴线加深，两侧在原颌面各延长一个像素，共修改口层 7 个像素。眉、眼、肤底、几何、UV、骨架和动画保留原样。

| 同一 128 像素机位 | r01 | 只加深 | r02 |
|---|---:|---:|---:|
| 左前斜俯 | 6 | 7 | 11 |
| 右前斜俯 | 5 | 7 | 9 |

表中为嘴部行带内，与平静相比最大通道差值达到 12 的像素数。裁切、机位和缩小规则沿用 r01，复拍确认 r01 数值可重现。两侧并排时更容易看出微笑。原尺寸单张仍偏含蓄，尤其右前斜俯，留作视觉待审。近景保留闭口轻笑。

## 可编辑交付

- [BBMODEL](NPC-006_smile_r02/SHR002_NPC006_smile_r02_corners.bbmodel) · [装回图集](NPC-006_smile_r02/assembled_atlas.png) · [头部 albedo](NPC-006_smile_r02/albedo.png) · [原肤底](NPC-006_smile_r02/base_albedo.png)
- [眉层](NPC-006_smile_r02/brow.png) · [眼层](NPC-006_smile_r02/eye.png) · [口层](NPC-006_smile_r02/mouth.png) · [三层 UV 样片](%E9%A2%84%E8%A7%88/UV_SAMPLES.png)
- [逐面像素记录](NPC-006_smile_r02/PALETTE_GRIDS.json) · [原 UV 面表](%E5%8F%82%E8%80%83%E5%A4%8D%E7%94%A8/UV_FACE_MAP.csv) · [已审参考和来源](%E5%8F%82%E8%80%83%E5%A4%8D%E7%94%A8/ROLE_DESIGN_CARD.md)

## 实拍与校验

- [128 像素原尺寸](%E9%A2%84%E8%A7%88/FARMER_128.png) · [原尺寸与同帧脸部放大](%E9%A2%84%E8%A7%88/FARMER_128_AND_FACE.png) · [四态同机位近景](%E9%A2%84%E8%A7%88/FARMER_CLOSEUPS.png)
- [左右侧、背和顶部接缝](%E9%A2%84%E8%A7%88/SIDE_BACK_TOP.png) · [走步及屈膝动作取帧](%E9%A2%84%E8%A7%88/FACE_NECK_MOTION.png)
- [像素归属及原图一致性](NPC-006_smile_r02/TEXTURE_QA.json) · [Blockbench 检查及截图哈希](%E9%A2%84%E8%A7%88/BLOCKBENCH_QA.json) · [两次试拍数值](%E9%A2%84%E8%A7%88/ITERATION_QA.json) · [SHA-256](SHA256SUMS.txt)

四个对照项目均经 Blockbench 5.2.2 校验。单独叠加三层能逐像素复现头部图，BBMODEL 内嵌 PNG 与装回图集一致。走步和屈膝各取三帧做脸颈检查。表情交付按任务卡保留贴图和可编辑装回源，游戏表情槽位待签。平静、警觉和商贩三态见[正式表情 r01 全部六态](r01-baseline/REPORT.md)。农户微笑的本轮候选为上列 r02。

## 提交与复核

[全包复核与当前验证](../../../tasks/TEAM-ASSET-001/A/review-r02/REPORT.md)。柯提交，泠朔技术复核，浮风最终验收。正式接口按各项待签记录。
