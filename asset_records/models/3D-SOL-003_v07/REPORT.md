# 刀盾兵 v07 脸型、眉眼和耳廓

**本地候选，整件视觉验收未通过。** 以[项目头部设计板](../3D-SOL-003_v01/REFERENCE_DETAIL_HEAD_HAIR_DRAFT_v01.png)为对照。调整脸、眉眼、鼻唇和耳廓，沿用 v06 发型、衣装和动作。

[设计与同机位对照](FACE_COMPARISON.png) · [动作原帧对照](MOTION_COMPARISON.png) · [Blockbench 原生五视图](blockbench/posed-frames/) · [可编辑装配](assembly/model.bbmodel) · [运行用 GLB](assembly/character.glb) · [独立头部模块](modules/sol003_head/2/model.bbmodel)

| 核对项 | 实测 |
| --- | --- |
| 宽颊与收下颌 | 正面脸从颊部向下明显收窄。在同机位的两个固定水平截面，下颌／脸颊的肤色外宽由 277／300 像素变成 220／308 像素。用于同次实拍的新旧比较。参考页的布带和不同投影会影响横跨，不以这两行数值做设计验收。斜侧颊面与下巴连接仍有突出的方阶。[原帧和测量区域](camera/FRAME_EVIDENCE.json) |
| 眉、眼和侧耳 | 深眉从近中线向外微抬。上睑、虹膜、瞳孔和高光清楚分层，耳廓和耳内区可分。仍能看出小矩形虹膜和粗耳边，鼻唇较平，脸部深度与参考有区别。 |
| 动作净空和接合 | 初稿有 4 组鬓发与耳缘或眉梢的相交。修正后，几何检查对九段动作各取 481 个离散时点，未检出头部与手臂、胸肩或其他身体相交，也未检出发片侵入五官和耳廓。所测相位中，53 个头部部件有实体接合路径连到脸部，66 个头发和布带部件有接合路径连到头部，颈部与头保持接合。[初稿接触](checks/FIRST_HAIR.json) · [最终接合与接触](checks/FINAL_GEOMETRY.json) |
| 指挥远景 | 与 v06 同场同机位对照，前斜方向有 11 个像素、后斜方向有 8 个像素至少一个颜色通道变化达到 16。其余三名角色区域逐像素一致。此修订主要改变近景脸部，目前远景辨认仍未通过。[原尺寸远景与测量](distance/FAR_EVIDENCE.json) |

R1 全装配为 291 个方块、3,492 个三角面。原 27 骨、图集和九条动作的数据一致。几何测试覆盖离散采样与已列对象，正式镜头接入、编队开销和团队终审仍待验证。[结构校验](checks/FINAL_STRUCTURE.json) · [七个文件的重建比对](checks/CLEAN_REBUILD.json) · [归档校验](SHA256SUMS.txt)

本机 Blockbench 5.2.2 已打开并原生导出[编辑源](assembly/model.bbmodel)。可运行[建模脚本](construction/build-face.py)，用仓库根与新 D 盘工作目录重建 R1 头部模块和装配，再按[原生导出](../3D-SOL-003_v03/rebuild/export-wide.ps1)和[R1 打包](../3D-SOL-003_v03/rebuild/pack-wide.py)生成实际运行文件。[方块构造计划](construction/FACE_PLAN.json)
