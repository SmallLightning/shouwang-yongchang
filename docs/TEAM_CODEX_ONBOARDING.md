# 《守望·永昌》组员 Codex 一键开工指令

组员接受 GitHub 邀请后，把[仓库 README 的统一开工提示词](../README.md#发给组员-codex-的统一开工提示词)发到自己的 Codex 新聊天。本文件和所需团队资料都由 Codex 从 `modeling-list` 读取。

**启动时先问身份，再操作仓库。** 第一条消息未明确给出身份时，先问以下问题并等待回复。

> 你是哪个组员？请提供 GitHub 用户名或微信网名（队内显示名）。

先取得成员自报身份，再核对实际登录与仓库权限，读完仓库内这份指南后按第 1 节的身份表匹配。首条消息已给出身份时跳过提问，匹配后复述队内显示名、GitHub 用户名与任务包。身份确认前暂停个人任务、建模工具配置和出图。

## 1. 用身份找到唯一任务包

| 微信网名／队内显示名 | GitHub 用户名 | 本人任务卡 | 专项工作 | 个人分支 |
| --- | --- | --- | --- | --- |
| 柯 | `Octidote` | `tasks/TEAM-ASSET-001/A/PROMPT.md` | 居民与剧情人物 | `task/TEAM-ASSET-001-A-residents` |
| zzzbhhh | `Hbzzz` | `tasks/TEAM-ASSET-001/B/PROMPT.md` | 军事人物与装备 | `task/TEAM-ASSET-001-B-military` |
| Koi7 | `duyuxuan922` | `tasks/TEAM-ASSET-001/C/PROMPT.md` | 建筑与室内 | `task/TEAM-ASSET-001-C-buildings` |
| Jasmine | `Seg1206` | `tasks/TEAM-ASSET-001/D/PROMPT.md` | 自然环境与水系 | `task/TEAM-ASSET-001-D-environment` |
| zzzkf | `ZhouKefan` | `tasks/TEAM-ASSET-001/E/PROMPT.md` | 道具与生活设施 | `task/TEAM-ASSET-001-E-props` |

匹配时去掉首尾空格。GitHub 用户名大小写不敏感，队内显示名须精确匹配。若两种名称都提供，须指向同一行。未知、冲突或提及多名成员时，暂停并只请对方澄清自己的一个 GitHub 用户名或队内显示名。不要自动领取任务。

自报身份用于选择任务。确认访问权限时使用成员实际登录的 GitHub 账号，实际用户名须与表中匹配。待邀请时由成员自行接受。登录名不一致时暂停个人任务，由成员切换到正确账号。

完成身份与权限核对后，按第 3 节顺序读 11 份总设计并回报理解，再打开个人任务、配置建模工具、选择资产和制作。后续仍用同一个 Codex 聊天从 Image 生成参照推进到读图建模。五包并行，P0/P1 优先，P2/P3 按时间与阶段推进，游戏线以灰模同步开发。

仓库为私有的 [SmallLightning/shouwang-yongchang](https://github.com/SmallLightning/shouwang-yongchang)。`main` 是游戏基础版本，`modeling-list` 是本批建模与复核基线。五个任务已发布，按上表的队内显示名查对应 Issue。[A #1](https://github.com/SmallLightning/shouwang-yongchang/issues/1) · [B #2](https://github.com/SmallLightning/shouwang-yongchang/issues/2) · [C #3](https://github.com/SmallLightning/shouwang-yongchang/issues/3) · [D #4](https://github.com/SmallLightning/shouwang-yongchang/issues/4) · [E #5](https://github.com/SmallLightning/shouwang-yongchang/issues/5)。登录自己的账号后核对访问权限，从已发布基线开工。

## 2. 首次在成员本机配置

收到成员身份后先做下列 Git 与账号自检，确认可访问最新基线并核对身份表。读完第 3 节总设计并回报理解后，再回来配置建模工具。

先盘点已有工具。可用工具继续用；某一步确实需要成员安装授权、登录、点击或提供 PNG 时，报出具体缺项并请成员完成那一步。用成员自己电脑查到的路径。每个步骤按实际结果报告。

### Git 与仓库访问

在终端运行：

```powershell
git --version
git ls-remote --heads https://github.com/SmallLightning/shouwang-yongchang.git
```

终端找不到 Git 时，请成员确认安装权限，再从 [Git 官方安装页](https://git-scm.com/install/windows) 安装；GitHub CLI 可选，从 [GitHub CLI 官网](https://cli.github.com/) 获取。

已有 GitHub CLI 时，用 `gh api user --jq .login` 确认当前 API 登录名。也可在 GitHub 网页点击头像，核对登录名，再确认能访问私有仓库。`gh` 用于快捷操作，Git 命令和浏览器 GitHub 页面也可完成提交。若 Git 访问被拒绝，确认已接受邀请，再由成员用自己的账号登录。认证和安装操作遵循本机提示。

从成员选定的开发目录打开干净副本：

```powershell
git clone --branch modeling-list https://github.com/SmallLightning/shouwang-yongchang.git
cd shouwang-yongchang
git status --short --branch
git remote -v
```

已有副本先运行 `git remote get-url origin`、`git branch --show-current` 和 `git status --short --branch`。只有 `origin` 指向本仓库、当前是 `modeling-list` 且工作区干净时，才在该副本更新。

```powershell
git fetch origin
git pull --ff-only origin modeling-list
git rev-parse HEAD origin/modeling-list
```

当已有修改、当前分支不同、不能快进或最后两个提交号不一致时，保留现有工作区，从成员选定的独立目录检出 `modeling-list`。核对提交后，在仓库内实际打开并完整读取 `docs/TEAM_CODEX_ONBOARDING.md`。若因权限读不到，请成员接受 GitHub 邀请或登录正确账号。若远端缺文件，报告实际缺项和分支，暂停受影响的工作。

### Blockbench 与三套 Codex Skill

安装或确认 [Blockbench 5.2.2 桌面版](https://github.com/JannisX11/blockbench/releases/tag/v5.2.2)，位置由成员自选，建模使用 **Generic Model（通用模型）**。先检查本机是否已有对应 Skill。经成员允许安装时，使用 `$skill-installer`：

| 安装名 | GitHub 仓库 | 分支 | 路径 |
| --- | --- | --- | --- |
| `blockbench-mcp-modeling` | [sosadly/blockbench-mcp](https://github.com/sosadly/blockbench-mcp) | `main` | `skills/blockbench-mcp-modeling` |
| `blockbench-pixel-art` | [SwagRee/BlockBenchMCP](https://github.com/SwagRee/BlockBenchMCP) | `main` | `skills/blockbench-pixel-art/openai` |
| `blockbench-model-bridge` | [wu-xiao-ya/codex-skill-blockbench-model-bridge](https://github.com/wu-xiao-ya/codex-skill-blockbench-model-bridge) | `main` | `blockbench-model-bridge` |

在成员电脑先核对系统 Skill 提供的安装脚本和 `--help`。上述源路径已核对。安装前检查来自该仓库的 `SKILL.md`、附带脚本和源码来源，记录实际使用的 upstream commit 或版本。下列 PowerShell 示例中的 `$skillInstallerPath` 填本机发现的 `install-skill-from-github.py` 路径；已安装同名 Skill、文档和资源齐全时，记录所在目录并跳过该行。

```powershell
$skillInstallerHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE '.codex' }
$skillInstallerPath = Join-Path $skillInstallerHome 'skills/.system/skill-installer/scripts/install-skill-from-github.py'
Test-Path -LiteralPath $skillInstallerPath
python $skillInstallerPath --help
python $skillInstallerPath --repo sosadly/blockbench-mcp --ref main --path skills/blockbench-mcp-modeling --name blockbench-mcp-modeling
python $skillInstallerPath --repo SwagRee/BlockBenchMCP --ref main --path skills/blockbench-pixel-art/openai --name blockbench-pixel-art
python $skillInstallerPath --repo wu-xiao-ya/codex-skill-blockbench-model-bridge --ref main --path blockbench-model-bridge --name blockbench-model-bridge
```

可用 `git ls-remote https://github.com/<组织>/<仓库>.git refs/heads/main` 记录源分支 SHA。需要复现同一版本时，把对应的 `--ref main` 换为已核对的提交 SHA。安装完从仓库目录新开 Codex，确认三项可通过 `$` 调用。本项目的共享 Skill 随仓库提供，入口为 `.agents/skills/yongchang-asset-workflow/SKILL.md`。完成第 3 节总设计阅读后，读取该文件并调用 `$yongchang-asset-workflow`，配合上述三套 Skill。团队约定、实际工具和本任务卡优先于第三方 Skill 中的其他 MCP 示例。

### Blockbench MCP

Skill 提供工作方法；MCP 负责让 Codex 控制本机 Blockbench 窗口。保持 Blockbench 打开。

1. 下载经实测的 [`blockbench_mcp.js`](https://raw.githubusercontent.com/sikorafranciszek/blockbench-mcp-addon/16a68be2a2ed516f95ddebb7724492cbb4ce9f8f/plugin/blockbench_mcp.js)。来源为 [sikorafranciszek/blockbench-mcp-addon](https://github.com/sikorafranciszek/blockbench-mcp-addon) 的固定提交 `16a68be2a2ed516f95ddebb7724492cbb4ce9f8f`，文件 SHA-256 为 `86deff54ea090f79c585ace8643caa5f73c5a58bf9d4e30e6b98c344071e601f`。
2. 在 Blockbench 选 **File → Plugins → Load Plugin from File**，打开该文件，按界面完成本机网络授权。进入 **Tools → MCP Server** 查看地址。默认地址为 `http://127.0.0.1:3939/mcp`；实际端口以界面为准，连接保留在本机回环地址。
3. 在 Codex **设置 → MCP servers → Add server** 选 **Streamable HTTP**，名称 `blockbench`，填写本机地址，保存后重启 Codex。也可运行：

```powershell
codex mcp add blockbench --url http://127.0.0.1:3939/mcp
codex mcp list
```

4. 在本机 Codex 调用 MCP 的 `get_state`，确认实际返回 Blockbench 版本与当前项目。联不通时检查 Blockbench 是否开着、插件是否已启用、端口及 Codex 配置。成员需操作弹窗时明确请他操作。工具在本机确认可用后，才可新建或编辑模型。

### 出图、Python 与 Dora

- 确认负责开工的 **同一个 Codex 聊天**有实际的 Image／imagegen 能力，能输出本地 PNG，随后能用附件、读图工具或实际预览打开它。若该会话无法出图，请成员用自己可用的图像生成工具生成后把 PNG 附加到这个聊天，并提供最终提示词与来源。在收到实际 PNG 前，可整理任务规格和图像提示词。
- 人物模块需要 Python。以仓库中的 `asset_records/standards/ASSET-BASE-001-R1/README.md` 和 `requirements.txt` 为准。现有复现记录用 Python 3.12、NumPy 与 Pillow。见本文第 5 节的本地检查命令。
- Dora 实机由任务卡决定，仓库基线使用 **Dora SSR 1.10.2**，既有测试记录自报 1.10.2.10。需做实机的成员核对自己的 Dora 版本和真实接口，保持正式地图、碰撞和入口归游戏线。实机未跑则在报告标记待验证。

## 3. 总设计必读、首次回报和个人任务

已确认身份权限并检出实际任务基线后，**先按顺序实际打开并阅读下面的文件，再选资产、生成图或操作模型**。任务索引此时只用来确定身份。后续决策对同一问题优先，例如 D042 保留三视角共用世界，D044 的轻微透视方案 B 更新 D041 的早期正交设想。

1. [README.md](../README.md)
2. [AGENTS.md](../AGENTS.md)
3. [docs/GAME_DESIGN.md](GAME_DESIGN.md)
4. [docs/CHAPTER_01.md](CHAPTER_01.md)
5. [docs/DECISIONS.md](DECISIONS.md)
6. [docs/MAP_DESIGN.md](MAP_DESIGN.md)
7. [docs/HISTORICAL_ADAPTATION_GUIDELINES.md](HISTORICAL_ADAPTATION_GUIDELINES.md)
8. [docs/TECHNICAL_ARCHITECTURE_3D.md](TECHNICAL_ARCHITECTURE_3D.md)（共享 v0.2 团队阅读版）
9. [docs/TEAM_WORKFLOW.md](TEAM_WORKFLOW.md)
10. [docs/3D_ASSET_PRODUCTION_STANDARD.md](3D_ASSET_PRODUCTION_STANDARD.md)
11. [docs/GITHUB_WORKFLOW.md](GITHUB_WORKFLOW.md)

如果必要文件缺失，先检查实际检出的 `modeling-list` 及远端提交。仍缺时报告具体路径及影响范围，可以继续工具自检和范围无关的独立工作。2D/Sprite 原型与早期正交提案保留为历史参考。当前制作以真实 3D 和 D044 轻微透视为准。

首次执行在选模型前，用自己的话回报理解并与上述文件自检。写实际读到的仓库、基线和文件，覆盖以下内容。

- 游戏讲守护家园、共同体与记忆。日常探索、历史叙事和轻策略防御共同服务「备、守、结、续」。
- 1556 第一章从水乡码头开始，是尚无完整永昌堡的开放聚落。尊重 MAP-003 v02 及后期筑堡的阶段边界。历史事实引用项目依据，人物容貌、虚构支线和未实证细节明确标识。
- 资产是真实 3D 精致小体素。探索用固定高位轻微透视，第一人称、指挥和平常探索共用角色、建筑、碰撞与世界状态。切视角保持状态连续。
- 按实际灰模实例的 H、包围盒、原点、朝向、墙屋顶门窗分件、碰撞和锚点制作。未核的值留 TBD。顾溯川专属模型由浮风负责。

自检理解与文件一致后再继续。若有冲突，根据后续决策核对。受影响的接口找游戏线和设计负责人确认，其他已明确资产可以推进。

接着打开本人 `PROMPT.md`、`ACCEPTANCE.md` 和 `ASSETS.md`。读组员指南、团队 Skill、资产总目录 v0.2、逐项制作说明及该资产契约。人物进一步查[已填写的档案和专属出图提示词](character_design/README.md)，核对历史依据、角色母体和骨架。资料入口为[五人任务索引](../tasks/TEAM-ASSET-001/README.md)。报出通过自检后的首个真实资产 ID。五人并行。

确认状态无冲突后，从 `modeling-list` 切到该包个人分支。以下以柯为例，其他人用第 1 节对应名称。远程或本地已有同名分支时先确认归属及进度。

```powershell
git status --short --branch
git switch -c task/TEAM-ASSET-001-A-residents
```

### 找到实际建模规格

先按资产 ID 查[灰模对照](../tasks/TEAM-ASSET-001/YC012A_CONTRACT_REVIEW.md)。当前登记的 38 个 ID 使用[YC-012A 团队机读规格](../tasks/TEAM-ASSET-001/YC012A_TEAM_CONTRACT.json) 中对应实例的 W×H×D、包围盒、局部轴、碰撞与锚点。保留同 ID 的所有变体和各自位置。实际运行测试只覆盖所列实例或行为。个人模型若会改变净空、碰撞或任务位置，由游戏线和设计负责人确认。造型和正式绑定按审图与验收。

其余 220 项用[全量目录与原规划契约](../tasks/TEAM-ASSET-001/ASSET_CONTRACT_CANDIDATE.json) 对照，未验证规格写 TBD。遇已标冻结的局部接口，先继续其他部件或资产。1H 沿用项目游戏成人标尺。R1 的 33.585 BB／2.0990625 GLB 是素材母版样高。

## 4. 门槛流程 · 生成参照，审图，同一聊天读图建模

**每件先出专属参考 PNG，再按任务卡发给负责人审图。通过后，在同一 Codex 对话用图片附件、读图工具或图片预览实际打开所有已批准 PNG。** 先写出各视角看见的比例、部件和锚点，再编辑 Blockbench。仅拿到文件名、文本提示词或搜索图时，继续准备规格，等实际生成 PNG。不同资产的出图、审图和获批建模可并行。普通同系列道具可把多张图一次提交，按 ID 列出图号并保留各自的原 PNG、提示词和审批结果。重要人物、关键建筑、主桥及码头逐项审。已获批的其他件继续做。复用与标准条目按制作说明记录既有参照或新接口对照，允许沿用已确认源。

团队参考入口为 `docs/3D_ASSET_PILOT_PLAN.md`。

- 木箱风格图 `asset_records/images/3D-FUR-005_REF_v02_20261127.png`。
- 门、锤与水波类型图分别为 `asset_records/images/3D-ANI-002_REF_DRAFT_v01_20261127.png`、`asset_records/images/3D-TOL-005_REF_DRAFT_v01_20261127.png`、`asset_records/images/3D-FXE-001_REF_DRAFT_v01_20261127.png`。
- 顾溯川概念板 `asset_records/images/TEAM-ASSET-001_GuSuchuan_REFERENCE_BOARD.png` 为全队风格参考。浮风本人制作其 8 项专属模型，组员从自己的资产 ID 开工。

用浮风认可的木箱示例约束小体素立体方阶，门、铁锤和水波候选用于结构、轴点、握点或时序。风格保持细密而可读的几何小方阶、接合层次和有方向的有限色块。避免粗棋盘纹、大块方砖感、写实纤维和平滑圆化。地图保持 1556 水乡阶段与任务边界。

| 类型 | 自生成参照板最低内容 |
| --- | --- |
| 静态道具／建筑件 | 正面、侧面、高位斜俯视与关键板厚。建筑补关键可见内侧、可进入结构或独立屋顶。 |
| 活动刚体 | 关闭和开启、局部转轴、相邻固定件，必要时拆件。 |
| 手持物 | 多角度、实物比例、握点、握持方向；重要装备另做手掌持握图。 |
| 特效 | 同一机位、尺度与中心，分阶段展示出现、变化、消退。 |
| 人物 | 同一角色完整总览，加以下三组独立放大的细节板；复杂结构按需单独补图。 |

### 人物设计卡和实际顾溯川案例

人物先读已填写的角色档案及该角色的总览、头脸束发、服装、配饰鞋靴和必要手持分板提示词。将现有档案带入 `tasks/TEAM-ASSET-001/ROLE_DESIGN_CARD.md` 的工作副本，仅登记本任务适用的内容、建议修改及审定版本。确认剧情身份与职能、年龄感、体型比例、面部、头发、服饰层次、配色、视觉锚点、配饰装备、骨架动作与历史边界。重要历史人物的生平、年龄与服饰史实以批准证据为准，未有证据的视觉设定写**原创候选**。普通居民和兵种可以按职业或兵种设计族分件复用。

沿用浮风与泠朔的顾溯川流程：第一张总览统一正面、左侧、右侧、背面、斜侧、头像、动作气质和色板；随后至少出**头脸与束发、服装与交领／披风、配饰与鞋靴**三张单独放大板。手持件、手掌握持与背面特殊结构另画。配饰放大图交前后厚度、留白、受力连接点与左右不对称。顾溯川总图曾让玉佩读成整环，最终按单独审定的**断环、独立碎片和短穗**细节做。遇到类似冲突先写明图号、部件和差异，按负责人确认的优先依据继续。图中尺寸文字用于展示，真正尺寸按任务卡。

### 可复制的中文出图提示词

每次选一个资产、一个视图组。给生成工具附批准的团队图及本资产已有的一致性图。保留替换后实际发送的最终文字。

```text
普通道具：为《守望·永昌》1556 水乡的[资产ID、用途]做建模参照板。
以批准木箱图约束清楚的小体素几何方阶，以[对应类型图]对照结构。
宽高深和朝向为[任务口径]，材质与色板为[材料和配色]。
同一物件正面、侧面、斜俯视尺寸和分件一致；补[关键板厚/网格接合/拆件]。
若需活动或持握，加[静止与启动态/转轴/手部握点和方向]。纯色底，清楚分视图。

重要人物总览：沿用[角色设计卡]和[已审图风格锚点]，为[角色名]制作同尺度设定板。
画正面、左或右侧、背面、斜侧、头像、动作气质和配色。
保持[体型比例/脸型与年龄感/身份/发型/服装层次/视觉锚点]一致。
把[历史依据]与[原创候选]分开表达，未经确认的配饰结构留给局部图。

局部·头脸与束发：只画[角色名]头部。以总览同一人物为准，给正侧背及束发拆件。
放大眉眼、下颌、刘海层次、固定发冠的方式和两侧差异。注明哪些几何层从侧面露出。

局部·交领、服装和披风：只画上衣与披风组。正侧背表现交领、内外衣层、袖口、
披风的固定侧、下摆厚度与抬臂的让位范围。保留不同层之间的空隙。

局部·配饰和鞋靴：只画饰件及鞋靴组。给前后侧视、挂点、台阶厚度与必要拆件。
复杂配饰再单独拆图。断环玉佩要表现断口、独立碎片、短穗和实际连接。

局部·装备与持握：只画游戏装备和握持关系。给正侧、握柄朝向、手与物件接触，
同时保留手腕转轴与外置挂点。背面特殊结构另用一张板检查遮挡与连接。

特效时序：在同机位与同一中心给出[效果]的触发、发展和消退。标清层次与范围，
以任务卡的数据定大小和时长。
```

将批准图按内容保存为 `REFERENCE_MAIN.png`、`REFERENCE_DETAIL_HEAD_HAIR.png`、`REFERENCE_DETAIL_CLOTH_CAPE.png`、`REFERENCE_DETAIL_ACCESSORIES.png`、`REFERENCE_DETAIL_WEAPON.png` 或独立挂点、开合、时序板。普通单图可用 `REFERENCE.png`。在 `REFERENCE_PROMPT.md` 对每张记录文件名、最终提示词、模型或工具及版本、参考来源、选用版本和审批说明。留原 PNG。

## 5. 在同一个 Codex 聊天制作与核对

将下面的操作指令与第 4 节批准 PNG 一起送给当前 Codex：

```text
调用 $yongchang-asset-workflow、$blockbench-mcp-modeling、$blockbench-pixel-art、
$blockbench-model-bridge。先实际打开每张批准的本地参照 PNG，列出用于制作的
轮廓、主要部件、左右差异、活动方式、原点或挂点。与任务卡冲突先核对。

用 Blockbench MCP get_state 检查本机连接。开一个独立 Generic Model 标签页。
灰模先分组、定真实尺寸、比例、原点和朝向，抓实际正、侧、背和游戏斜俯预览。
通过后做 UV、贴图、分层和细节。静态模型保持刚体，活动件用独立部件和局部轴，
手持件标握点。仅蒙皮角色用批准的核心或扩展骨架和动作。
导出同版 BBMODEL 与 GLB，用相同机位对照参照图，检查厚度、门轴、握点、
配饰、悬空、重影、穿插和贴图。缺失部件补局部图及差异，再从最小可改动结构修。
```

人物母版由 `asset_records/standards/ASSET-BASE-001-R1/` 随分支分发。27 骨核心适用于确认兼容的体型，授权角色使用 36 骨扩展。旧顾溯川原 GLB 保留。模块文件的相对位置在任务指定版本目录中的 `modules/<模块ID>/<版本>/`，每件三份必配：`model.bbmodel`、`albedo.png`、`module.json`。同时提供参考、实际预览和报告。使用 module.json 声明槽位、覆盖、保留区、替换件和依赖，源贴图像素与 BBMODEL 内嵌一致。在母版作业副本中执行：

```powershell
cd asset_records/standards/ASSET-BASE-001-R1
python -m pip install -r requirements.txt
python tools/lint.py
python tools/build.py --name MyVariant --modules body head_youth hair_C outfit_B@2 shoe_A
python tools/export.py MyVariant
```

lint 可追加本模块目录检查。按 README 用本机 MCP 导出，由接入负责人或任务指定流程装配运行 GLB。重要人物完整装配需同版运行模型和动作证据。没有确认的跨体型适配单列候选。普通资产则用可编辑 BBMODEL 与单文件纹理内嵌 GLB，另按任务做 Dora 检查。保留版本，先交审阅候选。

### 接入人收集模块

组员的完整源路径是 `asset_records/models/<资产ID>_vNN/modules/<模块ID>/<版本>/`。接入人复制精简母版到独立工作目录，再把批准的三件套复制到该副本的 `modules/<模块ID>/<版本>/`。先核对 module.json 的 id、version、compatible_body、skeleton、slot 和覆盖区域。相同 ID 和版本已有不同内容时先报告冲突，按批准的新版本登记。参考图、预览、许可、SHA-256 和报告保留在原资产交付目录。团队母版和现有样件继续供对照。

在母版工作副本运行以下命令。示例入口使用随包样件，使用新模块时换成已审批的 ID 和版本。

```powershell
python tools/lint.py modules/outfit_B/2
python tools/build.py --name TeamReview --modules body head_youth hair_C outfit_B@2 shoe_A
python tools/export.py TeamReview
```

导出前连接已配置的本机 Blockbench MCP。核对工作目录 `assembled/TeamReview/` 的 GLB、图集和报告。非 core 兼容体型或现有 lint 无法验证的扩展另报候选，先检查对应接口。接入者记录来源资产 ID 与模块版本，等待运行尺度、朝向与替换批准。

## 6. 提交位置和验收

一般模型放 `asset_records/models/<真实资产ID>_vNN/`，以任务卡指定的实际目录为准。上传已批准的参照、逐图提示词、同版 `.bbmodel`、`.glb`、需要的外部贴图、正侧背与斜俯视实拍、REPORT、授权和 SHA-256。人物独立模块额外交上述模块三件套、相应预览、报告与参考。标准、复用和组合条目交本项制作说明要求的成果，可用源链接和对照记录完成登记。UI/VFX 按任务卡发送相应可编辑源和时序；静态道具无需蒙皮。

改 `docs/3D_ASSET_CATALOG.md` 本人负责的条目，把链接指向同件同版资产目录并标为**待复核**。检查 `git status --short --branch` 与 `git diff --cached`，仅暂存本任务文件。示例换为实际路径：

```powershell
git add -- "asset_records/models/真实资产ID_vNN" "docs/3D_ASSET_CATALOG.md"
git diff --cached --stat
git diff --cached
git commit -m "feat(assets): TEAM-ASSET-001-A approved asset candidate"
git push -u origin task/TEAM-ASSET-001-A-residents
```

确认实际 Issue 和权限后，创建 PR，base 选 `modeling-list`（以任务卡为准）。注明任务和资产 ID、参考及出图记录、版本、测试与待验项、授权及已知问题，关联实际 Issue。PR 向泠朔和浮风交审。负责人验收后由接入人替换灰模。私有路径、密钥、运行时、TGA 和缓存保留在本地。未获推送权限，交本地资产目录、摘要和阻断原因。

## 7. 首次执行回报

先复述匹配的身份，再核对实际登录名、可访问仓库与分支。按第 3 节逐一读总设计并回报对项目的理解，再核对三套 Skill、MCP 和出图工具、选择首个 ID。报告该 ID 的任务卡、实际灰模实例或 TBD、预期参考板与交付路径。每项阻断说明已有依据、需要谁补什么，以及可继续的规格、参考或独立部件。引用本地文件时使用成员电脑实际路径。
