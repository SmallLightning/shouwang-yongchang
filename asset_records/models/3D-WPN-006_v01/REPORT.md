# 3D-WPN-006 箭囊建模工作稿

2026-12-02 · v01 · TEAM-ASSET-001-B。采用[独立候选参照 v02](REFERENCE_DRAFT_v02.png) 与[弓箭手总览 v02](../3D-SOL-001_v01/REFERENCE_MAIN_DRAFT_v02.png)。团队造型审图与游戏线接口仍分别记录。

## 模型与试装

- 独立 Generic 模型以囊底中心为编辑原点，+Y 向上，编辑时竖放看开口，源正面与正式运行方位留 TBD。
- 囊体、浅麻带和五组可见箭尾占位各自分组。囊体具中空袋口、阶梯口缘和暗皮褐分层。侧面留出背带与袋身之间的可见空隙。
- 试装在弓箭手工作稿的副本中进行。替换为本件囊体与箭尾占位，保留角色原有背带。按角色左肩至右腰摆放。此次摆位仅用于观察，正式背部挂点、W×H×D、碰撞和运行路径均为 TBD。

## 实际检查

| 检查 | 结果 |
| --- | --- |
| Blockbench | 原生验证返回 0 错误、0 警告。文件回读为 62 个方块，分布为囊体 35、背带 12、箭尾占位 15。修正两段带体造成的 8 组同向共面，重新审计保存版本为 0 组。 |
| 实拍 | [带箭尾](previews/3D-WPN-006_FULL_DRAFT_v01.png)、[空囊](previews/3D-WPN-006_EMPTY_DRAFT_v01.png)、[背侧](previews/3D-WPN-006_REAR_DRAFT_v01.png) 均来自 Blockbench。空囊帧关闭箭尾部件，可观察真实内壁与开口。 |
| 人物试装 | [静止](previews/3D-WPN-006_FIT_REST_DRAFT_v01.png)、[抬臂](previews/3D-WPN-006_FIT_RAISE_DRAFT_v01.png)、[步行](previews/3D-WPN-006_FIT_WALK_DRAFT_v01.png)。抬臂与步行取 0.5 秒单帧。后续需测试独立带体接入、连续姿态、转身以及发束和袖口的动态避让。 |
| GLB 草案 | 从 Blockbench 原生 glTF 按三组刚体合批。回读为 1,488 顶点、744 三角形、3 个独立网格、1 张内嵌 128×128 PNG。内嵌贴图与配色原图像素一致，Dora 独立试景通过，见下节。 |

## 独立预审

可继续使用为建模工作稿。空囊可见口缘、内壁和空腔，东／西侧均可见背带留空。三张试装取样帧未见明显大块穿插，部分机位中左肩箭尾距发束较近或轮廓遮叠。后续需核对独立带体上身、连续弯臂与转身后的避让。

## Dora 独立试景

Dora SSR 1.10.2.17 实际加载本版 [3D-WPN-006_quiver_DRAFT_v01.glb](3D-WPN-006_quiver_DRAFT_v01.glb)。试景内静止底部 Y 约为零。检查绑定、正式碰撞和运行集成仍按游戏线与团队验收。

[实机图、运行值与输入哈希](../../../tasks/TEAM-ASSET-001/B/dora-preview-v01/REPORT.md)

## 文件校验

| 文件 | SHA-256 |
| --- | --- |
| [3D-WPN-006_quiver_DRAFT_v01.bbmodel](3D-WPN-006_quiver_DRAFT_v01.bbmodel) | `4fcebc9b08a1fdfaae19c010d599f08e8c9314e73d8efee7d0ca1c25728faf09` |
| [3D-WPN-006_quiver_DRAFT_v01.glb](3D-WPN-006_quiver_DRAFT_v01.glb) | `36e943fd00c9544a404d2539185bfee131480dc337574e9d4dd265b7208b942b` |
| [3D-WPN-006_palette_DRAFT_v01.png](3D-WPN-006_palette_DRAFT_v01.png) | `25fa5e0729ad5121108c565d80161638ffc7aeea1acef037e96b53e3aae02545` |
| [3D-WPN-006_EMPTY_DRAFT_v01.png](previews/3D-WPN-006_EMPTY_DRAFT_v01.png) | `ef46958b667ca0778c0aa5777cbe9600886eb7e76f285ea7ba057db7c857fa42` |
| [3D-WPN-006_FIT_RAISE_DRAFT_v01.png](previews/3D-WPN-006_FIT_RAISE_DRAFT_v01.png) | `ac6fcec5e95bbf1fddf59127b9ba45f67d9884bf6787b3688894b77bc671f180` |
| [3D-WPN-006_FIT_REST_DRAFT_v01.png](previews/3D-WPN-006_FIT_REST_DRAFT_v01.png) | `ac8ef165969a315c9d246b35d47e63c28da55f219267c77e3c552f8f991d156a` |
| [3D-WPN-006_FIT_WALK_DRAFT_v01.png](previews/3D-WPN-006_FIT_WALK_DRAFT_v01.png) | `ee449aecf6ead08bf52eea5db68f76fdc53bff8476d7d70432b10f15735a132d` |
| [3D-WPN-006_FULL_DRAFT_v01.png](previews/3D-WPN-006_FULL_DRAFT_v01.png) | `862f8f1e128f670f1c44903e40ec76af9a898481ec586df1f7bdf9f157a18665` |
| [3D-WPN-006_REAR_DRAFT_v01.png](previews/3D-WPN-006_REAR_DRAFT_v01.png) | `a09c8eebd4295e26418f851459d0ed96bcc685005dfae387ce65d20261ba07c2` |

[空满对照与五件换用试景](full-quiver-check-v01/REPORT.md)保留本版原占位外观，并记录五件独立候选模型在原占位位置发生的两组尾羽交叠。

[五箭满囊试装 v02](full-quiver-check-v02/REPORT.md)微调平面槽位，消除了前一试景的两组尾羽交叠，并保留原箭囊和五支箭的高低关系。

[满载动态佩戴试景](quiver-wear-motion-v01/REPORT.md)在原弓箭手上复验五支箭、囊体和背带，覆盖抬臂、屈臂、转头、同相位转身与步行取样。

[v04 满囊与 C4 弓联检](v04-full-quiver-v01/REPORT.md)补查同载步态、原编队和同姿空满。0.250 挂位的取样穿插筛查通过，正面图仍缺候选图的跨胸带视觉，佩戴外观预审未通过。
