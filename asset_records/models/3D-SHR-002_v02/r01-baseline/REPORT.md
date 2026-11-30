# 3D-SHR-002 · 正式表情贴图 r01

农户 NPC-006 与商贩 NPC-007 各含平静、微笑、警觉三态。使用柯确认的 r01 分板，装回 PR #6 的同版角色和图集。

## 可编辑文件

| 角色 | 平静 | 微笑 | 警觉 |
|---|---|---|---|
| 农户 | [BBMODEL](NPC-006/calm/SHR002_NPC006_calm.bbmodel) | [BBMODEL](NPC-006/smile/SHR002_NPC006_smile.bbmodel) | [BBMODEL](NPC-006/alert/SHR002_NPC006_alert.bbmodel) |
| 商贩 | [BBMODEL](NPC-007/calm/SHR002_NPC007_calm.bbmodel) | [BBMODEL](NPC-007/smile/SHR002_NPC007_smile.bbmodel) | [BBMODEL](NPC-007/alert/SHR002_NPC007_alert.bbmodel) |

每个表情目录内的 `brow.png`、`eye.png`、`mouth.png` 分别是眉、眼、口透明 RGBA 图层。将三层叠在角色原 `base_albedo.png` 上可复现头部 `albedo.png`。图层尺寸对应头模块图集，农户 240 × 57，商贩 240 × 60。`assembled_atlas.png` 为预览模型的完整装配图集，和 BBMODEL 内嵌图逐像素一致。两人各有 `PALETTE_GRIDS.json`，按 UUID、面向及 UV 保存色板和像素行。

## 缩尺预览

- [六套表情同机位](%E9%A2%84%E8%A7%88/EXPRESSION_PREVIEW.png) · [农户 128 px 全身实拍](%E9%A2%84%E8%A7%88/FARMER_128.png)
- [农户 128 px 与同帧头部放大](%E9%A2%84%E8%A7%88/FARMER_SCALE_REVIEW.png) · [侧脸与背颈](%E9%A2%84%E8%A7%88/SIDE_BACK.png)

农户保留闭口，原 3 × 1 嘴线加深，在相邻原有颌面各用一个现有像素把嘴角提起来，下眼缘稍收。近景可清楚认出微笑。缩到 128 px 全身高，两个斜俯机位并排可见区别，单张远景仍偏细。两个视角相对平静有 22 和 21 个像素的最大通道差值达到 12。这个数值反映渲染差异，具体可读性可直接看 128 px 实拍。

商贩保留挑眉特征。平静时将笑口外缘并回原肤色，微笑保留原有口部阶梯及短浅亮边。警觉使用上睑的亮度和眉尾的对比变化。

## 校验

- 六份装配在 Blockbench 5.2.2 重新打开，均为 0 错误与 0 警告。各角色三态使用同一组拍摄参数。
- 原模型的几何、分组、骨点、UV 矩形和动画字段逐项一致。眉、眼、口的像素范围彼此独立，原图集在图层范围之外逐像素一致。农户两个补充嘴角像素记录在口部图层和像素表。侧脸与背颈也用实拍检查。
- 实际运行表情槽位保留 TBD。供用户及团队候选复核。

[贴图校验](TEXTURE_QA.json) · [Blockbench 校验](BLOCKBENCH_QA.json) · [缩尺采样](PREVIEW_QA.json) · [文件 SHA-256](SHA256SUMS.txt)
