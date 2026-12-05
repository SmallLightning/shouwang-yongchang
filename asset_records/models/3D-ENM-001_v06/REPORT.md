# 3D-ENM-001 基础敌方近战兵 v06 肩袖前折与袖口

**袖口开口和局部动作复验通过，角色外观未通过。** 以 [v05](../3D-ENM-001_v05/REPORT.md) 为基线，用本机 Blockbench Model Bridge 对照[候选衣装板](../3D-ENM-001_v01/REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png)中的大袖前折与袖口留白，修订上袖搭片和前臂翻口。候选图仍待批准。

![大袖前折设计与 v05、v06 的实际对照](SLEEVE_COMPARISON.png)

设计稿裁取大袖局部。v05 与 v06 的 Dora 实拍取相同机位、相同姿势和相同光照。

| 项目 | 本机证据 |
| --- | --- |
| 肩袖搭片 | 上袖从灰色大平面改成暖赭搭片，前后叠层可辨。对照稿件，肩袖向下的斜压、布层宽度和折线仍有差距。[斜侧实拍](camera/frames/IDLE_RIGHT_NEW.png) |
| 袖口开口 | 四个转折面围合。右袖口 Y=16.35 BB 的局部横截面开口为 1.20×1.72 BB。仅显示翻口几何的 Blockbench 下方机位可见内部。角色组装后，深色腕层处在开口内。外缘和浅色内翻口仍比参考偏方。[袖口下方实拍](CUFF_APERTURE.png) · [方块计划](SLEEVE_PLAN.json) |
| 动作净空 | 八段动作及诊断姿态各取 481 点，共 3,848 个姿势。新增搭片和袖口各有连接路径到所属袖片根。与 v05 相应父袖片对应检查，未检出新增保护部位相交时点或超过 0.001 BB 的相交加深。原有拟合接触仍留在原始记录。左髋配件复验未见与四肢体积相交。[净空摘要](checks/CLEARANCE.json) · [原始相交](checks/CANDIDATE.json) · [左髋复查](checks/POUCH_RECHECK.json) |

R1 模块通过检查。Blockbench 5.2.2 实际打开和原生导出，Dora 加载同版 R1 GLB。27 个关节、40 个动画通道、图集及袖子之外 211 个方块逐项核对一致。整身顶点 5,208→5,784。实际保存 32 张 Dora 帧与 10 张 Blockbench 视口图，D 盘新目录重建的九项哈希一致。[骨架与几何检查](checks/STRUCTURE.json) · [Dora 帧清单](camera/CAMERA.json) · [重建校验](checks/REBUILD.json)

本版归档到 D 盘工作树。袖子的自然收束、衣摆层次和正式游戏验收仍待复核。胸片材质、工具组侧别、正式碰撞与游戏接入由团队确认。
