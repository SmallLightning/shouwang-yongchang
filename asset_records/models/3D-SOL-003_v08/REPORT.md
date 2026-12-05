# 刀盾兵 v08 短褂和绑袖

**本地候选，整件视觉验收未通过。** 使用[项目衣装设计板](../3D-SOL-003_v01/REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png)比较交领、褐色胸肩、两道浅麻绑带与后褂。沿用团队 R1 骨架、B 包既有色板以及 v07 的脸、发型和下身。

[设计与同机位实拍](COAT_COMPARISON.png) · [动作对照](MOTION_COMPARISON.png) · [Blockbench 五向原片](blockbench/posed-frames/) · [可编辑全身模型](assembly/model.bbmodel) · [Dora 运行用 GLB](assembly/character.glb) · [独立服装模块](modules/sol003_outfit/7/model.bbmodel)

| 查验项 | 实际结果 |
| --- | --- |
| 前后褂与腰褶 | 胸侧、后肩与腰部出现分层的布褶。选定胸侧和背部试样使用近乎平行的面，减少先前试样的点状边线。固定正面头部选区与 v07 像素一致。胸侧仍有少量暗点，背部褶线过整齐，体积和亮暗与设计稿有差距。[近景原帧和取区](camera/CAMERA_EVIDENCE.json) |
| 麻布绑袖 | 浅色双带能看到分段布层。四条原绑带各拆为底和十段近表面折布。每片的枢轴和旋转取自母块，所有坐标边界均落在对应的原有定向体积内。仍缺参考稿圆绞和收束布结，褐护袖侧面偏方。 |
| 动作和净空 | 抬臂、交臂初稿有新增穿插。定版将绑带分片收进母块内，并按袖口扫过范围收胸侧边缘。实测九段动作、每段 481 个时点。合并新旧绑带部件名后，所测上身及下身相交组合没有新增时点。既有肩袖及胸腰交叠仍存在，部分原组合的相交时点减少。[母块包含关系与实际采样](checks/FINAL_MOTION.json) · [初稿穿插](checks/trials/FIRST_MOTION_DIFF.json) |
| 布片接合 | 69 个改动或新增的实体通过同骨几何接合复核，均能连到对应身体和衣物原件。[接合结果](checks/SUPPORT_SUMMARY.json) |
| 指挥远景 | 两侧指挥镜头中，新旧刀盾兵明显变化的像素为前斜 6 个、后斜 10 个，阈值为任一通道变化至少 16。其余三人逐像素一致。当前未有新读者或玩家证据支持稳定辨认。[原图及像素数据](distance/FAR_EVIDENCE.json) |

Blockbench 5.2.2 已打开并原生导出。Dora 共保存 84 张同机位原帧，覆盖待机、行走、抬臂、交臂起手与中段、深屈。团队 R1 打包保留 27 骨、相同图集和九段已有动作的实际曲线。全件 353 个方块、4,236 个三角面，比 v07 增加 62 个方块。正式编队性能、游戏接入和团队终验仍待验证。[结构核查](checks/FINAL_STRUCTURE.json) · [七个文件的空目录复建](checks/CLEAN_REBUILD.json) · [归档校验](SHA256SUMS.txt)

[构造计划](construction/COAT_PLAN.json)采用原母体 33.585 BB。运行[建模脚本](construction/build-coat.py)，参数为仓库根和新的 D 盘工作目录，得到 R1 模块和装配。随后使用[原生导出](../3D-SOL-003_v03/rebuild/export-wide.ps1)和[R1 打包](../3D-SOL-003_v03/rebuild/pack-wide.py)复建运行件。
