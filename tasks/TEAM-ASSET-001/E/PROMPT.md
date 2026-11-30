# TEAM-ASSET-001-E · 道具与生活设施

负责人显示名 **zzzkf**，GitHub `ZhouKefan`。泠朔复核，浮风最终验收。任务分支 `task/TEAM-ASSET-001-E-props`，从 `modeling-list` 建立并向该分支提 PR。使用 `$yongchang-asset-workflow`。开始前阅读[组员工具指南](../../../docs/TEAM_MODELING_TASK_GUIDE.md)、[生产规范](../../../docs/3D_ASSET_PRODUCTION_STANDARD.md)和本包[验收表](ACCEPTANCE.md)。

从[统一开工提示词](../../../README.md#发给组员-codex-的统一开工提示词)启动 Codex。身份与权限核对后，从仓库读取[完整开工指南](../../../docs/TEAM_CODEX_ONBOARDING.md)并完成[总设计阅读与回报](../../../docs/TEAM_CODEX_ONBOARDING.md#3-总设计必读首次回报和个人任务)，再选资产。已登记的同槽模型查[YC-012A 对照](../YC012A_CONTRACT_REVIEW.md)及对应实例规格。

## 同时开工时先做什么

先按木箱试件做木桶、竹筐、货架和首批码头货物，并同时推进铁匠工具及小木船的独立件。木箱 v01 先复用与核对。

负责可移动家具、铁匠与农具、船及船具、码头货物、训练靶桩和生活陈设。静态件使用底面原点；带盖、摇杆、桨等独立分组，手持物记录握点。雕纹和历史器具外观按批准参照。

## 资产与依赖

[本包完整资产 ID、用途、优先级和制作类型](ASSETS.md)。逐项核对[制作说明](PRODUCTION.md)中的几何、色系、拆件、局部图、验收和提交路径。D 给船靠岸高度与码头接口，C 给室内净空与摆位限界；角色组提供手部规格，军事兵器由 B 负责。 共用接口见[设计依据](../BASELINES.md)和[机读资产契约](../ASSET_CONTRACT_CANDIDATE.json)。

木箱图和 v01 模型用于静态交付，门图看刚体轴点，铁锤图看手持位置。 参考入口为[四类参考和生成记录](../../../docs/3D_ASSET_PILOT_PLAN.md)、[顾溯川概念](../../../asset_records/images/TEAM-ASSET-001_GuSuchuan_REFERENCE_BOARD.png)和[木箱静态样板](../../../asset_records/models/3D-FUR-005_v01/REPORT.md)。按任务卡尺寸和审批参考自己生成此资产的正、侧、斜俯视，活动件补拆件或开闭，保存最终 PNG、提示词和来源，审图通过后，在同一 Codex 聊天实际打开批准 PNG，再用 Blockbench MCP 制作。待其他人确认的尺寸或接口写 TBD，先做独立部件。

普通同系列道具参照可成批提交，每件自行生成并保留专属批准 PNG 和提示词。承担主要通行或剧情的关键建筑、主桥和码头等按资产单独确认。已批准的其他件可以先做。

## 交付和改动范围

每件提交到 `asset_records/models/<资产ID>_vNN/`。普通模型交参考、提示词、BBMODEL、GLB、预览、报告和校验值。人物模块另附 `modules/<模块ID>/<版本>/model.bbmodel`、`albedo.png`、`module.json`，读[母版说明](../../../asset_records/standards/ASSET-BASE-001-R1/README.md)。接入负责人从模块装配候选，资产级独立 GLB 跟随任务卡。只修改本包登记和候选产物；共享接口、地图摆放、游戏运行时数据与正式入口由对应负责人处理。
