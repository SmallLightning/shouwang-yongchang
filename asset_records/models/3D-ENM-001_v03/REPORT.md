# 3D-ENM-001 基础敌方近战兵 v03 左髋带环净空

以 [v02](../3D-ENM-001_v02/REPORT.md) 为基线，用本机 Blockbench Model Bridge 修正左髋的工具环系带、工具环和第二件工具挂片。保留 [候选配饰板](../3D-ENM-001_v01/REFERENCE_DETAIL_ACCESSORIES_DRAFT_v01.png) 以及 v02 的左髋方案。局部净空检查通过。整件外观、正式挂位和游戏线接入仍待验收。

![交臂动作起始处的 Blockbench 原生视口](POUCH_COMPARISON.png)

三个配件的改动均为小位移，最大单轴为 0.14 Blockbench 单位。首轮按每段 121 个点挑选位置，最终复验发现系带在交臂开始和结束各有一个重叠时点。改用 481 点搜索后，系带沿源 X 向内调整 0.04，工具环位移为 (0.04, 0.10, 0.14)，第二件挂片位移为 (0.04, 0, 0.04)。数值见 [POUCH_PLAN.json](POUCH_PLAN.json)。

| 检查项 | v02 | v03 |
| --- | ---: | ---: |
| 步行中手臂与左髋配件相交的时点 | 14 | 0 |
| 步行中腿部与左髋配件相交的时点 | 6 | 0 |
| 交臂中手臂与左髋配件相交的时点 | 14 | 0 |
| 深屈腿部与左髋配件相交的时点 | 0 | 0 |

八段动作及诊断姿势各取 481 点，共 **3,848 个采样姿势**。核对范围覆盖左髋配件与手、手臂及腿部。九件左髋配件在所有采样点均有连接路径到主腰带。见[摘要](RESULTS.json)及[定向方块相交原始记录](checks/CANDIDATE.json)。

## 交付与复现

- [Blockbench 工程](assembly/model.bbmodel)、[原生 GLB](native/character.glb)、[R1 运行 GLB](assembly/character.glb)以及[可单独采集的服装模块](modules/enm001_outfit/3/module.json)已归档。Blockbench 5.2.2 原生打开、导出并拍摄视口。Dora 同机位实拍 16 张。骨骼绑定、8 段动画轨道、图集及其他 111 个方块与 v02 一致。
- [构建脚本](rebuild/build-pouch.py)接收仓库、D 盘临时工作目录和 [位移清单](TRANSFORMS.json)。重建输出的九项 SHA-256 与归档物一致，见[重建校验](REBUILD.json)。[验证器](verify-pouch.py)复核模型结构、运动记录和同版截图。
- 工具组正式侧别、胸片材质和成品视觉仍由团队复核。本版保存在 D 盘项目工作树，供局部动作验收。
