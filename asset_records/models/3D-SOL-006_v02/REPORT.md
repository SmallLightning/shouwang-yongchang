# 3D-SOL-006 v02 短臂布整身试装

**B 包 P2 本地试样。局部试装有实测结果，整件与正式接入尚未验收。** 任务说明要求复用原角色、保留衣裤、姿态稍护臂。正式原角色和佩戴侧尚未指定。本轮用现有空手 3D-SOL-002 v01 做兼容性试装，简单袖面可分别验证左、右侧。两侧供选择，各配一件。外观依据[中性袖筒的原设计板](../3D-SOL-006_v01/REFERENCE_DETAIL_ARM_WRAP_DRAFT_v02.png)及[已保存的配饰源](../3D-SOL-006_v01/REPORT.md)。

[设计、空袖和双侧实拍对照](FULL_FIT_COMPARISON.png) · [扶臂与慢走](POSTURE_COMPARISON.png) · [Blockbench 五向原图](blockbench/posed-frames/)

[左侧编辑源](left/assembly/model.bbmodel) · [左侧 GLB](left/assembly/character.glb) · [右侧编辑源](right/assembly/model.bbmodel) · [右侧 GLB](right/assembly/character.glb) · [相同左侧姿态的空袖控制](control/assembly/character.glb)

| 核对项 | 实际结果 |
| --- | --- |
| 单片可拆臂布 | 复用 v01 搭合网格的原 UV、贴图和拓扑。原生导出和运行件核对得到 84 个去重顶点、164 个三角形，所有闭合实体网格边各连两面，整条布片通过独立组随前臂。镜像面序已验证。正、斜侧和高位实拍可看见布层，原袖口和屈肘区可见。深褐衣面上的布仍比参考局部更薄、更直。 |
| 扶臂和慢走 | 增加 `SupportArmDraft` 和 `SupportArmSlowWalkDraft`，前者 1.30 秒，后者 1.64 秒。慢走沿用原步态的腿与衣摆曲线，只伸长周期并取单独手臂姿态。Dora 实际跑动作为原地播放。原七段动作关键帧及 27 骨定义、绑定已读回确认。[实机取景和帧哈希](camera/CAPTURE.json) · [骨架和曲线](checks/VERIFIED_STRUCTURE.json) |
| 几何与净空 | 两侧分别核对七段原动作、两段新动作各 241 个时点。臂布仅与本侧暗布护腕和其内的前臂体积有交叠。新动作没有检测到双臂互穿、扶臂手穿入臂布、前臂穿入胸腰。双侧上袖均仍与肩衣相交，最大约 0.177 BB。对侧掌与布片最近顶点的距离约 0.42–0.48 BB，姿态是靠近扶护，手掌没有实际贴紧。[左侧](checks/SHIP_AUDIT_L.json) · [右侧](checks/SHIP_AUDIT_R.json) |
| 试件淘汰 | 首稿两个手掌互穿，布片穿入另一手及腰封。后一次试作手和布已分开，前臂仍小范围穿入胸衣。最终将肘部外摆方向向前调整，前臂离开胸衣。各文件保存了原始检查结果。[首稿](checks/prior/FIRST_AUDIT.json) · [中间稿](checks/prior/CHEST_AUDIT_L.json) |

使用本机 blockbench-model-bridge，先由已存在的 R1 装配套上独立薄布，再经 Blockbench 5.2.2 打开、取景和原生导出。通用结构脚本对两侧源返回成功，同时提示它只深查方块。布片是网格，闭合、权重和三角面验证见上述实际运行件的专项检查。项目的 R1 装配器当前只接方块 UV。试装网格是在原装配基础上用隔离脚本加挂，复用图集中空白的 64×64 区域。源人物原图块没有挪动，正式模块槽位为 TBD。

[构造脚本](rebuild/build-fit-v02.py)接收仓库绝对路径、新的 D 盘工作目录与 L 或 R，可带 bare 参数生成空袖对照。再运行[原生导出](../3D-SOL-003_v03/rebuild/export-wide.ps1)与[R1 打包](../3D-SOL-003_v03/rebuild/pack-wide.py)。左右各五项文件已从空目录复建并逐字节确认。[复建记录](checks/VERIFIED_REBUILD.json) · [归档 SHA-256](SHA256SUMS.txt)

正式角色、佩戴侧、与道具挂位互斥、动作切换、行走位移和剧情接入仍待项目确认。项目图板仍是候选，未取得团队批准及完整角色总览。该版本留在 D 盘本地。
