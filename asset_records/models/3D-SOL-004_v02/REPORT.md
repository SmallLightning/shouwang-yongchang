# 3D-SOL-004 小队队长 v02｜可拆窄肩条整身试装

**本轮结论：候选佩戴通过采样检查，远景识别未通过，整体未通过。** 蓝衣近景主要靠褐边辨认，褐衣静止近景更清楚。抬臂时，所测斜俯镜头下两种衣服的肩条都会大幅被遮。尺寸、正式挂位、所属兵种、手势、角色总览及参照审批仍待确认。

## 参照与试装

依据 B 包 [3D-SOL-004 制作任务](../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-sol-004--小队队长) 和 [v01 局部设计稿来源](../3D-SOL-004_v01/REFERENCE_PROMPT.md)。沿用设计里的蓝灰窄布、暖褐收边、浅色短缝和取下后保留的小布缝。两种正式兵种母体候选使用 [长枪兵 v01](../3D-SOL-002_v01/) 与 [刀盾兵 v08](../3D-SOL-003_v08/) 的原衣、原绑骨、原动作。长枪兵试装左右侧，刀盾兵试装右侧。刀盾兵的宽肩版单独向外挪并缩窄。肩条与袖形仍按各母体的像素块表现，细缝和厚度与概念图有差异。

| 试装 | 装上 | 取下，保留小缝条 |
| --- | --- | --- |
| 长枪兵左侧 | [编辑稿](002-L-attached/assembly/model.bbmodel) · [运行 GLB](002-L-attached/assembly/character.glb) | [编辑稿](002-L-tab/assembly/model.bbmodel) · [运行 GLB](002-L-tab/assembly/character.glb) |
| 长枪兵右侧 | [编辑稿](002-R-attached/assembly/model.bbmodel) · [运行 GLB](002-R-attached/assembly/character.glb) | [编辑稿](002-R-tab/assembly/model.bbmodel) · [运行 GLB](002-R-tab/assembly/character.glb) |
| 刀盾兵右侧 | [编辑稿](003-R-attached/assembly/model.bbmodel) · [运行 GLB](003-R-attached/assembly/character.glb) | [编辑稿](003-R-tab/assembly/model.bbmodel) · [运行 GLB](003-R-tab/assembly/character.glb) |

## 验收证据

| 核对项 | 观察与判定 | 留档 |
| --- | --- | --- |
| 装拆与留缝 | 取下版与装上版使用完全相同的 7 个留缝构件。装上版多 11 个肩条构件。长枪兵相同动作、时间点和五个相机变换的 Blockbench 实拍显示，拆下后近景还能看到袖面小缝条。 | [设计稿与实模对比](SHOULDER_COMPARISON.png) · [相机与实拍记录](camera/CAMERA.json) |
| 贴合与动作 | 按原角色每段动作各取 241 个取样点。长枪兵每版 7 段，刀盾兵每版 9 段。长枪兵只接触本侧靛青袖面。刀盾兵装上时只接触本侧短袖和袖肩盖，拆下时只接触袖肩盖。在所采样的姿势中未检出接触胸衣、躯干或其他骨段。首轮刀盾兵排查曾检出肩衣相交，抬臂还在 23 个点碰到胸肩衣片，修正后再次采样。 | [长枪兵左](checks/LOCK_002-L-attached.json) · [长枪兵右](checks/LOCK_002-R-attached.json) · [刀盾兵右](checks/LOCK_003-R-attached.json) · [初版失败记录](checks/earlier-trial/TEST_003-R-attached.json) |
| 骨架、动作与图集 | 六份运行稿各保留母体的 27 骨、逆绑定矩阵、所有动作通道和原衣构件。肩条及留缝随同侧上臂绑定，沿用单张图集，新增像素位于空白区。Blockbench 通用校验器对三件曲面网格提示只深检立方体，另用运行网格三角面对新增封闭结构和接触进行检查。 | [结构及母体指纹](checks/LOCK_STRUCTURE.json) · [两份装上版确定性复建](checks/LOCK_REBUILD.json) |
| 近景可见性 | Dora 同机位、同着色器、同动作时间点对比装上与取下。斜俯待机时蓝衣 323 像素、褐衣 855 像素达到最大 RGB 通道差 16。抬臂取同组斜俯镜头时分别降至 8 和 0。这个结果只支持有限视角下的近景可见性。左右佩戴也随观察方向发生遮挡。 | [动作对照](ACTION_COMPARISON.png) · [324 帧参数及图片指纹](camera/CAMERA.json) |
| 高位指挥远景 | 距离条件为同批约 31–34 像素的角色高度，镜头高 15、视场角 52°。待机前斜／后斜达到同一差分阈值的像素，蓝衣为 0／0，褐衣为 2／0。**远景辨识未通过。** 尚无真实队列中的独立识别结果。 | [远景 1:1 对照](DISTANCE_COMPARISON.png) · [Dora 相机证据](camera/CAMERA.json) |

现有抬手只用于验证姿态及遮挡。正式指示手势如获批再按任务制作，队旗继续走独立的 [3D-BAT-003](../3D-BAT-003_v01/) 路径。当前三块曲面部件随整人运行 GLB 打包，矩形立方体 UV 的正式 R1 单模块槽尚未落位。角色专项头脸、腰封与整身多视图、任务指定的 W×H×D、碰撞与锚点、项目选型与批准，以及游戏中的编队识别仍需验收。项目素材来源与限制沿用 v01 记录，整身试装沿用仓库现有候选。此版保存在 D 盘项目目录。

[追加队列实拍](formation-validation-v01/REPORT.md)比较了待机与行走时的肩条和独立队旗。队旗有队伍位置线索，个人指挥远景仍未通过。
