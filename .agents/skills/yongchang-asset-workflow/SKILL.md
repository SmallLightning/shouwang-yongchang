---
name: yongchang-asset-workflow
description: 按《守望·永昌》的任务卡生成小体素资产参照、审图、在 Blockbench 建模并交付 BBMODEL、GLB 与验收记录。适用于本仓库建模与资产复核任务。
---

# 《守望·永昌》资产工作流

用根目录 README 的统一开工提示词启动。先取得成员自报身份，再核对当前 GitHub 登录和私有仓库权限，从最新版 modeling-list 完整读取 docs/TEAM_CODEX_ONBOARDING.md，按身份表确认唯一匹配。按第 3 节顺序读总设计和协作规范，回报守望主题、1556 开放聚落、真实 3D、共用三视角、灰模接口、顾溯川归属及史实与虚构边界。后续决策优先，探索相机用 D044 固定轻微透视。确认后读本包 PROMPT、ACCEPTANCE、ASSETS、PRODUCTION，按分工选真实资产 ID。人物再读 docs/character_design/ 的档案和专属提示词。顾溯川由浮风本人制作。

已登记实例从 tasks/TEAM-ASSET-001/YC012A_CONTRACT_REVIEW.md 定位 YC012A_TEAM_CONTRACT.json 的 byAsset、visual_variants 和 building_instances。使用逐实例尺寸、锚点和分件，保留逻辑碰撞、剧情触发与 1H。其余规格用原规划或 TBD，未核只暂停受影响的接口。五包并行。

## 从参照到交付

1. 用浮风确认的木箱图约束立体小体素风格，使用相应类型图理解结构或时序。为本资产生成自己的参照。固定各视图的比例和部件，保存所选参考 PNG、最终提示词、参照来源和出图工具。先走任务卡约定的参照审图。同一聊天实际打开批准 PNG 后才建模。重要人物提交设计卡及总览、头脸束发、衣装披风、配饰鞋靴的独立局部图。
2. 用 Blockbench 的 Generic Model 搭灰模。Codex 操作本机 Blockbench 时先用 MCP `get_state` 核对连接，再创建此资产的独立标签页。按组员指南使用三套配套 Skill。按实际批准参照推进。普通同系列道具可分批一起审图，每件记录图号。重要人物、关键建筑及关键通行件逐个审图。完成灰模后，用正视、侧视与高位斜俯视检查尺寸、剪影和几何方阶，再处理 UV、贴图和细节。
3. 静态件按底面中心放原点。开合件把活动部件独立分组，核对转轴。手持件记录握点和朝向。人物制作先读 asset_records/standards/ASSET-BASE-001-R1/README.md。仅对已确认的兼容体型使用 27 骨核心，授权英雄可使用 36 骨扩展。每模块交 model.bbmodel、albedo.png、module.json，做 lint、覆盖配置、装配图集及姿势检查。接入人从资产版本 modules/<模块ID>/<版本>/ 收集批准三件套到母版工作副本的同级 modules 路径。逐件检查模块 ID 和版本，按开工文件中的接入步骤复验。旧顾溯川继续用原候选。需蒙皮或动画的资产按任务卡验证 GLB。水波类特效按需交材质或粒子实现与时序预览。
4. 按任务卡把最终参照、提示词、同版 BBMODEL 和 GLB、实际 Blockbench 预览和报告放在同一资产版本目录。复用和标准条目按逐项制作说明交源和对照。需交 GLB 的模型验证单文件能读取几何和纹理，按要求附 Dora 实机证据。清单保持一条资产的入口能打开同版交付。
5. 只更新该任务的资产条目和交付目录。记录未完成的验证，PR 目标以 Issue 指定分支为准，由浮风验收和合并。
