# 3D-ENM-001 基础敌方近战兵 v08 前后中垂片

**中垂片接合和所测动作净空通过，角色外观未通过。** 用本机 Blockbench Model Bridge，在 [v07](../3D-ENM-001_v07/REPORT.md) 的前后短摆中央加入独立的赭色垂片。造型参照[候选配饰板](../3D-ENM-001_v01/REFERENCE_DETAIL_ACCESSORIES_DRAFT_v01.png)腰部正背图。

![设计稿、v07 和 v08 的腰部同机位对照](APRON_COMPARISON.png)

v07、v08 每组 Dora 对照固定机位和动作时点。设计图用于比对形态和覆盖，原图相机参数未知。

| 验收项 | 本机证据与判断 |
| --- | --- |
| 正面跨缝 | 新增上宽下窄的中垂片，正面上部最宽 0.92 BB，下端宽 0.68 BB。所测刚性摆位中，更宽的前片与原步态或深屈存在冲突。与设计稿相比，下端仍偏窄直。[正面实拍](camera/frames/IDLE_FRONT_NEW.png) |
| 背面跨缝 | 1.48 BB 宽的背部中垂片补住两片后摆之间的空隙，下段沿 X 旋转 −24°。两片下段的源方块底都到 Y=11.80 BB。参考中的布层过渡更细。[背面实拍](camera/frames/IDLE_REAR_NEW.png) · [来源尺寸](checks/STRUCTURE.json) |
| 连接与运动 | 八段动作及诊断姿势各 481 个点，六片与腰带保持连接，未检出新中垂片与大腿、髋袋、躯干或手臂体积相交。中垂片与同一件衣装的相邻分摆有层叠，最大约 0.514 BB，见步行记录。旧侧摆的既有接触沿 v07 记录。左髋配件复查通过。[接合摘要](checks/APRON_CONNECTIONS.json) · [相交明细](checks/CANDIDATE.json) · [动作对照](APRON_MOTION.png) · [左髋复查](checks/POUCH_RECHECK.json) |

R1 模块检查和 Blockbench 5.2.2 打开、原生导出通过。Dora 实际加载同版 GLB。27 骨、40 个动画通道、图集及之前 271 个方块逐项一致。新件由 Hips 骨带动。留存 32 张 Dora 帧、10 张 Blockbench 原生帧。D 盘重建的 9 项哈希一致。[帧清单](camera/CAMERA.json) · [重建记录](checks/REBUILD.json)

本版保存在 D 盘。前片宽度、髋带正式侧别、胸片材质和游戏接入仍待按正式口径验收。
