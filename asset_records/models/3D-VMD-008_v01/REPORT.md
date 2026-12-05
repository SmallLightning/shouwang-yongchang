# 3D-VMD-008 第三人称装备代理接入核对

2026-12-02 · TEAM-ASSET-001-B。按[建模任务](../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-vmd-008)核对[复用来源](SOURCE_REFERENCES.md)、[R1 骨架契约](../../standards/ASSET-BASE-001-R1/templates/skeleton-contract.json)和现有装备工作稿。四个装备模型共 13 个网格组，已逐组对照 BBMODEL 与 GLB 实际位置数据。弓、枪、刀盾三种兵的装配 GLB 均保持 27 个 R1 核心关节，逐骨核对了名称、父级及局部位置。装备与人物源和各自的 SHA-256 见[数据记录](SOURCE_GEOMETRY_DRAFT_v01.json)。

## 工作稿源几何

以下为现有视觉工作稿中的几何参照。BB 是模型在 Blockbench 中的编辑坐标，GLB 数值相对于表中实际网格组。R1 比例为 16 BB 等于 1 GLB 单位，源工作稿以 +Y 向上。几何轴记录源模型里的方向，正式使用的局部旋转仍由游戏线给定。

| 资产与组 | 实测几何参照 | 工作稿实拍 |
| --- | --- | --- |
| 3D-WPN-002 · `saber_grip` | 暖褐握段的几何中点 BB `(0, 3.2, 0)`，组内 GLB `(0, 0.2, 0)`，沿 Y。 | [总览](../3D-WPN-002_v01/previews/BLOCKBENCH_MAIN.png) |
| 3D-WPN-002 · `saber_scabbard` | 鞘口上缘中心 BB `(10.22, 22.45, 0)`，组内 GLB `(0.07625, 1.403125, 0)`。鞘组导出平移 `(0.5625, 0, 0)` 来自独立件的并排展示。 | [细节](../3D-WPN-002_v01/previews/BLOCKBENCH_DETAIL.png) |
| 3D-WPN-003 · `spear_pole` | 现稿为沿 Y 的独立直杆。双持点无源标定，保留 TBD。浅麻块作为视觉标记。 | [总览](../3D-WPN-003_v01/previews/BLOCKBENCH_MAIN.png) |
| 3D-WPN-004 · `bow_grip` | 深褐握段中点 BB `(-0.03, 16.1, 0)`，组内 GLB `(-0.001875, 1.00625, 0)`，沿 Y。 | [总览](../3D-WPN-004_v01/previews/BLOCKBENCH_MAIN.png) |
| 3D-WPN-007 · `rear_grip` | 横握柄主体中点 BB `(0.01, 6.7843, 1.45)`，组内 GLB `(0.000625, 0.4240187, 0.090625)`，沿 X。当前形制沿独立盾牌图。 | [背面](../3D-WPN-007_v01/previews/DORA_REAR.png) |

## 挂位证据与待验项

| 挂位 | 已核实的依据 | 正式接入所需 |
| --- | --- | --- |
| 手 | R1 有 `HandL`／`HandR`，导出中的父级及局部位置与契约一致。刀、弓、盾的握段源几何可定位。 | 获批装备版本、指定左右手、角色挂位和装备点之间的生产变换。长枪另需双持基准。用实际手型与持用动作查穿插。 |
| 背 | R1 有 `Chest`。弓箭手箭囊另有[静止、抬臂、步行取样](../3D-WPN-006_v01/REPORT.md#模型与试装)，记录了发束近接。 | 通用背挂正式节点、变换和卸装状态。按批准角色、装备和动作验收袖口、头发、背带及道具间隙。 |
| 腰 | R1 有 `Hips`，刀鞘为独立网格。 | 正式腰侧、变换、鞘姿和卸装。检查行走、转向、屈膝时的躯干、摆襟与腿侧。 |

[通用挂点 3D-SHR-016](../../../docs/3D_ASSET_CATALOG.md)仍由游戏线登记。手／背／腰的运行节点名、位置与旋转在本页均保留 TBD。当前预览为独立装备与既有箭囊试装证据。VMD-008 的正侧背顶、步行跟随及卸装，仍须在获批源和正式挂点到位后取证。成品审批沿用[团队审图入口](https://github.com/SmallLightning/shouwang-yongchang/issues/2#issuecomment-7335457184)。

Dora 1.10.2.17 的[挂接运行探针](runtime-attachment-v01/REPORT.md)已对四个 R1 装配稿取证。手、胸、髋和脚节点可识别且调用返回成功，数值探针和弓箭手可见标记均未呈现随动作跟随。正式装备接入仍需验证实际挂载路径和偏移。

[实体装备试景](runtime-attachment-v01/equipment-follow/REPORT.md)已在 R1 弓箭手上复验弓、箭囊和刀鞘。三个外置节点覆盖手、背、腰。Dora 同帧卸下与装回的截图逐像素复核，候选局部偏移与正式挂点仍分开记。

[长枪、盾牌实装](runtime-attachment-v01/spear-shield-follow/REPORT.md)补查两个实际角色、同姿卸装和源模型离散相交。正式双持、盾上举、同步刀盾和游戏线接入仍待确认。

[完整盾与破盾同一挂点切换](runtime-attachment-v01/shield-damage-swap/REPORT.md)以同版刀盾兵在 Dora 跑完五个机位的完整、破损、卸下和装回。候选挂点的控制点和展示包围盒重合。步行后斜视一组仍无法识别盾缺口，正式镜头下需复验。

[v04 三兵种直行持具与刀鞘复验](runtime-attachment-v01/equipped-walk-v04/REPORT.md)找到原刀鞘挂位与右臂横穿。只后移会与箭囊横穿，外移加后移的试景挂位在 v03、v04 各 481 个姿态中未检出非握持表面横穿。正式挂扣、离腰距离和动作覆盖待复验。
