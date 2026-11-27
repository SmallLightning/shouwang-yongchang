# TEAM-ASSET-001-D · 自然环境与水系

负责人显示名 **Jasmine**，GitHub `Seg1206`。泠朔复核，浮风最终验收。任务分支 `task/TEAM-ASSET-001-D-environment`，从 `modeling-list` 建立并向该分支提 PR。使用 `$yongchang-asset-workflow`。开始前阅读[组员工具指南](../../../docs/TEAM_MODELING_TASK_GUIDE.md)、[生产规范](../../../docs/3D_ASSET_PRODUCTION_STANDARD.md)和本包[验收表](ACCEPTANCE.md)。

从[统一开工提示词](../../../README.md#发给组员-codex-的统一开工提示词)启动 Codex。身份与权限核对后，从仓库读取[完整开工指南](../../../docs/TEAM_CODEX_ONBOARDING.md)并完成[总设计阅读与回报](../../../docs/TEAM_CODEX_ONBOARDING.md#3-总设计必读首次回报和个人任务)，再选资产。已登记的同槽模型查[YC-012A 对照](../YC012A_CONTRACT_REVIEW.md)及对应实例规格。

## 同时开工时先做什么

草地/泥土过渡、柳树/草簇和石砌河岸可并行先做。启动主桥、便桥、码头平台与道路接口比对，尺寸未定时先交模块结构和接缝方案。

负责地形、农田、树草、水系、道路桥梁、岸角及码头固定平台。水面交基础几何/高度接口，涟漪、风动和光照由游戏线处理。共用材质和色板先提案，由中央确认后作为版本化共享依赖。

## 资产与依赖

[本包完整资产 ID、用途、优先级和制作类型](ASSETS.md)。逐项核对[制作说明](PRODUCTION.md)中的几何、色系、拆件、局部图、验收和提交路径。D 对 C 提供地坪与插接方向，对 E 提供水位、靠岸、码头和船具接点；游戏线确认可行走面、通行与河面材质行为。 共用接口见[设计依据](../BASELINES.md)和[机读资产契约](../ASSET_CONTRACT_CANDIDATE.json)。

木箱图仅提供小体素尺度风格，水波图提供效果时序。桥、岸、农田位置沿用正式空间关系。 参考入口为[四类参考和生成记录](../../../docs/3D_ASSET_PILOT_PLAN.md)、[顾溯川概念](../../../asset_records/images/TEAM-ASSET-001_GuSuchuan_REFERENCE_BOARD.png)和[木箱静态样板](../../../asset_records/models/3D-FUR-005_v01/REPORT.md)。按任务卡尺寸和审批参考自己生成此资产的正、侧、斜俯视，活动件补拆件或开闭，保存最终 PNG、提示词和来源，审图通过后，在同一 Codex 聊天实际打开批准 PNG，再用 Blockbench MCP 制作。待其他人确认的尺寸或接口写 TBD，先做独立部件。

普通同系列道具参照可成批提交，每件自行生成并保留专属批准 PNG 和提示词。承担主要通行或剧情的关键建筑、主桥和码头等按资产单独确认。已批准的其他件可以先做。

## 交付和改动范围

每件提交到 `asset_records/models/<资产ID>_vNN/`。普通模型交参考、提示词、BBMODEL、GLB、预览、报告和校验值。人物模块另附 `modules/<模块ID>/<版本>/model.bbmodel`、`albedo.png`、`module.json`，读[母版说明](../../../asset_records/standards/ASSET-BASE-001-R1/README.md)。接入负责人从模块装配候选，资产级独立 GLB 跟随任务卡。只修改本包登记和候选产物；共享接口、地图摆放、游戏运行时数据与正式入口由对应负责人处理。
