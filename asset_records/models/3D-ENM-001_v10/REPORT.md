# 3D-ENM-001 基础敌方近战兵 v10 胸前覆盖层

**胸片分层、接合与动作回归检查通过，角色整体外观待审。** 基于 [v09](../3D-ENM-001_v09/REPORT.md) 的同尺寸装配，按[候选衣装板](../3D-ENM-001_v01/REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png)调整胸片与交领交界。深赭候选沿用已有色格及图集，材质仍按任务卡确认。

![设计稿与两版胸片的正斜侧对照](CHEST_COMPARISON.png)

| 验收项 | 实际证据与结论 |
| --- | --- |
| 胸片轮廓 | 四层面片有可见接缝，左右略收，浅领露在上方。局部色调、直削侧缘及较平的正面轮廓与参考仍有差异。[方块与 UV](CHEST_PLAN.json) · [正面帧](camera/frames/IDLE_FRONT_NEW.png) · [斜侧帧](camera/frames/IDLE_RIGHT_NEW.png) |
| 动作与接合 | 8 段各 481 个采样点，8 件胸片构件均保持连接。以 v09 为基线，受保护部件没有新增相交采样点或超过 0.001 BB 的新增峰值。初版新增的战姿髋袋交叠和前臂折边穿插在本版复验中未检出。交臂诊断中仍有原有袖部接触。[对照图](CHEST_MOTION.png) · [复验汇总](checks/CLEARANCE.json) · [明细](checks/CANDIDATE.json) |
| 源、贴图与导出 | Blockbench 5.2.2 原生打开、截图和导出。R1 装配 27 关节、7,224 顶点，原动画、图集与胸片范围外 292 个方块一致。D 盘独立重建的 9 项哈希一致。[编辑源](assembly/model.bbmodel) · [运行 GLB](assembly/character.glb) · [原生帧](blockbench/posed-frames/NEW_THREEQ.png) · [结构](checks/STRUCTURE.json) · [重建哈希](checks/REBUILD.json) |

Dora 留存七种动作的四机位对照，共 56 张。设计稿与实拍按形态比较，设计稿原相机参数未知。正式尺寸、动作、碰撞和游戏接入仍待团队确认。[动作帧清单](camera/CAMERA.json)

