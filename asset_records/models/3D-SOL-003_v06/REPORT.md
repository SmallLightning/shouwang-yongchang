# 刀盾兵 v06 发髻、鬓发与后带

**本地候选，整件视觉验收未通过。** 依照 [项目头脸设计板](../3D-SOL-003_v01/REFERENCE_DETAIL_HEAD_HAIR_DRAFT_v01.png)，重做束发和窄头巾的轮廓，保留 v05 的脸和服装。可在本机 Blockbench 5.2.2 编辑，已打开取景并用原生导出，按团队 R1 装配。

[设计与同机位实拍](HAIR_COMPARISON.png) · [头部动作同帧对照](MOTION_COMPARISON.png) · [Blockbench 五向原片](blockbench/posed-frames/) · [指挥远景](DISTANCE_COMPARISON.png)

[可编辑九动作模型](assembly/model.bbmodel) · [原生 GLB](native/character.glb) · [Dora R1 运行件](assembly/character.glb) · [可独立打开的发型模块](modules/sol003_hair/2/model.bbmodel)

| 验收项 | 实际结果 |
| --- | --- |
| 发髻与鬓发 | 新髻在侧视移向后脑，能分辨髻根和上层。两侧各有高度不同的鬓发，前额中央有一小束垂发。对照设计，正面发髻和头顶仍比较平，鬓发有明显的折角。 |
| 额带与后带 | 同一待机帧中，额带上沿的固定选区由 3,360 个肤色像素降为 0。背面固定选区的深发色像素由 1,122 增至 14,305，后脑裸露面积减少。后部两条布尾分开，横带可见。颜色统计只描述选区；后带尚薄，发尾整体仍比参考方。[选区、视口和帧文件 SHA-256](camera/CAMERA.json) |
| 眉眼与动作 | 正面左右两个眉眼选区与 v05 逐像素一致。Dora 记录待机、转头、行走、抬手，每段七机位新旧共 56 张；Blockbench 同时记录五个同姿方向。九段动作各 481 个相位，核对真实导出几何后，在这批样点中未检出发片侵入五官、耳、颈、手臂或其余身体。全部 66 个发片及发带部件均有正体积接合路径到头。发层之间预期会交搭。[九动作几何结果](checks/FINAL_HEAD_SUMMARY.json) |
| 指挥镜头 | 新旧角色在前、后斜同镜头比较，两个方向分别有 50、52 个像素至少一个颜色通道差值达 16。其余三名角色区域逐像素一致。镜头仍只有约 32–34 像素的角色高度，本轮未取得新的有效盲辨记录，因此角色稳定辨认仍未通过。[远景原帧和统计](distance/FAR_EVIDENCE.json) · [原尺寸盲图](distance/BLIND_NATIVE.png) |

R1 的 27 骨绑定、原九段动作真实通道与图集像素均核对一致。角色总计 252 个方块、3,024 个三角形，比 v05 多 43 个方块。发型沿用已存在的图集颜色以便模块复用，未实测正式编队帧率。[模型结构与哈希](checks/FINAL_STRUCTURE.json)

[构造计划](construction/HAIR_PLAN.json)为 BB 单位，参考图透视不用于确定正式碰撞或挂点。用 [建模脚本](construction/build-hair-v06.py) 接收仓库根与新 D 盘工作目录，生成模块及编辑源。再用 [项目原生导出](../3D-SOL-003_v03/rebuild/export-wide.ps1) 和 [R1 打包脚本](../3D-SOL-003_v03/rebuild/pack-wide.py) 生成可复验文件。干净目录复建后七项文件逐字节一致。[复建指纹](checks/CLEAN_REBUILD.json) · [归档 SHA-256](SHA256SUMS.txt)

技术核对覆盖已列出的空手动作和镜头。脸型、侧面耳形、眉眼、发片层次和整件视觉仍需迭代。团队参考审核及正式游戏接入验收仍待确认。
