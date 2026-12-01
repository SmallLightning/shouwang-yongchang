# 《守望·永昌》3D 美术资产总目录 v0.2

> 2026-11-27｜资产与分工候选。交付状态以任务 PR 审阅为准。

[组员建模指南](TEAM_MODELING_TASK_GUIDE.md) · [四张类型参照与试验](3D_ASSET_PILOT_PLAN.md) · [建模任务卡模板](../tasks/modeling-template/PROMPT.md) · [建模验收表模板](../tasks/modeling-template/ACCEPTANCE.md)

[TEAM-ASSET-001 五人任务包](../tasks/TEAM-ASSET-001/README.md) · [逐项分配表](../tasks/TEAM-ASSET-001/ASSET_ASSIGNMENTS.csv) · [资产替换规划](../tasks/TEAM-ASSET-001/ASSET_CONTRACT_CANDIDATE.json) · [YC-012A 38 项实际登记对照](../tasks/TEAM-ASSET-001/YC012A_CONTRACT_REVIEW.md)

已登记的 38 项按对应实例准备同槽替换。玩家可见的开合、揭顶、建筑内侧和通行轮廓按实际分件、原点和占地校验。未登记的目录条目沿原规划，未验证规格记 TBD。[逐实例建模规格](../tasks/TEAM-ASSET-001/YC012A_TEAM_CONTRACT.json)

## 1. 适用范围

- 真实3D体素世界，固定斜俯瞰探索、第一人称观察与参战、RTS指挥共用世界。透视相机B已确认（D044）；YC-011A/R1独立原型已实测，生产整村与相机参数仍待审批；本次不修改游戏代码。
- 沿用MAP-003 v02空间布局和MAP-007 C工作基准。1556开放聚落，1558施工准备，1559整体围护；城防具体形制、兵器和民俗细节须按史料与设计审批，不视作史实定论。
- P0：基础原型/场景；P1：第一章闭环；P2：筑堡、后续章节；P3：可选扩展。优先级是建议，不是已授权生产顺序。
- 规划编号统一使用 `3D-类别-序号`，不覆盖现有 CHAR、ENV、SHOT 等记录。每行均为资产族或制作条目，不是最终实例数量。新条目默认规划，已有状态和负责人按各条记录；不得把旧预渲染Sprite算作已验收GLB。

## 2. 目录结构

```text
assets/
  characters/player/gu_suchuan/
  characters/npc/
  characters/soldiers/
  characters/enemies/
  buildings/residential/
  buildings/commercial/
  buildings/ancestral_hall/
  buildings/production/
  buildings/military/
  buildings/fortress/
  environment/terrain/
  environment/water/
  environment/vegetation/
  environment/roads/
  props/furniture/
  props/tools/
  props/weapons/
  props/transport/
  props/daily/
  props/culture/
  props/battlefield/
  effects/combat/
  effects/environment/
  effects/time_rewind/
  animations/humanoid/
  animations/combat/
  animations/interaction/
  animations/culture/
  viewmodels/first_person/
  ui/command/
```

旧 assets/audio、yc-* 等目录保留。每个正式资产后续可建立 source/、export/、textures/、previews/ 与 README.md；不要求所有类别强制使用模型格式。

共享资源及工具增补：
- assets/shared/body_templates/
- assets/shared/skeletons/
- assets/shared/materials/
- assets/shared/palettes/
- assets/shared/texture_atlases/
- assets/shared/building_modules/
- assets/shared/collision_templates/
- assets/shared/lod_templates/
- assets/shared/anchors/
- assets/characters/animals/
- assets/scenes/prologue/
- assets/scenes/time_rewind/
- assets/scenes/modern/
- tools/asset_validation/
- tools/model_export/
- tools/animation_generation/
- tools/performance/

## 3. 完整清单

### 人物

目录：`assets/characters/player/gu_suchuan/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-CHR-001 | 顾溯川完整角色 | 头脸、深色高马尾、身体、靛蓝月白衣装、暗红披肩与双飘带、残时玉、护腕 | P0 | 全章 | 专属骨骼、模块化衣装 | 规划 | 浮风（本人） |
| 3D-CHR-002 | 顾溯川替换衣装 | 日常与参战衣装候选 | P3 | 后续 | 共用主角骨骼 | 规划 | 浮风（本人） |

### 重要及普通NPC

目录：`assets/characters/npc/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-NPC-001 | [王沛 v02](../asset_records/models/3D-NPC-001_v02/REPORT.md) | 独立头脸、发型、服饰 | P1 | 第一章 | 基础骨骼 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-NPC-002 | [王德 v02](../asset_records/models/3D-NPC-002_v02/REPORT.md) | 独立头脸、发型、服饰 | P1 | 第一章 | 基础骨骼 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-NPC-003 | [王叔杲 v03](../asset_records/models/3D-NPC-003_v03/REPORT.md) | 独立头脸、发型、服饰 | P1 | 第一章 | 基础骨骼 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-NPC-004 | [王叔果 v02](../asset_records/models/3D-NPC-004_v02/REPORT.md) | 独立头脸、发型、服饰 | P2 | 筑堡 | 基础骨骼 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-NPC-005 | [老船家 v02](../asset_records/models/3D-NPC-005_v02/REPORT.md) | 老年体型、服饰、船具 | P1 | 第一章 | 居民骨骼 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-NPC-006 | [农户 v01](../asset_records/models/3D-NPC-006_v01/REPORT.md) | 布衣、农具 | P1 | 第一章 | 居民骨骼 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-NPC-007 | [商贩 v01](../asset_records/models/3D-NPC-007_v01/REPORT.md) | 布衣、货物 | P1 | 第一章 | 居民骨骼 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-NPC-008 | [铁匠 v01](../asset_records/models/3D-NPC-008_v01/REPORT.md) | 围裙、工具 | P1 | 第一章 | 居民骨骼 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-NPC-009 | [成年男性基础 v08](../asset_records/models/3D-NPC-009_v08/REPORT.md) | 头脸、身体、四肢 | P0 | 第一章 | 换装母体 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-NPC-010 | [成年女性基础 v01](../asset_records/models/3D-NPC-010_v01/REPORT.md) | 头脸、身体、四肢 | P1 | 第一章 | 换装母体 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-NPC-011 | [老人基础 v03](../asset_records/models/3D-NPC-011_v03/REPORT.md) | 男女体型、头脸 | P1 | 第一章 | 换装母体 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-NPC-012 | [儿童基础 v01](../asset_records/models/3D-NPC-012_v01/REPORT.md) | 体型、头脸 | P3 | 后续 | 独立比例 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-NPC-013 | [通用发型库 v01](../asset_records/models/3D-NPC-013_v01/REPORT.md) | 束发、发髻、头巾等候选 | P1 | 第一章 | 头部挂点 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-NPC-014 | [通用服装库 v02](../asset_records/models/3D-NPC-014_v02/REPORT.md) | 布衣、腰带、鞋靴、围裙 | P1 | 第一章 | 身体挂点 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-NPC-015 | [宁村来客 v01](../asset_records/models/3D-NPC-015_v01/REPORT.md) | 独立服饰与道具 | P2 | 第四章 | 居民骨骼 | 待复核 | 柯（TEAM-ASSET-001-A） |

### 友军

目录：`assets/characters/soldiers/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-SOL-001 | 弓箭手 | 衣装、弓、箭囊 | P1 | 第一章 | 士兵骨骼 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-SOL-002 | 长枪兵 | 衣装、长枪 | P1 | 第一章 | 士兵骨骼 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-SOL-003 | 刀盾兵 | 衣装、刀盾 | P1 | 第一章 | 士兵骨骼 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-SOL-004 | 小队队长 | 兵种基础、识别配件 | P2 | 守堡 | 士兵骨骼 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-SOL-005 | 预备队 | 沿用三兵种，不另造兵种 | P1 | 第一章 | 复用友军 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-SOL-006 | 伤兵表现 | 简化姿态与包扎配件 | P2 | 守堡 | 士兵骨骼 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |

### 敌军

目录：`assets/characters/enemies/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-ENM-001 | 基础敌方近战兵 | 头脸、衣装、武器 | P1 | 第一章 | 敌军骨骼 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-ENM-002 | 敌方远程兵 | 衣装、远程装备候选 | P2 | 后续待核 | 敌军骨骼 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-ENM-003 | 精英敌人 | 专属识别装饰 | P3 | 后续待核 | 敌军骨骼 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-ENM-004 | 敌方将领 | 独立头脸及服装 | P3 | 后续待核 | 敌军骨骼 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |

### 住宅

目录：`assets/buildings/residential/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-RES-001 | 普通独栋民居 | 地基、墙、屋顶、门窗、梁柱 | P0 | 第一章 | 住宅模块 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-RES-002 | 联排民居 | 共享墙、分户门窗、独立屋顶 | P0 | 第一章 | 住宅模块 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-RES-003 | 院落民居 | 主屋、厢房、院墙、院门 | P0 | 第一章 | 住宅模块 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-RES-004 | 住宅背景壳 | 完整外立面、简化内部 | P0 | 第一章 | 住宅模块 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-RES-005 | 住宅模块套件 | 墙段、转角、瓦片、屋脊、檐口、柱梁、门窗 | P0 | 第一章 | 建筑共享 | 规划 | Koi7（TEAM-ASSET-001-C） |

### 街市

目录：`assets/buildings/commercial/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-COM-001 | 沿街店铺 | 店面、共檐、门窗、招牌 | P0 | 第一章 | 建筑共享 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-COM-002 | 摊棚 | 棚顶、支柱、摊台 | P0 | 第一章 | 可拼接 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-COM-003 | 装卸棚 | 棚架、货架、通道 | P0 | 第一章 | 码头共享 | 规划 | Koi7（TEAM-ASSET-001-C） |

### 宗祠

目录：`assets/buildings/ancestral_hall/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-HAL-001 | 王氏宗祠 | 台基、正厅、梁柱、瓦顶、门窗、牌匾 | P0 | 第一章 | 建筑共享 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-HAL-002 | 宗祠院落 | 院墙、院门、石阶 | P0 | 第一章 | 建筑共享 | 规划 | Koi7（TEAM-ASSET-001-C） |

### 生产设施

目录：`assets/buildings/production/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-PRD-001 | 铁匠铺 | 屋体、炉台、通风口 | P0 | 第一章 | 建筑共享 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-PRD-002 | 粮仓 | 仓体、仓门、架空地基 | P0 | 第一章 | 建筑共享 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-PRD-003 | 农具棚 | 棚架、储物区 | P0 | 第一章 | 建筑共享 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-PRD-004 | 码头设施 | 木平台、栈桥、泊位、装卸区 | P0 | 第一章 | 运输共享 | [待复核](../asset_records/models/3D-PRD-004_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-PRD-005 | 工匠作业棚 | 棚架、建材储放区 | P2 | 筑堡 | 棚架复用 | 规划 | Koi7（TEAM-ASSET-001-C） |

### 军事设施

目录：`assets/buildings/military/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-MIL-001 | 乡兵校场 | 训练场、木桩、靶架 | P1 | 第一章 | 训练道具 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-MIL-002 | 临时哨棚 | 木棚、观察台候选 | P2 | 后续待核 | 棚架复用 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-MIL-003 | 临时营地 | 帐篷、营火、旗帜 | P2 | 后续 | 可复用模块 | 规划 | Koi7（TEAM-ASSET-001-C） |

### 城防

目录：`assets/buildings/fortress/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-FRT-001 | 城墙模块 | 墙基、直段、转角、垛口、墙顶通路 | P2 | 1558–1559 | 模块拼接 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-FRT-002 | 陆路城门 | 门洞、门扇、门楼候选 | P2 | 1559待核 | 城墙模块 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-FRT-003 | 水门 | 水道接口、门体及闸门候选 | P2 | 1559待核 | 水系模块 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-FRT-004 | 敌台 | 台基、墙体、顶部 | P2 | 1559待核 | 城墙模块 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-FRT-005 | 护城河 | 河床、岸坡、水面 | P2 | 1559待核 | 水系模块 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-FRT-006 | 独立粮草运输口 | 通道、门体、守备设施 | P2 | 筑堡 | 已确认空间功能 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-FRT-007 | 城墙通行设施 | 台阶、坡道、连接段 | P2 | 筑堡 | 交通模块 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-FRT-008 | 施工脚手架 | 架体、支撑、作业平台 | P2 | 1558 | 施工模块 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-FRT-009 | 城防破损状态 | 墙段、门扇损坏替换件 | P3 | 守堡 | 同锚点替换 | 规划 | Koi7（TEAM-ASSET-001-C） |

### 地形

目录：`assets/environment/terrain/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-TER-001 | 草地地面 | 地形网格、草土材质 | P0 | 第一章 | 分区网格 | [待复核](../asset_records/models/3D-TER-001_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-TER-002 | 泥土地面 | 泥土与踩踏区材质 | P0 | 第一章 | 分区网格 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-TER-003 | 石质地面 | 石地、碎石地 | P0 | 第一章 | 分区网格 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-TER-004 | 高低地形 | 坡面、台地、土坡 | P0 | 第一章 | 连续碰撞 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-TER-005 | 岩石 | 大小石块 | P0 | 第一章 | 实例复用 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-TER-006 | 农田 | 田块、田埂、种植沟 | P0 | 第一章 | 模块拼接 | [待复核](../asset_records/models/3D-TER-006_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-TER-007 | 菜地 | 菜畦、裸土 | P0 | 第一章 | 模块拼接 | [待复核](../asset_records/models/3D-TER-007_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-TER-008 | 远景地形 | 远山、边界遮挡 | P3 | 后续 | 低细节 | 规划 | Jasmine（TEAM-ASSET-001-D） |

### 水系

目录：`assets/environment/water/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-WAT-001 | 河面 | 水面网格、材质 | P0 | 第一章 | 连续水面 | [待复核](../asset_records/models/3D-WAT-001_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-WAT-002 | 河床 | 主河道与浅滩网格 | P0 | 第一章 | 地图数据 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-WAT-003 | 石砌河岸 | 石基、转角、岸坡 | P0 | 第一章 | 模块拼接 | [待复核](../asset_records/models/3D-WAT-003_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-WAT-004 | 自然河岸 | 土坡、浅滩、湿泥 | P0 | 第一章 | 地图数据 | [待复核](../asset_records/models/3D-WAT-004_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-WAT-005 | 水路接口 | 岸段与未来水门连接 | P2 | 筑堡 | 同底图 | 规划 | Jasmine（TEAM-ASSET-001-D） |

### 植被

目录：`assets/environment/vegetation/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-VEG-001 | 柳树 | 树干、枝叶、树冠 | P0 | 第一章 | 实例复用 | [待复核](../asset_records/models/3D-VEG-001_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-VEG-002 | 其他乔木 | 两至三种树形候选 | P0 | 第一章 | 实例复用 | [待复核](../asset_records/models/3D-VEG-002_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-VEG-003 | 树桩 | 木桩、断面 | P3 | 后续 | 实例复用 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-VEG-004 | 草丛 | 多种小草簇 | P0 | 第一章 | 批量实例 | [待复核](../asset_records/models/3D-VEG-004_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-VEG-005 | 野花 | 不同颜色小花簇 | P0 | 第一章 | 批量实例 | [待复核](../asset_records/models/3D-VEG-005_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-VEG-006 | 灌木 | 低矮叶簇 | P0 | 第一章 | 批量实例 | [待复核](../asset_records/models/3D-VEG-006_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-VEG-007 | 芦苇 | 茎叶、芦苇穗 | P0 | 第一章 | 批量实例 | [待复核](../asset_records/models/3D-VEG-007_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-VEG-008 | 水生植物 | 荷叶等候选 | P3 | 后续 | 批量实例 | [待复核](../asset_records/models/3D-VEG-008_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-VEG-009 | 作物 | 不同生长阶段候选 | P0 | 第一章 | 农田复用 | [待复核](../asset_records/models/3D-VEG-009_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-VEG-010 | 青苔与落叶 | 贴花或低面片 | P3 | 后续 | 非必需网格 | 规划 | Jasmine（TEAM-ASSET-001-D） |

### 道路与桥梁

目录：`assets/environment/roads/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-ROD-001 | 石板路 | 直段、路口、边缘 | P0 | 第一章 | 地面模块 | [待复核](../asset_records/models/3D-ROD-001_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-ROD-002 | 泥路 | 直段、弯道与交接 | P0 | 第一章 | 地面模块 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-ROD-003 | 主石桥 | 桥面、拱券、桥墩、栏杆 | P0 | 第一章 | 独立碰撞 | [待复核](../asset_records/models/3D-ROD-003_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-ROD-004 | 次级便桥 | 桥面、支撑、栏杆 | P0 | 第一章 | 独立碰撞 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-ROD-005 | 石阶 | 台阶、平台 | P0 | 第一章 | 建筑共享 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-ROD-006 | 路沿与排水沟 | 石边、沟槽 | P0 | 第一章 | 模块拼接 | 规划 | Jasmine（TEAM-ASSET-001-D） |

### 家具

目录：`assets/props/furniture/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-FUR-001 | 桌子 | 桌面、桌腿 | P0 | 第一章 | 室内共享 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-FUR-002 | 椅凳 | 椅子、长凳、矮凳 | P0 | 第一章 | 室内共享 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-FUR-003 | 床 | 床架、铺盖 | P0 | 第一章 | 室内共享 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-FUR-004 | 柜子 | 柜体、柜门 | P0 | 第一章 | 室内共享 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-FUR-005 | [木箱 v01 样板](../asset_records/models/3D-FUR-005_v01/REPORT.md) | 箱体、盖子 | P0 | 第一章 | 运输共享 | 静态试做，待验收 | zzzkf（TEAM-ASSET-001-E） |
| 3D-FUR-006 | 货架 | 立柱、搁板 | P0 | 第一章 | 街市粮仓 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-FUR-007 | 柜台 | 台面、储物柜 | P0 | 第一章 | 街市共享 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-FUR-008 | 灶台 | 炉体、灶口 | P0 | 第一章 | 民居 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-FUR-009 | 晾衣架 | 架体、布料 | P3 | 后续 | 生活道具 | 规划 | zzzkf（TEAM-ASSET-001-E） |

### 工具

目录：`assets/props/tools/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-TOL-001 | 锄头 | 柄、头部 | P1 | 第一章 | 农户挂点 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-TOL-002 | 镰刀 | 柄、刀部 | P1 | 第一章 | 农户挂点 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-TOL-003 | 扁担 | 杆、吊绳、筐 | P1 | 第一章 | 搬运动作 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-TOL-004 | 铁砧 | 砧体、底座 | P0 | 第一章 | 铁匠铺 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-TOL-005 | 铁锤 | 柄、锤头 | P1 | 第一章 | 铁匠挂点 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-TOL-006 | 风箱 | 箱体、拉杆 | P0 | 第一章 | 铁匠铺 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-TOL-007 | 夹钳 | 钳体、握柄 | P1 | 第一章 | 铁匠挂点 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-TOL-008 | 训练木桩 | 桩体、支撑 | P1 | 第一章 | 校场 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-TOL-009 | 训练靶 | 靶面、支架 | P1 | 第一章 | 校场 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-TOL-010 | 兵器架 | 架体、挂点 | P1 | 第一章 | 校场 | 规划 | zzzkf（TEAM-ASSET-001-E） |

### 武器装备

目录：`assets/props/weapons/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-WPN-001 | 主角剑或刀 | 武器、鞘、握点候选 | P1 | 第一章 | 主角 | 规划 | 浮风（本人） |
| 3D-WPN-002 | 士兵刀 | 刀身、刀柄 | P1 | 第一章 | 刀盾兵 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-WPN-003 | 长枪 | 杆、枪头 | P1 | 第一章 | 长枪兵 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-WPN-004 | 弓 | 弓身、弓弦 | P1 | 第一章 | 弓箭手 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-WPN-005 | 箭 | 箭身、箭羽 | P1 | 第一章 | 弹道表现 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-WPN-006 | 箭囊 | 囊体、挂带 | P1 | 第一章 | 弓箭手 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-WPN-007 | 盾牌 | 盾面、握持点 | P1 | 第一章 | 刀盾兵 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-WPN-008 | 头盔与护具 | 头盔、护腕、护肩候选 | P1 | 第一章待核 | 士兵挂点 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-WPN-009 | 残时玉 | 断环青玉与小碎片 | P0 | 全章 | 主角胸前 | 规划 | 浮风（本人） |
| 3D-WPN-010 | 时刻护腕 | 腕部模型 | P0 | 全章 | 主角挂点 | 规划 | 浮风（本人） |
| 3D-WPN-011 | 披肩与双飘带 | 暗红布料独立部件 | P0 | 全章 | 主角骨骼 | 规划 | 浮风（本人） |
| 3D-WPN-012 | 后续远程装备 | 鸟铳、弩、炮仅预留候选 | P3 | 史料待核 | 不列为首章必需 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |

### 交通运输

目录：`assets/props/transport/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-TRN-001 | 小型木船 | 船体、桨、篷候选 | P0 | 第一章 | 水乡 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-TRN-002 | 货运木船 | 船体、货舱 | P2 | 后续 | 船体共享 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-TRN-003 | 渡船 | 船体、桨 | P3 | 后续 | 船体共享 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-TRN-004 | 木筏 | 木排、连接绳 | P3 | 后续 | 待确认 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-TRN-005 | 系船柱 | 柱体、底座 | P0 | 第一章 | 码头 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-TRN-006 | 缆绳 | 绳体、挂点 | P0 | 第一章 | 码头 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-TRN-007 | 手推车 | 车架、轮子、把手 | P2 | 筑堡 | 搬运 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-TRN-008 | 木材石料 | 木料束、石块堆 | P2 | 筑堡 | 施工 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-TRN-009 | 粮草货物 | 粮袋、箱筐组合 | P1 | 第一章 | 运输共享 | 规划 | zzzkf（TEAM-ASSET-001-E） |

### 生活道具

目录：`assets/props/daily/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-DAY-001 | 木桶 | 桶身、提手 | P0 | 第一章 | 生活共享 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-DAY-002 | 陶罐 | 罐身、盖 | P0 | 第一章 | 生活共享 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-DAY-003 | 竹筐 | 筐体、提手 | P0 | 第一章 | 生活共享 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-DAY-004 | 水缸 | 缸体、水面 | P0 | 第一章 | 生活共享 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-DAY-005 | 锅碗瓢盆 | 锅、碗、勺 | P0 | 第一章 | 厨房 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-DAY-006 | 粮袋 | 袋体、绳结 | P0 | 第一章 | 粮仓 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-DAY-007 | 粮桶 | 桶体、粮面 | P0 | 第一章 | 粮仓 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-DAY-008 | 灯笼 | 框架、灯面、挂点 | P0 | 第一章 | 夜景 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-DAY-009 | 摊位商品 | 蔬菜、粮食等组合 | P0 | 第一章 | 街市 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-DAY-010 | 布匹与杂物 | 布卷、生活物件 | P3 | 后续 | 装饰 | 规划 | zzzkf（TEAM-ASSET-001-E） |

### 文化道具

目录：`assets/props/culture/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-CUL-001 | 宗祠牌匾 | 牌体、文字材质待审 | P0 | 第一章 | 宗祠 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-CUL-002 | 祭器与香炉 | 器身、底座 | P1 | 第一章待核 | 宗祠 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-CUL-003 | 龙灯 | 龙头、龙身分节、龙尾 | P2 | 第四章 | 宁村民俗演出 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-CUL-004 | 巡游旗幡 | 旗面、旗杆 | P2 | 第四章 | 宁村民俗演出 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-CUL-005 | 拦街福道具 | 仪式陈设候选 | P2 | 第四章待核 | 宁村民俗演出 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-CUL-006 | 百家宴陈设 | 桌凳、宴席、餐具 | P2 | 第四章 | 宁村民俗演出 | 规划 | zzzkf（TEAM-ASSET-001-E） |

### 战场道具

目录：`assets/props/battlefield/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-BAT-001 | 防线木栅 | 直段、转角 | P1 | 第一章 | 临时防御 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-BAT-002 | 拒马与障碍 | 木制障碍候选 | P2 | 后续待核 | 防线 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-BAT-003 | 军旗与队旗 | 旗面、旗杆、阵营标识 | P1 | 第一章 | 小队识别 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-BAT-004 | 营火 | 柴堆、火焰挂点 | P2 | 后续 | 营地 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-BAT-005 | 战场碎片 | 碎石、倒塌木料 | P2 | 守堡 | 破损状态 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-BAT-006 | 攻城道具 | 梯、撞木等候选 | P3 | 后续待核 | 非首章必需 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-BAT-007 | 遗留装备 | 盾、刀、箭等复用 | P2 | 守堡 | 非血腥表现 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |

### 战斗效果

目录：`assets/effects/combat/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-FXC-001 | 近战挥击 | 刀光、轨迹 | P1 | 第一章 | 粒子或网格 | 规划 | 游戏线 |
| 3D-FXC-002 | 命中格挡 | 火花、提示 | P1 | 第一章 | 粒子 | 规划 | 游戏线 |
| 3D-FXC-003 | 闪避 | 轻量残影 | P1 | 第一章 | 材质效果 | 规划 | 游戏线 |
| 3D-FXC-004 | 箭矢轨迹 | 投射物尾迹 | P1 | 第一章 | 粒子或线段 | 规划 | 游戏线 |
| 3D-FXC-005 | 攻击预警 | 区域提示 | P1 | 第一章 | UI或地面贴花 | 规划 | 游戏线 |
| 3D-FXC-006 | 建筑破损 | 碎屑与烟尘 | P2 | 守堡 | 粒子 | 规划 | 游戏线 |

### 环境效果

目录：`assets/effects/environment/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-FXE-001 | 水波涟漪 | 水面材质动画 | P0 | 第一章 | 材质 | 规划 | 游戏线 |
| 3D-FXE-002 | 水花 | 粒子 | P1 | 第一章 | 粒子 | 规划 | 游戏线 |
| 3D-FXE-003 | 草木风动 | 叶片摆动 | P0 | 第一章 | 材质或骨骼 | 规划 | 游戏线 |
| 3D-FXE-004 | 烟雾火焰 | 灶火、灯火、烟尘 | P1 | 第一章 | 粒子 | 规划 | 游戏线 |
| 3D-FXE-005 | 天气 | 雨、云、雾候选 | P3 | 后续 | 粒子或材质 | 规划 | 游戏线 |
| 3D-FXE-006 | 昼夜光照 | 日光、灯光、天空 | P1 | 第一章 | 引擎光照而非模型 | 规划 | 游戏线 |

### 时空效果

目录：`assets/effects/time_rewind/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-FXT-001 | 残时玉激活 | 青玉微光 | P1 | 第一章 | 材质 | 规划 | 游戏线 |
| 3D-FXT-002 | 时空回溯 | 局部时间倒流视觉 | P1 | 第一章 | 粒子或后处理 | 规划 | 游戏线 |
| 3D-FXT-003 | 回溯转场 | 记忆碎片、过渡 | P1 | 第一章 | 屏幕效果 | 规划 | 游戏线 |

### 人物动画

目录：`assets/animations/humanoid/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-ANH-001 | 待机 | 呼吸、轻微摆动 | P0 | 第一章 | 共用骨骼 | 规划 | 游戏线 |
| 3D-ANH-002 | 行走 | 原地步态循环 | P0 | 第一章 | 共用骨骼 | 规划 | 游戏线 |
| 3D-ANH-003 | 转向与起停 | 平滑转向、起步、停步 | P0 | 第一章 | 逻辑驱动 | 规划 | 游戏线 |
| 3D-ANH-004 | 奔跑 | 跑步循环候选 | P2 | 后续 | 共用骨骼 | 规划 | 游戏线 |
| 3D-ANH-005 | 坐姿与休息 | 坐下、起身 | P3 | 后续 | 居民 | 规划 | 游戏线 |
| 3D-ANH-006 | 衣摆发辫飘带 | 附属节点或骨骼 | P0 | 第一章 | 角色部件 | 规划 | 游戏线 |

### 战斗动画

目录：`assets/animations/combat/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-ANC-001 | 近战攻击 | 挥击及恢复 | P1 | 第一章 | 主角和士兵 | 规划 | 游戏线 |
| 3D-ANC-002 | 长枪兵动作 | 待命、攻击、恢复 | P1 | 第一章 | 士兵 | 规划 | 游戏线 |
| 3D-ANC-003 | 刀盾兵动作 | 防御、攻击、恢复 | P1 | 第一章 | 士兵 | 规划 | 游戏线 |
| 3D-ANC-004 | 弓箭手动作 | 拉弓、释放、恢复 | P1 | 第一章 | 士兵 | 规划 | 游戏线 |
| 3D-ANC-005 | 闪避 | 移动配合 | P1 | 第一章 | 主角 | 规划 | 游戏线 |
| 3D-ANC-006 | 格挡 | 防御姿态候选 | P1 | 第一章 | 主角 | 规划 | 游戏线 |
| 3D-ANC-007 | 受击与倒地 | 非血腥表现 | P1 | 第一章 | 共享骨骼 | 规划 | 游戏线 |
| 3D-ANC-008 | 时空技能动作 | 发动、恢复 | P1 | 第一章 | 主角 | 规划 | 游戏线 |
| 3D-ANC-009 | 小队行军 | 步态复用 | P1 | 第一章 | 士兵 | 规划 | 游戏线 |

### 互动动画

目录：`assets/animations/interaction/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-ANI-001 | 对话手势 | 点头、招手 | P1 | 第一章 | 共享骨骼 | 规划 | 游戏线 |
| 3D-ANI-002 | 开关门 | 门轴旋转、交互 | P0 | 第一章 | 建筑节点 | 规划 | 游戏线 |
| 3D-ANI-003 | 搬运 | 拾取、持物、放下 | P1 | 第一章 | 角色挂点 | 规划 | 游戏线 |
| 3D-ANI-004 | 耕作 | 农具动作 | P1 | 第一章 | 农户 | 规划 | 游戏线 |
| 3D-ANI-005 | 锻造 | 敲击、风箱 | P1 | 第一章 | 铁匠 | 规划 | 游戏线 |
| 3D-ANI-006 | 划船 | 船桨动作 | P2 | 后续 | 船家 | 规划 | 游戏线 |
| 3D-ANI-007 | 训练 | 校场基础动作 | P1 | 第一章 | 士兵 | 规划 | 游戏线 |

### 民俗演出

目录：`assets/animations/culture/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-ANF-001 | 拼字龙灯 | 分节龙灯、队列变化 | P2 | 第四章 | 动画展示 | 规划 | 游戏线 |
| 3D-ANF-002 | 巡游 | 人物队列、旗幡 | P2 | 第四章 | 动画展示 | 规划 | 游戏线 |
| 3D-ANF-003 | 拦街福 | 仪式动作候选 | P2 | 第四章待核 | 动画展示 | 规划 | 游戏线 |
| 3D-ANF-004 | 百家宴 | 宴席人物与陈设 | P2 | 第四章 | 动画展示 | 规划 | 游戏线 |

### 第一人称辅助

目录：`assets/viewmodels/first_person/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-FPS-001 | 主角双手与衣袖 | 左右手、前臂、袖口 | P0 | 三视角验证 | 共用角色材质 | 规划 | 浮风（本人） |
| 3D-FPS-002 | 第一人称武器挂点 | 左右手、武器变换 | P1 | 第一章 | 武器复用 | 规划 | 游戏线 |
| 3D-FPS-003 | 第一人称攻击动作 | 攻击、格挡、闪避、交互 | P1 | 第一章 | 共享动作状态 | 规划 | 游戏线 |
| 3D-FPS-004 | 眼部相机锚点 | 头部坐标与自身遮挡规则 | P0 | 三视角验证 | 非独立模型 | 规划 | 游戏线 |

### 指挥辅助

目录：`assets/ui/command/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-RTS-001 | 小队兵种标记 | 弓、枪、刀盾图标 | P1 | 第一章 | UI | 规划 | 游戏线 |
| 3D-RTS-002 | 防区标记 | 区域边界、名称、耐久 | P1 | 第一章 | UI或地面投影 | 规划 | 游戏线 |
| 3D-RTS-003 | 选中与路线标记 | 选中圈、行军路线、目的地 | P1 | 第一章 | UI或线段 | 规划 | 游戏线 |
| 3D-RTS-004 | 战场状态标记 | 伤亡、士气、待命、行军 | P1 | 第一章 | UI | 规划 | 游戏线 |
| 3D-RTS-005 | 小地图标记 | 角色、单位、防区 | P2 | 后续 | UI | 规划 | 游戏线 |

## 4. 统计

共 258 条规划资产/动画/表现条目（含原196条及新增62条；原30类及新增共享/动物/剧情目录与工具分类）。P0 92 条，P1 94 条，P2 52 条，P3 20 条。不是模型文件数量；同一模型可复用为多个实例，效果、UI、相机锚点及动画也不一定是独立网格。

## 5. 统一交付标准（试行，细则见 3D_ASSET_PRODUCTION_STANDARD.md）

| 内容 | 编辑源 | 运行格式/表现 |
|---|---|---|
| 人物、建筑、家具、武器、植被 | BBMODEL或可复现的合法模型工程 | GLB运行候选，已验证基本加载与动画；逐件实机验收 |
| 地形、水系 | 可编辑网格/地图源 | 网格、材质、碰撞数据 |
| 动画 | 骨骼工程及动作源 | GLB动画或经验证接口 |
| 贴图 | PNG及原始工程 | PNG或实际支持格式 |
| 特效/UI | 粒子、材质、UI源 | 按Dora支持选型 |

- 人物分头脸、发型、躯干、四肢、服装、披肩、飘带、装备；共用骨骼前必须验证绑定一致。主角逻辑身高1H、脚底原点作为现有基准，3D单位换算待验证。
- 建筑分墙、屋顶、门窗、地基、梁柱、家具；独立显隐及碰撞，第一人称不得出现空壳可见面。外观与碰撞体分离。
- 模型检查正侧背、近景第一人称、默认俯瞰、指挥远景；记录材质、顶点/三角面、纹理尺寸、LOD/复用方案、动画、锚点与碰撞。
- 动画名称候选 idle、walk、interact、attack、block、dodge、hit、down；原地动作配合逻辑速度，避免滑步。实际导出与Dora支持需验收。
- 资产版本例 3D-CHR-001_v01；派发后核对负责人账号、任务编号、状态、源文件、导出路径、预览、验收记录和 SHA-256。状态建议：规划→制作中→待复核→已验收/返工。
- 授权：优先原创；第三方与AI生成资产记录工具、版本、提示词、参考来源、许可、商业使用与开源再分发权。AutoMods授权仍未确认；不得直接使用Minecraft原版或不明许可市场资产。
- 不提前批量迁移旧资产，不修改正式入口，不向队员或Codex派工。最终以负责人批准和技术验证为准。候选交付目录沿用组员建模指南；运行导出优先合并不需独立控制的网格，保留骨骼、交互节点及遮挡部件。


## 6. v0.2 增补清单（2026-11-27）

新增条目是已有资产族的细化、共享模板及此前遗漏内容，不重复领取同一实体。若与旧条目共享几何或动画，在 Issue 中明确主资产、派生件及复用关系，不要求重复建模。目录为归类入口，候选制作与审图仍在 asset_records/models/<资产编号>_vNN/；正式接入后才放入运行 assets。新增内容的制作归属见本轮分配表，实际进度按 PR 登记；未来及文化形制不作为已确认史实。

### 共享人体、骨骼与材质

归类：`assets/shared/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-SHR-001 | [独立头型库 · 成人变体与原配样件 v01](../asset_records/models/3D-SHR-001_v01/REPORT.md) | 男女、年龄与脸型候选 | P0 | 第一章 | body_templates；复用NPC-009至012 | 待复核（部分样件） | 柯（TEAM-ASSET-001-A） |
| 3D-SHR-002 | [眉眼与表情贴图 v02](../asset_records/models/3D-SHR-002_v02/REPORT.md) | 眉眼、嘴型、可替换脸部图集 | P1 | 第一章 | texture_atlases；不承诺实时表情接口 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-SHR-003 | [基础手型库 · 成人男 v01](../asset_records/models/3D-SHR-003_v01/REPORT.md) | 自然手、握拳、握柄、持物 | P0 | 第一章 | body_templates；左右手与挂点 | 待复核（成人男样件） | 柯（TEAM-ASSET-001-A） |
| 3D-SHR-004 | [人体比例与标准姿态 · 五体型 A/T 对照 v03](../asset_records/models/3D-SHR-004_v03/REPORT.md) | 成人、老人及儿童比例、A/T姿态选择 | P0 | 第一章 | body_templates；首件验证 | 待复核（五体型 A/T 候选） | 柯（TEAM-ASSET-001-A） |
| 3D-SHR-005 | 通用骨架与动作映射 | 关节层级、局部轴、绑定姿态、命名 | P0 | 第一章 | skeletons；不强行统一不同体型 | 规划 | 浮风与泠朔 |
| 3D-SHR-006 | [布衣上装模块 v01](../asset_records/models/3D-SHR-006_v01/REPORT.md) | 交领、袖口、长短袖候选 | P1 | 第一章 | 共享服装库的细分交付 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-SHR-007 | [裤装与裙摆模块 v01](../asset_records/models/3D-SHR-007_v01/REPORT.md) | 裤脚、裙片、内衬 | P1 | 第一章 | 共享服装库的细分交付 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-SHR-008 | [鞋靴模块 v01](../asset_records/models/3D-SHR-008_v01/REPORT.md) | 布鞋、靴子、绑带 | P1 | 第一章 | 脚底基准 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-SHR-009 | [头饰与腰饰模块 v01](../asset_records/models/3D-SHR-009_v01/REPORT.md) | 头巾、发扣、束带、挂饰 | P1 | 第一章 | 历史形制待核 | 待复核 | 柯（TEAM-ASSET-001-A） |
| 3D-SHR-010 | 公共材质库 | 木、石、陶、竹、布、金属、水面候选 | P0 | 第一章 | materials | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-SHR-011 | 公共色板 | 环境、人物、城防分组 | P0 | 第一章 | palettes；以审图结果为准 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-SHR-012 | 公共贴图图集 | 同类材质UV模板与图集 | P0 | 第一章 | texture_atlases；不强制全场共用一图 | 规划 | 浮风与泠朔 |
| 3D-SHR-013 | 建筑模块与接口模板 | 尺寸、接缝、原点和转轴约定 | P0 | 第一章 | building_modules | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-SHR-014 | 简化碰撞模板 | 墙、门、桥、道具与地面碰撞 | P0 | 第一章 | 外观与物理分离 | 规划 | 游戏线 |
| 3D-SHR-015 | 距离LOD模板 | 近景与指挥远景变体及切换验证 | P1 | 第一章 | 独立保留源文件 | 规划 | 游戏线 |
| 3D-SHR-016 | 通用挂点与锚点模板 | 眼部、手、腰、背、座位、搬运、门轴 | P0 | 第一章 | 命名与变换；手骨跟随仍须实测 | 规划 | 游戏线 |

### 建筑细部与状态

归类：`assets/buildings/residential/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-DET-001 | 屋顶内侧与天花 | 屋面背面、椽条、内顶 | P0 | 第一章 | 第一人称可见面 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-DET-002 | 横梁与榫卯 | 梁端、柱梁接口、木构候选 | P1 | 第一章 | 按历史参考审核 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-DET-003 | 门槛与窗台 | 石木槛、窗下沿 | P0 | 第一章 | 复用建筑模块 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-DET-004 | 墙角及墙脚 | 转角、勒脚、墙体接缝 | P0 | 第一章 | 模块化 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-DET-005 | 瓦当及屋脊装饰 | 檐端、脊件候选 | P1 | 第一章 | 按建筑等级与史料确认 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-DET-006 | 窗框与窗格 | 窗棂、窗扇、轴点 | P0 | 第一章 | 可动需求单列 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-DET-007 | 活动窗扇及开闭状态 | 开关窗、可见内面 | P1 | 第一章 | 节点动画或独立刚体 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-DET-008 | 修缮中建筑组件 | 缺件、临时支撑、替换模块 | P2 | 筑堡 | 不改变已定布局 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-DET-009 | 室内屏风与隔断 | 木框、隔断面 | P1 | 第一章 | 家具复用 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-DET-010 | 室内楼梯与梯子 | 梯级、扶手、碰撞 | P2 | 后续待核 | 不预设每栋有二层 | 规划 | Koi7（TEAM-ASSET-001-C） |

### 街市与水乡细节

归类：`assets/props/daily/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-LIF-001 | 布幌及店铺招牌 | 悬挂点、布面与文字留位 | P1 | 第一章 | 题字另审 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-LIF-002 | 遮阳布与悬挂商品 | 布棚、绳、货物挂点 | P1 | 第一章 | 摊棚复用 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-LIF-003 | 水井及井盖 | 井圈、井口、井盖 | P1 | 第一章待核 | 按布局审批 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-LIF-004 | 石磨 | 上下磨盘、转轴 | P1 | 第一章待核 | 生产道具 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-LIF-005 | 簸箕与晒粮架 | 竹编、架体、粮食表面 | P1 | 第一章 | 粮仓农户复用 | 规划 | zzzkf（TEAM-ASSET-001-E） |

### 地面、水岸与运输补件

归类：`assets/environment/roads/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-CON-001 | 草泥地过渡 | 不规则边缘、材质衔接 | P0 | 第一章 | 地形网格或材质 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-CON-002 | 石板路磨损与缺口 | 少量破损替换件 | P1 | 第一章 | 不形成非预期障碍 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-CON-003 | 岸角连接套件 | 直角、弯角、石砌与土岸接头 | P0 | 第一章 | 水系复用 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-CON-004 | 临水石阶 | 台阶、水位交界 | P0 | 第一章 | 码头碰撞 | [待复核](../asset_records/models/3D-CON-004_v01/) | Jasmine（TEAM-ASSET-001-D） |
| 3D-CON-005 | 船篷与船舱模块 | 篷架、舱口、可见内部 | P1 | 第一章 | TRN-001细分 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-CON-006 | 船桨与竹篙 | 握点、支点与动作接口 | P1 | 第一章 | TRN-001及划船复用 | 规划 | zzzkf（TEAM-ASSET-001-E） |

### 装备与第一人称补件

归类：`assets/viewmodels/first_person/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-VMD-001 | 空手观察与交互姿态 | 完整双手、袖口、持物动作候选 | P1 | 第一章 | 独立第一人称表现 | 规划 | 游戏线 |
| 3D-VMD-002 | 持剑与持刀视图 | 握柄、护腕、剑鞘/刀鞘状态 | P1 | 第一章 | 现有测试样件非正式定稿 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-VMD-003 | 持枪视图 | 双手握点与枪杆占屏范围 | P2 | 后续候选 | 是否由主角使用待确认 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-VMD-004 | 持弓视图 | 持弓手与拉弦手 | P2 | 后续候选 | 主角装备待确认 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-VMD-005 | 持盾视图 | 盾柄、持盾手及遮挡范围 | P2 | 后续候选 | 主角装备待确认 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-VMD-006 | 持物视图 | 箱、桶、工具等握持构图 | P1 | 第一章 | 道具复用 | 规划 | 游戏线 |
| 3D-VMD-007 | 装备携带与拔收状态 | 腰挂、背负、入鞘与出鞘 | P1 | 第一章 | 第三人称也需验证 | 规划 | 游戏线 |
| 3D-VMD-008 | 第三人称装备代理 | 手、背、腰的外置道具节点 | P1 | 第一章 | 不得把attachToNode返回true视为跟随通过 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |

### 动物与生态

归类：`assets/characters/animals/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-ANI2-001 | 鸡 | 小体素外观及基础待机/行走候选 | P2 | 后续 | 非首章必需 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-ANI2-002 | 鸭与鹅 | 水陆造型与动作候选 | P2 | 后续 | 按关卡需要 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-ANI2-003 | 犬 | 外观与基础动作 | P2 | 后续 | 按关卡需要 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-ANI2-004 | 牛 | 体型、劳作姿态候选 | P3 | 后续待核 | 非首章必需 | 规划 | Jasmine（TEAM-ASSET-001-D） |
| 3D-ANI2-005 | 水中鱼类 | 低面数模型或材质表现 | P3 | 后续 | 不强制独立模型 | 规划 | Jasmine（TEAM-ASSET-001-D） |

### 筑堡与战场状态

归类：`assets/buildings/fortress/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-ENG-001 | 未完工墙段 | 分层墙基、待砌顶部 | P2 | 1558 | 与最终墙段锚点一致 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-ENG-002 | 夯筑工具与施工构件 | 夯具、土石堆、运料架候选 | P2 | 1558待核 | 史料与玩法确认 | 规划 | zzzkf（TEAM-ASSET-001-E） |
| 3D-ENG-003 | 起重木架 | 木架、绳索、滑轮候选 | P2 | 1558待核 | 仅候选 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-ENG-004 | 登城梯与连接设施 | 墙内连接、可通行梯段 | P2 | 1559待核 | 复用FORT通行设施 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-ENG-005 | 守军休息棚与军需箱 | 棚架、军需容器 | P2 | 守堡 | 家具与棚架复用 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-ENG-006 | 破损盾与旗帜 | 损坏替换外观 | P2 | 守堡 | 非血腥表现 | 规划 | zzzbhhh（TEAM-ASSET-001-B） |
| 3D-ENG-007 | 战场废墟模块 | 石木碎片、局部坍塌替换件 | P2 | 守堡 | 避免未审批改变碰撞 | 规划 | Koi7（TEAM-ASSET-001-C） |

### 序章、回溯与现代尾声

归类：`assets/scenes/`

| 规划编号 | 资产名称 | 部件或制作内容 | 优先级 | 适用阶段 | 复用/备注 | 状态 | 负责人 |
|---|---|---|---|---|---|---|---|
| 3D-STG-001 | 未来防线场景组件 | 序章虚构未来守城环境、受损防线 | P1 | 序章 | 先定概念，不等同历史城堡 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-STG-002 | 未来守城者装备候选 | 主角未来衣装与识别元素 | P1 | 序章 | 需独立概念审图 | 规划 | 浮风（本人） |
| 3D-STG-003 | 时空裂隙表现 | 空间过渡、裂隙与记忆层 | P1 | 序章/回溯 | 复用FXT，非必需网格 | 规划 | 游戏线 |
| 3D-STG-004 | 记忆碎片空间组件 | 叙事过渡道具、碎片材质 | P2 | 后续 | 复用回溯效果 | 规划 | Koi7（TEAM-ASSET-001-C） |
| 3D-STG-005 | 现代永昌堡展示设施 | 文化展板、展示台候选 | P3 | 尾声 | 历史与现代区分 | 规划 | Koi7（TEAM-ASSET-001-C） |
