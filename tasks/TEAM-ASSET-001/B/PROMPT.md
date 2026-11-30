# TEAM-ASSET-001-B · 军事人物与装备

负责人显示名 **zzzbhhh**，GitHub `Hbzzz`。泠朔复核，浮风最终验收。任务分支 `task/TEAM-ASSET-001-B-military`，从 `modeling-list` 建立并向该分支提 PR。使用 `$yongchang-asset-workflow`。开始前阅读[组员工具指南](../../../docs/TEAM_MODELING_TASK_GUIDE.md)、[生产规范](../../../docs/3D_ASSET_PRODUCTION_STANDARD.md)和本包[验收表](ACCEPTANCE.md)。

从[统一开工提示词](../../../README.md#发给组员-codex-的统一开工提示词)启动 Codex。身份与权限核对后，从仓库读取[完整开工指南](../../../docs/TEAM_CODEX_ONBOARDING.md)并完成[总设计阅读与回报](../../../docs/TEAM_CODEX_ONBOARDING.md#3-总设计必读首次回报和个人任务)，再选资产。已登记的同槽模型查[YC-012A 对照](../YC012A_CONTRACT_REVIEW.md)及对应实例规格。

## 同时开工时先做什么

先为弓箭手、长枪兵、刀盾兵和基础敌方近战兵做可辨识的轮廓与灰模；独立推进三种兵器的游戏视觉代理、盾和箭囊。

人物尽量使用 27 骨核心，装备按任务卡独立命名并记录握点与朝向。形制以审批参考为准。预备队引用现有三兵种，首轮登记复用。第一人称配件/视图走游戏线接口联调；不覆盖已有独立持剑验证模型。

## 资产与依赖

[本包完整资产 ID、用途、优先级和制作类型](ASSETS.md)。逐项核对[制作说明](PRODUCTION.md)中的几何、色系、拆件、局部图、验收和提交路径。与 A 和中央对齐骨架。配备、持物动作、运行时挂载及状态切换由游戏线验证。E 做训练靶、木桩和有任务编号的工具。 共用接口见[设计依据](../BASELINES.md)和[机读资产契约](../ASSET_CONTRACT_CANDIDATE.json)。

顾溯川看人物体素风格；铁锤图看刚体握点表达。兵器和护具只按批准的视觉形制建模。 参考入口为[四类参考和生成记录](../../../docs/3D_ASSET_PILOT_PLAN.md)、[顾溯川概念](../../../asset_records/images/TEAM-ASSET-001_GuSuchuan_REFERENCE_BOARD.png)和[木箱静态样板](../../../asset_records/models/3D-FUR-005_v01/REPORT.md)。按任务卡尺寸和审批参考自己生成此资产的正、侧、斜俯视，活动件补拆件或开闭，保存最终 PNG、提示词和来源，审图通过后，在同一 Codex 聊天实际打开批准 PNG，再用 Blockbench MCP 制作。待其他人确认的尺寸或接口写 TBD，先做独立部件。

人物先从本包 ID 打开[已填写的角色档案和专属出图指令](../../../docs/character_design/README.md)。已批准的原方案可引用，成员经[角色工作稿](../ROLE_DESIGN_CARD.md)记录本次修改和审定版本。用总览加头脸束发、衣装披风、配饰鞋靴独立分板，手持或特殊背面加图。重要人物逐个审图。

## 交付和改动范围

每件提交到 `asset_records/models/<资产ID>_vNN/`。普通模型交参考、提示词、BBMODEL、GLB、预览、报告和校验值。人物模块另附 `modules/<模块ID>/<版本>/model.bbmodel`、`albedo.png`、`module.json`，读[母版说明](../../../asset_records/standards/ASSET-BASE-001-R1/README.md)。接入负责人按[收集与装配步骤](../../../docs/TEAM_CODEX_ONBOARDING.md#接入人收集模块)在独立母版工作副本中收集批准版本、检查 lint 并装配候选，资产级独立 GLB 跟随任务卡。只修改本包登记和候选产物；共享接口、地图摆放、游戏运行时数据与正式入口由对应负责人处理。
