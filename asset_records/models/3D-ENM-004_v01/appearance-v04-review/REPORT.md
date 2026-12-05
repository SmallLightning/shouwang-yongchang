# 3D-ENM-004 敌方将领 · 外观修订候选 v04

按[总览设计 v01](../REFERENCE_MAIN_DRAFT_v01.png)、[头脸细节](../REFERENCE_DETAIL_HEAD_HAIR_DRAFT_v01.png)和[腰封修订图 v02](../REFERENCE_DETAIL_SASH_DRAFT_v02.png)，复核[外观和动作 v03](../coat-motion-v03/REPORT.md)的比例差异。团队参考图及美术验收待回执。

[静态三方对照](DESIGN_V03_V04.png) · [Blockbench](model.bbmodel) · [蒙皮导出](character.glb)

## 造型修订

- 缩小头部在整体剪影中的比例，补头巾后结和后颈发量，拉长两根巾尾。
- 加宽灰色交领，补肩袖连接、肘部和袖层过渡，勾出手指末端。
- 衣摆向外展开成较接近设计稿的轮廓，收窄正面开衩。腰封正背延续同一角色左腰高点，左前垂条加宽、提亮并做搭接，背面保留开衩。
- 余差包括脸部立体度、手指分节、袖口斜褶和长衣侧面的层次。对照图将模型缩放到同一图面高度。GLB 静止网格高度由 2.16566 降至 2.03544，约 6%。正式尺寸和碰撞仍属待定。

## 技术复验

- Blockbench 5.2.2 打开修订版，0 错误、0 警告。151 个方块。R1 打包回读 27 骨、3,624 顶点。源工程八段动作、各组和骨轴数据与 v03 一致。
- 两版采用 121 个均匀采样点的刚性方块相交测试。v03 → v04 累计相交方块对为 Walk 0 → 0、DeepBend 107 → 99、BendKnee 132 → 7。[v04 逐相位记录](CLEARANCE.json)。
- Dora 1.10.2.17 实际加载同哈希 GLB，站姿脚底 Y=0，截取 Idle 0.261489、Walk 0.350001 和 BendKnee 0.500001 秒。[实拍](DORA_APPEARANCE.png) · [日志](DORA_ENGINE.txt) · [复跑脚本](dora-appearance.lua)
- 本次 v04 是可编辑外观候选。模型肩袖轮廓、头肩比例、侧视巾尾和手脸裤靴层次仍有明显差距，模块回写和团队美术验收待完成。

复生脚本 [revise-enm004-visual.py](revise-enm004-visual.py) 从 v03 BBMODEL 生成该版，运行时传入源文件和输出文件路径。[校验值](SHA256.txt)
