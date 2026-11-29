# 守望·永昌

> 一座城的守望，百年的传承。

《守望·永昌》是以永昌堡及其周边水乡为背景的历史叙事与轻策略游戏，使用 Dora SSR 1.10.2 开发。

## ⚠️ 团队协作与分支规范（必读）

- **`main` 为主干基线分支，禁止直接向 `main` 推送修改。**
- **所有队员及后续任何修改，请先从最新 `main` 拉取并新建独立开发分支**（如 `feat/xxx`、`fix/xxx` 或 `task/YC-XXX-short-name`）：
  ```bash
  git fetch origin
  git switch main
  git pull --ff-only origin main
  git switch -c feat/你的修改简述
  # 开发、自测并提交后推送自己的分支：
  git push -u origin feat/你的修改简述
  ```
- **合并到 `main` 统一由项目负责人 浮风 审核并执行 Pull Request 合并**。详细协作与美术资产提交流程见 [GitHub 工作流](docs/GITHUB_WORKFLOW.md)。

## 快速启动 V6 完整可玩版

在 Windows PowerShell 下运行（需已安装 Dora SSR 1.10.2）：

```powershell
powershell -ExecutionPolicy Bypass -File "tasks\YC-CAMERA-001A\chapter_complete\full_campaign_v6\run.ps1" -Mode campaign
```

常用调试入口：`-Mode chapter1` / `chapter2` / `chapter3` / `chapter4` / `epilogue` / `homestead`。

## 运行基础版本（YC-000A）

将仓库克隆到 Dora 工作空间，再在 Web IDE 中打开 `init.ts` 选择 **Build** 和 **Run**（仓库附带 `init.lua`）。验收进度见[团队交接](handoff/TEAM_STATUS.md)。[YC-000A 原始验收报告](tasks/YC-000A/REPORT.md)

## 分支与组员任务

当前分支为建模清单。组员从[建模指南](docs/TEAM_MODELING_TASK_GUIDE.md)开始，按 Issue 领取[清单](docs/3D_ASSET_CATALOG.md)中的资产。从[四类参照](docs/3D_ASSET_PILOT_PLAN.md)看风格和结构，[木箱 v01](asset_records/models/3D-FUR-005_v01/REPORT.md)可用来核对交付形式。

- [建模清单分支](https://github.com/SmallLightning/shouwang-yongchang/tree/modeling-list)汇总资产清单、任务流程、四张类型参照和木箱试件。领任务时以 Issue 指定的分支为准。
- 组员按任务卡从指定分支建立个人任务分支，提交 PR，附测试与报告。浮风验收和合并。
- 美术资产任务在仓库目录打开 Codex 后可调用 `$yongchang-asset-workflow`。首次准备工具、出图、建模和交付的步骤见建模清单分支的组员指南。

## 项目文档

设计优先级：**游戏总设计案 → 镜头语言与电影化演出规范 → 第一章剧情 → 决策记录**。所有后续场景、剧情、动作、UI、音效、音乐和Codex/Gemini提示词必须遵守镜头规范。

- [游戏总设计](docs/GAME_DESIGN.md)
- [镜头语言与电影化演出规范（优先级仅次于总设计案）](docs/CAMERA_DIRECTION_AND_CINEMATIC_GUIDE.md)
- [示意模型动作与音效/音乐制作指导](docs/PLACEHOLDER_ANIMATION_AUDIO_GUIDE.md)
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

- [3D 资产总目录 v0.2](docs/3D_ASSET_CATALOG.md)
- [3D 资产生产规范](docs/3D_ASSET_PRODUCTION_STANDARD.md)
- [GitHub 工作流](docs/GITHUB_WORKFLOW.md)
