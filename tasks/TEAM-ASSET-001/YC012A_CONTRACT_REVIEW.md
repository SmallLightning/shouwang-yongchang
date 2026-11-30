# YC-012A 灰模规格与 TEAM-ASSET-001 对照

[逐实例机读规格](YC012A_TEAM_CONTRACT.json) · [258 项规划契约](ASSET_CONTRACT_CANDIDATE.json) · [地图与灰模基准](BASELINES.md)

## 怎么查当前替换规格

1. 在下方按目录 ID 搜索对应资产。用机读表的 `byAsset[资产ID]` 找原始槽名。
2. 用 `building_instances[建筑实例]` 查本地结构 W×H×D、门洞、屋顶接口、占地及通行。用 `visual_variants[variant]` 查每网格 WHD、AABB、单位、局部原点与正面。用 `visual_instances` 查各实例摆位、转角、可见部件角色、交互与碰撞引用。
3. 用 `mapBindings` 查道路、水域、桥和碰撞多边形，用 `story_targets` 和 `trigger_bindings` 查接近点及任务步号。保持每个变体的差异、元件关系和运行逻辑。同尺寸实例可复用资产源，逻辑配置逐实例保留。

| 数据状态 | 怎样使用 |
| --- | --- |
| 当前运行规格 | 38 个目录 ID、224 个视觉槽、21 个建筑实例、9 个接近点的当前登记值，供同槽替换。已证明的行为按每项的实例证据记录。 |
| 暂定灰模值 | 占位物的轮廓、体型和站位可用于配合当前试景，正式视觉和接入仍须验收。全部尺寸保留原值。 |
| 历史或造型待确认 | 建筑外观、服饰、器形和材料按任务卡与审图。相机当前可看见屋顶、门窗开合与近墙显隐，配合对应角色的独立部件。 |
| 未登记、未实测 TBD | 其余 220 条沿用团队原规划。不存在的窗洞、握点、船接头、独立模块或接口按待审核处理。 |

当前 1H 是游戏成人标尺。世界 +Y 向上，模型正面为 +Z。结构 WHD、网格 AABB 和逻辑走带/碰撞是三组数据。地形、河道、道路、桥的部分网格已烘入世界 X/Z，不能重新居中。普通替换校验每轴 AABB 两端误差严格小于 0.012H。源模型不符时，当前逻辑回退灰模。主角测试 GLB 另走含冠高度归一。美术组保持 1H、地图和角色逻辑接口，变更由游戏线和负责人确认。

## 来源及证据范围

源归档 HEAD `740cb3459ae0830b3df0b9b0d0449ac7d3319c21`，契约 v1 原件 SHA-256 为 `76b9a8b1236966ef883e1761b11baedd8c6d135344a16e518effbbdbf89c0eb4`。YC-012A 报告用提交 `e2159adfd99f1fe64ac196b82cdbc6fd7150c482` 在 Dora 1.10.2.10 实跑。本轮逐字节核对原件及文件哈希，并核对原契约序列化与运行注册表一致。实跑替换仅覆盖交粮木箱和南岸 01 八件，其余记录用注册值或报告中明示的实测范围。原始模型路径、日志和截图留在原游戏线，团队数据保留几何与接口。

## 局部冻结

| 涉及接口 | 可继续 | 暂停及确认方 |
| --- | --- | --- |
| [木箱编号复用](#3d-fur-005) | 做 `cargo-crate`，0.62×0.48×0.44H，底部中心。两个明确为箱件的代理可各自对照。 | 当前同 ID 底下的 17 个非箱槽保留原占位，禁止套木箱。原槽名见 `interface_freezes.boxed_as_FUR005`。游戏线定正式 ID，Koi7及 zzzkf 联核模型与分工。 |
| [成人母体的两种剧情身份](#3d-npc-009) | 柯 做可复用 1H 成人母体。 | `keeper` 与 `scout` 的角色成品、正式 ID 与视觉绑定待游戏线、浮风、泠朔和 柯 核对。保留现有坐标与触发。 |
| [规划建筑与实例](#3d-res-001) | 同槽沿现登记值。独栋为 6.2×3.72×4.8H，门洞 1.04×1.52H。 | 旧独栋均衡为 3.2×2.86×2.57H、门洞 1.02×1.48H。例图继续作造型对照。其他有旧族候选的条目也保留原样。统一正式规格由游戏线、浮风、泠朔和Koi7确认。 |
| [窗扇与开洞](#3d-det-007) | 准备独立窗扇，按登记位置、Y 轴及 +90° 开合做预览。 | 实测窗扇视觉转动，真正墙洞及窗碰撞未覆盖。Koi7与游戏线核对所需窗框、净空及碰撞。 |
| [入口代理与泥路](#3d-rod-002) | 用现有入口带准备色材与地片试样。 | `doorways` 合并了实际入口网格。Jasmine 与游戏线确认通用泥路、各入口净宽、组件化和接头。 |

## 38 项逐一对照

- **A**　[3D-NPC-005](#3d-npc-005) · [3D-NPC-007](#3d-npc-007) · [3D-NPC-006](#3d-npc-006) · [3D-NPC-009](#3d-npc-009) · [3D-NPC-001](#3d-npc-001) · [3D-NPC-002](#3d-npc-002) · [3D-NPC-008](#3d-npc-008) · [3D-NPC-003](#3d-npc-003)
- **C**　[3D-MIL-001](#3d-mil-001) · [3D-RES-003](#3d-res-003) · [3D-RES-005](#3d-res-005) · [3D-DET-007](#3d-det-007) · [3D-RES-001](#3d-res-001) · [3D-HAL-001](#3d-hal-001) · [3D-PRD-003](#3d-prd-003) · [3D-PRD-001](#3d-prd-001) · [3D-COM-003](#3d-com-003) · [3D-COM-001](#3d-com-001) · [3D-COM-002](#3d-com-002) · [3D-PRD-002](#3d-prd-002)
- **D**　[3D-TER-001](#3d-ter-001) · [3D-WAT-001](#3d-wat-001) · [3D-WAT-004](#3d-wat-004) · [3D-TER-002](#3d-ter-002) · [3D-TER-006](#3d-ter-006) · [3D-ROD-001](#3d-rod-001) · [3D-ROD-002](#3d-rod-002) · [3D-PRD-004](#3d-prd-004) · [3D-ROD-003](#3d-rod-003) · [3D-ROD-004](#3d-rod-004)
- **E**　[3D-FUR-001](#3d-fur-001) · [3D-FUR-003](#3d-fur-003) · [3D-FUR-005](#3d-fur-005) · [3D-FUR-004](#3d-fur-004) · [3D-FUR-002](#3d-fur-002) · [3D-FUR-008](#3d-fur-008) · [3D-FUR-007](#3d-fur-007)
- **浮风本人**　[3D-CHR-001](#3d-chr-001)

<a id="3d-ter-001"></a>
### 3D-TER-001 · 草地地面

- **现有接口**　1 个视觉槽、1 组网格 W×H×D。land 为 MAP-007 C 整图基底，WHD 为地图网格包围盒而非铺块规格。保留接地范围、洞和地平面关系。
- **实例**　`land`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　单块拼接边、草皮厚度与植被密度待审。
- **R1 对照**　3D 资产总目录 v0.2 / 第一章与任务卡。R1 未单列该项已确认运行尺寸。

<a id="3d-wat-001"></a>
### 3D-WAT-001 · 河面

- **现有接口**　1 个视觉槽、1 组网格 W×H×D。river 为整河水面，当前视觉 Y=-0.095H。水域行走边界依 water 减两桥走廊。
- **实例**　`river`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　水材质、河面纹样、阶段涟漪及船体吃水另核。
- **R1 对照**　MAP-003 v02 / MAP-007 C / D031、D035。R1 未单列该项已确认运行尺寸。

<a id="3d-wat-004"></a>
### 3D-WAT-004 · 自然河岸

- **现有接口**　1 个视觉槽、1 组网格 W×H×D。bank 为整段岸面，视觉 Y=-0.006H。实际水岸边界随 mapBindings。
- **实例**　`bank`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　拆成正式岸件后的段长和坡段形制待游戏线配套确认。
- **R1 对照**　MAP-003 v02 / MAP-007 C / D031、D035。R1 未单列该项已确认运行尺寸。

<a id="3d-ter-002"></a>
### 3D-TER-002 · 泥土地面

- **现有接口**　14 个视觉槽、14 组网格 W×H×D。14 个不同开地实例，各留包围盒；视觉地片范围分开。
- **实例**　`north-kitchen-garden`, `north-meeting`, `north-shade`, `south-garden`, `south-well`, `market-bridge-plaza`, `market-services`, `ancestral-assembly`, `ancestral-plant`, `yard-sparse`, `smith-material`, `dock-load`, `survey-open`, `granary-turn`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　独立泥地拼件尺寸、车辙和细节待审，开地实例范围不能当统一铺块。
- **R1 对照**　3D 资产总目录 v0.2 / 第一章与任务卡。R1 未单列该项已确认运行尺寸。

<a id="3d-mil-001"></a>
### 3D-MIL-001 · 乡兵校场

- **现有接口**　1 个视觉槽、1 组网格 W×H×D。yard-drill-square 有现有边界与集结用途，校场接近与演练已进入候选流程。
- **实例**　`yard-drill-square`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　成品栏位、阵列立足区细分和训练器摆位另审。
- **R1 对照**　MAP-003 v02 / MAP-007 C / D031、D035。R1 未单列该项已确认运行尺寸。

<a id="3d-ter-006"></a>
### 3D-TER-006 · 农田

- **现有接口**　2 个视觉槽、2 组网格 W×H×D。farm-fields-01 与 02 有不同田界和视觉包围盒；保留垄条和走道的接口分工。
- **实例**　`farm-fields-01`, `farm-fields-02`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　成品垄块、采后版本和作物范围待核。
- **R1 对照**　3D 资产总目录 v0.2 / 第一章与任务卡。R1 未单列该项已确认运行尺寸。

<a id="3d-rod-001"></a>
### 3D-ROD-001 · 石板路

- **现有接口**　1 个视觉槽、1 组网格 W×H×D。streets 是合并的道路几何切去水域而成的视觉网格，实际各路宽边界读 roadBands。
- **实例**　`streets`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　拼接板长宽、石板排样和路缘收头待审。
- **R1 对照**　MAP-003 v02 / MAP-007 C / D031、D035。R1 未单列该项已确认运行尺寸。

<a id="3d-rod-002"></a>
### 3D-ROD-002 · 泥路

- **现有接口**　1 个视觉槽、1 组网格 W×H×D。doorways 是 22 条建筑入口通道的合并视觉代理；未给逐条普通泥路成品规格。
- **实例**　`doorways`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　可按通道轮廓做样片。单条泥路模块、净宽与其 ID 映射由 D 和游戏线确认。
- **R1 对照**　MAP-003 v02 / MAP-007 C / D031、D035。R1 未单列该项已确认运行尺寸。

<a id="3d-prd-004"></a>
### 3D-PRD-004 · 码头设施

- **现有接口**　1 个视觉槽、1 组网格 W×H×D。berth 是泊位平面，当前网格 8.51776×0×4.11202H、表面 Y=0.022H。场景实际通行仍用地图逻辑。
- **实例**　`berth`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　厚甲板、踏步、系绳和船对接坐标待核。C 的装卸棚另见 3D-COM-003。
- **R1 对照**　MAP-003 v02 / MAP-007 C / D031、D035。R1 未单列该项已确认运行尺寸。

<a id="3d-rod-003"></a>
### 3D-ROD-003 · 主石桥

- **现有接口**　1 个视觉槽、1 组网格 W×H×D。main_bridge 通过实走，保持两岸接头、通行多边形和原桥坡。现网格含边柱，包围盒 18.50188×0.46×22.6139H。
- **实例**　`main_bridge`。
- **证据**　已记该项相关原候选实跑范围，精确槽和行为见机读表。
- **待确认**　桥拱、材质和正式护边待审。不要将网格包围盒当桥板净宽。
- **R1 对照**　MAP-003 v02 / MAP-007 C / D031、D035。R1 未单列该项已确认运行尺寸。

<a id="3d-rod-004"></a>
### 3D-ROD-004 · 次级便桥

- **现有接口**　1 个视觉槽、1 组网格 W×H×D。second_bridge 通过实走，保留独立桥走廊及坡线；当前包围盒 16.59281×0.46×18.3551H。
- **实例**　`second_bridge`。
- **证据**　已记该项相关原候选实跑范围，精确槽和行为见机读表。
- **待确认**　木板/梁等造型与真实桥板净宽、接岸方式分别核对。
- **R1 对照**　MAP-003 v02 / MAP-007 C / D031、D035。R1 未单列该项已确认运行尺寸。

<a id="3d-res-003"></a>
### 3D-RES-003 · 院落民居

- **现有接口**　13 个视觉槽、9 组网格 W×H×D。两座院宅主体分别校对结构净高、位置和朝向；同 ID 还有 north-court-home-boundary 院围网格，按不同几何部件读取。
- **实例**　`north-court-home-01_floor`, `north-court-home-01_front`, `north-court-home-01_rear`, `north-court-home-01_left`, `north-court-home-01_right`, `north-court-home-01_roof`, `north-court-home-02_floor`, `north-court-home-02_front`, `north-court-home-02_rear`, `north-court-home-02_left`, `north-court-home-02_right`, `north-court-home-02_roof`, `north-court-home-boundary`。关联建筑 `north-court-home-01`, `north-court-home-02`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　族样片是单体对照，院落通行、围墙接口和正式门窗另审。
- **R1 对照**　原 R1 尺寸候选及来源保存在机读表的 `previous_planning_values`。同槽按当前实例。

<a id="3d-res-005"></a>
### 3D-RES-005 · 住宅模块套件

- **现有接口**　9 个视觉槽、7 组网格 W×H×D。9 个实例是独立门扇，门 QA 使用局部铰链作原点，实跑部分建筑+南岸门替换。
- **实例**　`north-court-home-01_door`, `north-court-home-02_door`, `north-house-01_door`, `ancestral-main_door`, `smith-main_door`, `market-row-01_door`, `market-row-02_door`, `south-house-01_door`, `granary-main_door`。关联建筑 `north-court-home-01`, `north-court-home-02`, `north-house-01`, `ancestral-main`, `smith-main`, `market-row-01`, `market-row-02`, `south-house-01`, `granary-main`。
- **证据**　原报告覆盖其中的同槽替换。覆盖到的具体槽列在机读表。
- **待确认**　R1 建筑套件大于本 ID 的游戏使用范围。墙、屋顶和通用拼件仍按相应建筑和母版约定。
- **R1 对照**　MAP-003 v02 / MAP-007 C / D031、D035。R1 未单列该项已确认运行尺寸。

<a id="3d-det-007"></a>
### 3D-DET-007 · 活动窗扇及开闭状态

- **现有接口**　9 个视觉槽、7 组网格 W×H×D。9 个实例是可旋转窗扇，Y 轴旋转 +90°；源局部簇从 +X 伸出，按所在建筑实际位置接。
- **实例**　`north-court-home-01_window`, `north-court-home-02_window`, `north-house-01_window`, `ancestral-main_window`, `smith-main_window`, `market-row-01_window`, `market-row-02_window`, `south-house-01_window`, `granary-main_window`。关联建筑 `north-court-home-01`, `north-court-home-02`, `north-house-01`, `ancestral-main`, `smith-main`, `market-row-01`, `market-row-02`, `south-house-01`, `granary-main`。
- **证据**　原报告覆盖其中的同槽替换。覆盖到的具体槽列在机读表。
- **待确认**　墙后真实窗洞、窗框、净空和单独碰撞待审。窗扇能开与墙洞验收分别记录。
- **R1 对照**　MAP-003 v02 / MAP-007 C / D031、D035。R1 未单列该项已确认运行尺寸。

<a id="3d-fur-001"></a>
### 3D-FUR-001 · 桌子

- **现有接口**　3 个视觉槽、2 组网格 W×H×D。三个桌类灰模有不同高宽深，含所属建筑和碰撞形状。
- **实例**　`north-court-home-01-guest-table`, `north-house-01-table`, `south-house-01-table`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　各桌造型及桌下椅凳净区待确认，别合并三处摆位。
- **R1 对照**　3D 资产总目录 v0.2 / 第一章与任务卡。R1 未单列该项已确认运行尺寸。

<a id="3d-fur-003"></a>
### 3D-FUR-003 · 床

- **现有接口**　5 个视觉槽、3 组网格 W×H×D。5 个床位灰模具独立位置、占地和网格尺寸，部分同尺寸可复用源模型。
- **实例**　`north-court-home-01-bed`, `north-house-01-bed`, `market-row-01-bed`, `market-row-02-bed`, `south-house-01-bed`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　褥面、床头和使用动作接口仍待审。
- **R1 对照**　3D 资产总目录 v0.2 / 第一章与任务卡。R1 未单列该项已确认运行尺寸。

<a id="3d-fur-005"></a>
### 3D-FUR-005 · 木箱 v01 样板

- **现有接口**　20 个视觉槽、14 组网格 W×H×D。20 个登记中 cargo-crate 已实跑替换，保留 0.62×0.48×0.44H 与交粮点。另有两个明确 crate 占位。其余 17 个槽登记为粮袋、陶罐、隔断、供桌或炉座。
- **实例**　`north-court-home-02-supply`, `north-house-01-pot`, `north-house-01-divider-w-rear`, `north-house-01-divider-w-front`, `north-house-01-divider-e-rear`, `north-house-01-divider-e-front`, `ancestral-main-rear-table`, `smith-main-forge`, `smith-main-stock`, `dock-landing-dock-crates`, `market-row-01-chest`, `market-row-02-chest`, `south-house-01-pot`, `south-house-01-divider-w-rear`, `south-house-01-divider-w-front`, `south-house-01-divider-e-rear`, `south-house-01-divider-e-front`, `granary-main-grain-west`, `granary-main-grain-east`, `cargo-crate`。
- **证据**　原报告覆盖其中的同槽替换。覆盖到的具体槽列在机读表。
- **待确认**　冻结把木箱成品批量绑入这 17 个非箱槽。由游戏线核 ID，C/E 核对应模型与接口。先做 cargo-crate 和按本体归类的箱件。
- **R1 对照**　原 R1 尺寸候选及来源保存在机读表的 `previous_planning_values`。同槽按当前实例。

<a id="3d-res-001"></a>
### 3D-RES-001 · 普通独栋民居

- **现有接口**　36 个视觉槽、4 组网格 W×H×D。普通独栋按实例结构 6.2×3.72×4.8H、门洞 1.04×1.52H、屋顶锚 [0,2.72,0]H。南岸 01 八部件实跑替换。
- **实例**　`north-house-01_floor`, `north-house-01_front`, `north-house-01_rear`, `north-house-01_left`, `north-house-01_right`, `north-house-01_roof`, `north-house-02_floor`, `north-house-02_front`, `north-house-02_rear`, `north-house-02_left`, `north-house-02_right`, `north-house-02_roof`, `north-house-03_floor`, `north-house-03_front`, `north-house-03_rear`, `north-house-03_left`, `north-house-03_right`, `north-house-03_roof`, `south-house-01_floor`, `south-house-01_front`, `south-house-01_rear`, `south-house-01_left`, `south-house-01_right`, `south-house-01_roof`, `south-house-02_floor`, `south-house-02_front`, `south-house-02_rear`, `south-house-02_left`, `south-house-02_right`, `south-house-02_roof`, `south-house-03_floor`, `south-house-03_front`, `south-house-03_rear`, `south-house-03_left`, `south-house-03_right`, `south-house-03_roof`。关联建筑 `north-house-01`, `north-house-02`, `north-house-03`, `south-house-01`, `south-house-02`, `south-house-03`。
- **证据**　原报告覆盖其中的同槽替换。覆盖到的具体槽列在机读表。
- **待确认**　R1 建筑比例只供造型对照。外廊、檐口披覆和共用开间另审，冻结混用不同基线的工程值。
- **R1 对照**　原 R1 尺寸候选及来源保存在机读表的 `previous_planning_values`。同槽按当前实例。

<a id="3d-fur-004"></a>
### 3D-FUR-004 · 柜子

- **现有接口**　4 个视觉槽、2 组网格 W×H×D。4 个柜位分 wardrobe 和 storage 两种包围盒、碰撞与摆位。
- **实例**　`north-house-01-wardrobe`, `north-house-01-storage`, `south-house-01-wardrobe`, `south-house-01-storage`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　开门活动轴、开门净区未定义，先按固定摆件规格。
- **R1 对照**　3D 资产总目录 v0.2 / 第一章与任务卡。R1 未单列该项已确认运行尺寸。

<a id="3d-fur-002"></a>
### 3D-FUR-002 · 椅凳

- **现有接口**　6 个视觉槽、2 组网格 W×H×D。单凳及宗祠席凳共有 6 槽，按不同占地/高度交，检查与桌和通行区。
- **实例**　`north-house-01-stool-west`, `north-house-01-stool-east`, `ancestral-main-west-seats`, `ancestral-main-east-seats`, `south-house-01-stool-west`, `south-house-01-stool-east`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　坐姿和椅凳交互属后续核对。
- **R1 对照**　3D 资产总目录 v0.2 / 第一章与任务卡。R1 未单列该项已确认运行尺寸。

<a id="3d-fur-008"></a>
### 3D-FUR-008 · 灶台

- **现有接口**　2 个视觉槽、1 组网格 W×H×D。两座住宅灶台同样的灰模包围盒，保留各自摆位和碰撞。
- **实例**　`north-house-01-cookstove`, `south-house-01-cookstove`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　炉口、器皿挂点和灶火效果待批准。
- **R1 对照**　3D 资产总目录 v0.2 / 第一章与任务卡。R1 未单列该项已确认运行尺寸。

<a id="3d-hal-001"></a>
### 3D-HAL-001 · 王氏宗祠

- **现有接口**　6 个视觉槽、4 组网格 W×H×D。宗祠主殿 8.3×4.38×5.75H，门洞 1.92×1.90H，当前阶段有门、窗和室内揭顶。
- **实例**　`ancestral-main_floor`, `ancestral-main_front`, `ancestral-main_rear`, `ancestral-main_left`, `ancestral-main_right`, `ancestral-main_roof`。关联建筑 `ancestral-main`。
- **证据**　已记该项相关原候选实跑范围，精确槽和行为见机读表。
- **待确认**　正式宗祠措形和题字待批。整个院落及堂内席位沿各自接口。
- **R1 对照**　原 R1 尺寸候选及来源保存在机读表的 `previous_planning_values`。同槽按当前实例。

<a id="3d-prd-003"></a>
### 3D-PRD-003 · 农具棚

- **现有接口**　18 个视觉槽、4 组网格 W×H×D。三个棚共 18 槽，结构 WHD 相同但朝向、坐标及各部件独立。当前为开敞棚，无活动门窗。
- **实例**　`yard-tool_floor`, `yard-tool_front`, `yard-tool_rear`, `yard-tool_left`, `yard-tool_right`, `yard-tool_roof`, `survey-tool_floor`, `survey-tool_front`, `survey-tool_rear`, `survey-tool_left`, `survey-tool_right`, `survey-tool_roof`, `farm-tool_floor`, `farm-tool_front`, `farm-tool_rear`, `farm-tool_left`, `farm-tool_right`, `farm-tool_roof`。关联建筑 `yard-tool`, `survey-tool`, `farm-tool`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　开门版本、新围板或扩大净空由游戏线核。
- **R1 对照**　MAP-003 v02 / MAP-007 C / D031、D035。R1 未单列该项已确认运行尺寸。

<a id="3d-prd-001"></a>
### 3D-PRD-001 · 铁匠铺

- **现有接口**　6 个视觉槽、4 组网格 W×H×D。铁匠铺 4.9×3.21×4.65H，门洞 1.46×1.65H；已有剧情接近节点。
- **实例**　`smith-main_floor`, `smith-main_front`, `smith-main_rear`, `smith-main_left`, `smith-main_right`, `smith-main_roof`。关联建筑 `smith-main`。
- **证据**　已记该项相关原候选实跑范围，精确槽和行为见机读表。
- **待确认**　门窗轴按登记使用。正式炉具、室内工位联动仍待批，炉座代理有 FUR-005 暂复用。
- **R1 对照**　原 R1 尺寸候选及来源保存在机读表的 `previous_planning_values`。同槽按当前实例。

<a id="3d-fur-007"></a>
### 3D-FUR-007 · 柜台

- **现有接口**　4 个视觉槽、3 组网格 W×H×D。4 槽含铺柜、摊面和铁匠工作台。区分不同外形和尺寸，沿各槽现有摆位。
- **实例**　`smith-main-workbench`, `market-row-01-counter`, `market-row-02-counter`, `market-stall-01-display`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　木工/铁匠工位与商用柜台美术归类由 C/E 核，不能一键套同模型。
- **R1 对照**　3D 资产总目录 v0.2 / 第一章与任务卡。R1 未单列该项已确认运行尺寸。

<a id="3d-com-003"></a>
### 3D-COM-003 · 装卸棚

- **现有接口**　6 个视觉槽、3 组网格 W×H×D。码头装卸棚 3.3×2.23×2.45H，开口名义 1.82×1.52H。开放棚结构，只保留六部件。
- **实例**　`dock-landing_floor`, `dock-landing_front`, `dock-landing_rear`, `dock-landing_left`, `dock-landing_right`, `dock-landing_roof`。关联建筑 `dock-landing`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　无门窗槽。半开侧板、船桥连接和受力造型按任务单独审。
- **R1 对照**　原 R1 尺寸候选及来源保存在机读表的 `previous_planning_values`。同槽按当前实例。

<a id="3d-com-001"></a>
### 3D-COM-001 · 沿街店铺

- **现有接口**　18 个视觉槽、4 组网格 W×H×D。三开间各 3.45×3.25×5.35H、朝北，门洞名义 1.16×1.58H；仅前两槽有门/窗，03 为背景。
- **实例**　`market-row-01_floor`, `market-row-01_front`, `market-row-01_rear`, `market-row-01_left`, `market-row-01_right`, `market-row-01_roof`, `market-row-02_floor`, `market-row-02_front`, `market-row-02_rear`, `market-row-02_left`, `market-row-02_right`, `market-row-02_roof`, `market-row-03_floor`, `market-row-03_front`, `market-row-03_rear`, `market-row-03_left`, `market-row-03_right`, `market-row-03_roof`。关联建筑 `market-row-01`, `market-row-02`, `market-row-03`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　当前固定尺寸是沿街铺开间。3D-RES-002 的住宅联排候选不直接套用。
- **R1 对照**　MAP-003 v02 / MAP-007 C / D031、D035。R1 未单列该项已确认运行尺寸。

<a id="3d-com-002"></a>
### 3D-COM-002 · 摊棚

- **现有接口**　18 个视觉槽、3 组网格 W×H×D。三摊各 2.9×2.25×2.15H；朝向和实际进入状态不同。提供开敞范围与棚顶，未注册门扇或窗。
- **实例**　`market-stall-01_floor`, `market-stall-01_front`, `market-stall-01_rear`, `market-stall-01_left`, `market-stall-01_right`, `market-stall-01_roof`, `market-stall-02_floor`, `market-stall-02_front`, `market-stall-02_rear`, `market-stall-02_left`, `market-stall-02_right`, `market-stall-02_roof`, `market-stall-03_floor`, `market-stall-03_front`, `market-stall-03_rear`, `market-stall-03_left`, `market-stall-03_right`, `market-stall-03_roof`。关联建筑 `market-stall-01`, `market-stall-02`, `market-stall-03`。
- **证据**　用实际注册或地图数据接收，未核实该项单独的正式替换。
- **待确认**　正式布棚、货架和挂绳规格另审。名义开口用于阅读布局。
- **R1 对照**　原 R1 尺寸候选及来源保存在机读表的 `previous_planning_values`。同槽按当前实例。

<a id="3d-prd-002"></a>
### 3D-PRD-002 · 粮仓

- **现有接口**　6 个视觉槽、4 组网格 W×H×D。粮仓 5.5×3.59×4.65H，门洞 1.64×1.70H，朝西，门/窗与室内净空已在原候选验证。
- **实例**　`granary-main_floor`, `granary-main_front`, `granary-main_rear`, `granary-main_left`, `granary-main_right`, `granary-main_roof`。关联建筑 `granary-main`。
- **证据**　已记该项相关原候选实跑范围，精确槽和行为见机读表。
- **待确认**　仓内粮草包装、交粮动画和正式历史形制待确认。
- **R1 对照**　原 R1 尺寸候选及来源保存在机读表的 `previous_planning_values`。同槽按当前实例。

<a id="3d-npc-005"></a>
### 3D-NPC-005 · 老船家

- **现有接口**　1 个视觉槽、1 组网格 W×H×D。boat 用 1H 角色占位与码头对话锚，交互进入实机流程；坐标为当前登记值。
- **实例**　`boat`。
- **证据**　已记该项相关原候选实跑范围，精确槽和行为见机读表。
- **待确认**　老人比例、斗笠、手桨及独立骨架仍按人物档案审。
- **R1 对照**　ASSET-BASE-001-R1 技术候选 / D041–D045。R1 未单列该项已确认运行尺寸。

<a id="3d-npc-007"></a>
### 3D-NPC-007 · 商贩

- **现有接口**　1 个视觉槽、1 组网格 W×H×D。merchant 用 1H 角色占位与市场对话锚，交互进入实机流程。
- **实例**　`merchant`。
- **证据**　已记该项相关原候选实跑范围，精确槽和行为见机读表。
- **待确认**　商贩成品宽度、递物手点和衣装覆盖待确认。
- **R1 对照**　ASSET-BASE-001-R1 技术候选 / D041–D045。R1 未单列该项已确认运行尺寸。

<a id="3d-npc-006"></a>
### 3D-NPC-006 · 农户

- **现有接口**　1 个视觉槽、1 组网格 W×H×D。farmer 用 1H 角色占位与农田领取锚，交互进入实机流程。
- **实例**　`farmer`。
- **证据**　已记该项相关原候选实跑范围，精确槽和行为见机读表。
- **待确认**　农具握点、动态比例和正式 NPC 站位另审。
- **R1 对照**　ASSET-BASE-001-R1 技术候选 / D041–D045。R1 未单列该项已确认运行尺寸。

<a id="3d-npc-009"></a>
### 3D-NPC-009 · 成年男性基础

- **现有接口**　2 个视觉槽、1 组网格 W×H×D。keeper 和 scout 复用同一成人占位，分存两个锚、两种触发范围和各自条目。
- **实例**　`keeper`, `scout`。
- **证据**　已记该项相关原候选实跑范围，精确槽和行为见机读表。
- **待确认**　两个剧情角色的服饰及正式登记 ID 待核。母体可继续，冻结把母体当两位角色的成品直接绑定。
- **R1 对照**　ASSET-BASE-001-R1 技术候选 / D041–D045。R1 未单列该项已确认运行尺寸。

<a id="3d-npc-001"></a>
### 3D-NPC-001 · 王沛

- **现有接口**　1 个视觉槽、1 组网格 W×H×D。pei 用 1H 角色占位与宗祠前的现有拜访锚，第一天交互通过。
- **实例**　`pei`。
- **证据**　已记该项相关原候选实跑范围，精确槽和行为见机读表。
- **待确认**　体貌属原创候选。衣摆、挂件、成品宽深和正式站位独立验收。
- **R1 对照**　ASSET-BASE-001-R1 技术候选 / D041–D045。R1 未单列该项已确认运行尺寸。

<a id="3d-npc-002"></a>
### 3D-NPC-002 · 王德

- **现有接口**　1 个视觉槽、1 组网格 W×H×D。de 用 1H 角色占位与校场入口锚，关联训练和演练节点。
- **实例**　`de`。
- **证据**　已记该项相关原候选实跑范围，精确槽和行为见机读表。
- **待确认**　服饰、历史器物及正式替换体围待审批。
- **R1 对照**　ASSET-BASE-001-R1 技术候选 / D041–D045。R1 未单列该项已确认运行尺寸。

<a id="3d-npc-008"></a>
### 3D-NPC-008 · 铁匠

- **现有接口**　1 个视觉槽、1 组网格 W×H×D。smith 用 1H 角色占位与铁匠铺近旁锚，已有修理剧情路径。
- **实例**　`smith`。
- **证据**　已记该项相关原候选实跑范围，精确槽和行为见机读表。
- **待确认**　围裙、手工具和后续正式绑定距离另审。
- **R1 对照**　ASSET-BASE-001-R1 技术候选 / D041–D045。R1 未单列该项已确认运行尺寸。

<a id="3d-npc-003"></a>
### 3D-NPC-003 · 王叔杲

- **现有接口**　1 个视觉槽、1 组网格 W×H×D。uncle 用 1H 角色占位与当前道路锚，关联长期防御讨论及后续剧情。
- **实例**　`uncle`。
- **证据**　已记该项相关原候选实跑范围，精确槽和行为见机读表。
- **待确认**　历史外貌、卷册、衣摆挂点及最终站位待审批。
- **R1 对照**　ASSET-BASE-001-R1 技术候选 / D041–D045。R1 未单列该项已确认运行尺寸。

<a id="3d-chr-001"></a>
### 3D-CHR-001 · 顾溯川完整角色

- **现有接口**　1 个视觉槽、1 组网格 W×H×D。player 实跑的是顾溯川提供的授权 GLB 副本，含冠归一 1H。逻辑碰撞半径 0.27H、高 1H，与灰模宽深和裸体母版分开。
- **实例**　`player`。
- **证据**　已记该项相关原候选实跑范围，精确槽和行为见机读表。
- **待确认**　浮风制作专属模型。正式姿势、运行路径、挂点、动作迁移及美术边界另核。
- **R1 对照**　ASSET-BASE-001-R1 技术候选 / D041–D045。R1 未单列该项已确认运行尺寸。
