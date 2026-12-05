# 3D-ENM-001 基础敌方近战兵 v09 裤腿与小腿裹布

**建模候选，整体外观未通过。** 基于 [v08](../3D-ENM-001_v08/REPORT.md) 调整膝口收幅，加入分层裹布。取 [整身设计稿 v02](../3D-ENM-001_v01/REFERENCE_MAIN_DRAFT_v02.png) 对照。

![总览设计稿与两版 Dora 站姿对照](TROUSER_COMPARISON.png)

| 核对项 | 实测 |
| --- | --- |
| 裤腿与裹布 | 两侧裤脚收口各从 3.11 收到 2.54 BB，小腿正侧能辨认灰褐色布圈。参考的裤腿更鼓，裹布褶量及背面明暗还有差距。[几何计划](TROUSER_PLAN.json) · [动作对照](TROUSER_MOTION.png) |
| 编辑与导出 | Blockbench 5.2.2 原生打开并导出。版本共有 297 个方块，267 个与 v08 逐项相同，动画与图集一致。[源文件](assembly/model.bbmodel) · [原生记录](native/EXPORT.json) · [结构](checks/STRUCTURE.json) |
| 动作与净空 | 八段动作与诊断姿态各采样 481 次。以 v08 对应体块为基线，所测非衣装叠合接触未检出新增采样点或超过 0.001 BB 的新增峰值穿插深度。新垂片与髋袋对受保护部位的复查无穿插。旧衣摆既有相交仍存在。[逐段差异](checks/REGRESSION.json) · [垂片复查](checks/APRON_RECHECK.json) · [髋袋复查](checks/POUCH_RECHECK.json) |
| 运行帧 | Dora 实际载入两版 GLB。站姿、步行、单膝、深屈和战姿各四机位，共 40 帧。[帧日志](camera/DORA_STDOUT.txt) · [GLB 哈希](camera/ACTION_INPUTS.json) |

整体轮廓、材质和正式接入待审。髋带正式侧别与胸片材质仍按项目任务卡确认。
