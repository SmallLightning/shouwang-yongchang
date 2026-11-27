# 守望·永昌

> 一座城的守望，百年的传承。

《守望·永昌》是以永昌堡及其周边水乡为背景的历史叙事与轻策略游戏。第一章从 1556 年的水乡码头开始。

## 运行基础版本

使用 Dora SSR 1.10.2。将这个仓库克隆到 Dora 工作空间，再在 Web IDE 的工作空间里打开 `init.ts`，选择 **Build** 和 **Run**。仓库附有对应的 `init.lua`，可从项目入口运行。看到菱形地面和橙色占位角色后，可在日志里核对 `[YC-000A] roots=1, children=2, camera=YC-000A`。停止后会输出 `[YC-000A] scene cleaned`。

`main` 保存 YC-000A 的最小可运行基础。场景、相机和角色候选的验收进度见[团队交接](handoff/TEAM_STATUS.md)。[YC-000A 原始验收报告](tasks/YC-000A/REPORT.md)

## 分支与组员任务

当前分支为建模清单。组员从[建模指南](docs/TEAM_MODELING_TASK_GUIDE.md)开始，按 Issue 领取[清单](docs/3D_ASSET_CATALOG.md)中的资产。从[四类参照](docs/3D_ASSET_PILOT_PLAN.md)看风格和结构，[木箱 v01](asset_records/models/3D-FUR-005_v01/REPORT.md)可用来核对交付形式。

- [建模清单分支](https://github.com/SmallLightning/shouwang-yongchang/tree/modeling-list)汇总资产清单、任务流程、四张类型参照和木箱试件。领任务时以 Issue 指定的分支为准。
- 组员按任务卡从指定分支建立个人任务分支，提交 PR，附测试与报告。浮风验收和合并。
- 美术资产任务在仓库目录打开 Codex 后可调用 `$yongchang-asset-workflow`。首次准备工具、出图、建模和交付的步骤见建模清单分支的组员指南。

## 项目文档

- [游戏总设计](docs/GAME_DESIGN.md)
- [第一章](docs/CHAPTER_01.md)
- [地图设计](docs/MAP_DESIGN.md)
- [决策记录](docs/DECISIONS.md)
- [历史演绎规范](docs/HISTORICAL_ADAPTATION_GUIDELINES.md)
- [视觉交付规范](docs/VISUAL_DELIVERY_GUIDELINES.md)
- [团队协作规范](docs/TEAM_WORKFLOW.md)
- [AI 开发规范](AGENTS.md)

## 团队

浮风（fufeng）负责最终设计与验收。泠朔协助设计、任务拆解与复核。组员为 Koi7、zzzbhhh、柯、Jasmine、zzzkf。

## 建模生产与 GitHub 工作流

[组员 Codex 一键开工文件](docs/TEAM_CODEX_ONBOARDING.md)可直接作为附件交给组员 Codex。

建模开工先完成[总设计阅读与首次回报](docs/TEAM_CODEX_ONBOARDING.md#3-总设计必读首次回报和个人任务)。

[TEAM-ASSET-001 五人任务入口](tasks/TEAM-ASSET-001/README.md)汇总任务卡、192 项制作说明、P0/P1 优先范围、模型交付和灰模接口。[人物及共享模块档案](docs/character_design/README.md)附有按角色拆分的参照图提示词。

- [3D 资产总目录 v0.2](docs/3D_ASSET_CATALOG.md)
- [3D 资产生产规范](docs/3D_ASSET_PRODUCTION_STANDARD.md)
- [GitHub 工作流](docs/GITHUB_WORKFLOW.md)
