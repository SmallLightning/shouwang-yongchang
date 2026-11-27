# TEAM-ASSET-001-C · 建筑与室内

负责人显示名 **Koi7**，GitHub `duyuxuan922`。泠朔复核，浮风最终验收。任务分支 `task/TEAM-ASSET-001-C-buildings`，从 `modeling-list` 建立并向该分支提 PR。使用 `$yongchang-asset-workflow`。开始前阅读[组员工具指南](../../../docs/TEAM_MODELING_TASK_GUIDE.md)、[生产规范](../../../docs/3D_ASSET_PRODUCTION_STANDARD.md)和本包[验收表](ACCEPTANCE.md)。

从[统一开工提示词](../../../README.md#发给组员-codex-的统一开工提示词)启动 Codex。身份与权限核对后，从仓库读取[完整开工指南](../../../docs/TEAM_CODEX_ONBOARDING.md)并完成[总设计阅读与回报](../../../docs/TEAM_CODEX_ONBOARDING.md#3-总设计必读首次回报和个人任务)，再选资产。已登记的同槽模型查[YC-012A 对照](../YC012A_CONTRACT_REVIEW.md)及对应实例规格。

## 同时开工时先做什么

先做普通独栋、联排与摊棚的可进入灰模，同时开始宗祠、粮仓和铁匠铺的分件、结构参考。

屋顶、墙体、门窗、固定台阶及内侧可见面分件。保留门洞、门槛、开向、屋顶显隐和拼接点。优先验证室内外衔接与可进入版本。城防、未完工墙段等按原年代保留，1556 使用开放聚落。

## 资产与依赖

[本包完整资产 ID、用途、优先级和制作类型](ASSETS.md)。逐项核对[制作说明](PRODUCTION.md)中的几何、色系、拆件、局部图、验收和提交路径。D 对接建筑地台到街道/河岸高度、桥坡与地块。装卸棚固定棚体由 C，码头平台由 D，E 做可移动家具、货物及独立工具。 共用接口见[设计依据](../BASELINES.md)和[机读资产契约](../ASSET_CONTRACT_CANDIDATE.json)。

门的结构参照用于门轴分件。MAP-003 v02 / MAP-007 C 约束空间关系，YC-006A v2 表约束比例比较，不更改布局。 参考入口为[四类参考和生成记录](../../../docs/3D_ASSET_PILOT_PLAN.md)、[顾溯川概念](../../../asset_records/images/TEAM-ASSET-001_GuSuchuan_REFERENCE_BOARD.png)和[木箱静态样板](../../../asset_records/models/3D-FUR-005_v01/REPORT.md)。按任务卡尺寸和审批参考自己生成此资产的正、侧、斜俯视，活动件补拆件或开闭，保存最终 PNG、提示词和来源，审图通过后，在同一 Codex 聊天实际打开批准 PNG，再用 Blockbench MCP 制作。待其他人确认的尺寸或接口写 TBD，先做独立部件。

普通同系列道具参照可成批提交，每件自行生成并保留专属批准 PNG 和提示词。承担主要通行或剧情的关键建筑、主桥和码头等按资产单独确认。已批准的其他件可以先做。

## 交付和改动范围

每件提交到 `asset_records/models/<资产ID>_vNN/`。普通模型交参考、提示词、BBMODEL、GLB、预览、报告和校验值。人物模块另附 `modules/<模块ID>/<版本>/model.bbmodel`、`albedo.png`、`module.json`，读[母版说明](../../../asset_records/standards/ASSET-BASE-001-R1/README.md)。接入负责人从模块装配候选，资产级独立 GLB 跟随任务卡。只修改本包登记和候选产物；共享接口、地图摆放、游戏运行时数据与正式入口由对应负责人处理。
