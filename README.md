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

### 发给组员 Codex 的统一开工提示词

接受仓库邀请后，五位组员把下面这一段复制到自己的 Codex 新聊天即可。Codex 从 GitHub 读取[完整开工指南](docs/TEAM_CODEX_ONBOARDING.md)。

```text
请按《守望·永昌》的建模流程带我开工。先问我「你是哪个组员？请提供 GitHub 用户名或微信网名（队内显示名）。」等我回答后再操作仓库。如果我已经明确给了身份，就不用再问。核对我实际登录的 GitHub 账号和仓库权限，从私有仓库 https://github.com/SmallLightning/shouwang-yongchang 的最新 modeling-list 分支读取完整的 docs/TEAM_CODEX_ONBOARDING.md，再按最新版身份表确认我唯一对应的任务包，严格执行开工流程。已有本地副本时，先核对 origin、当前分支和工作区，保留已有工作。若无法访问，请提示我先接受邀请或登录正确账号。若读不到文件，说明原因，不要猜测内容。
```

建模开工先完成[总设计阅读与首次回报](docs/TEAM_CODEX_ONBOARDING.md#3-总设计必读首次回报和个人任务)。

[TEAM-ASSET-001 五人任务入口](tasks/TEAM-ASSET-001/README.md)汇总任务卡、192 项制作说明、P0/P1 优先范围、模型交付和灰模接口。[人物及共享模块档案](docs/character_design/README.md)附有按角色拆分的参照图提示词。

- [3D 资产总目录 v0.2](docs/3D_ASSET_CATALOG.md)
- [3D 资产生产规范](docs/3D_ASSET_PRODUCTION_STANDARD.md)
- [GitHub 工作流](docs/GITHUB_WORKFLOW.md)
