# 《守望·永昌》组员建模任务指南

队内试行版 v0.1 · 2026-11-27

每项建模任务从 GitHub 的**建模清单分支**领取。任务卡、验收标准、团队的类型参照图和风格说明都在仓库中。请先按任务卡生成**这件资产自己的参照图**，审图后在 Blockbench 建模，再把实际使用的参照图、可编辑源文件和导出模型一起提交，供浮风与泠朔验收。

组员把[统一开工提示词](../README.md#发给组员-codex-的统一开工提示词)复制到自己的 Codex 新聊天。Codex 先取得身份，再核对权限并从 GitHub 检出和读取[完整开工指南](TEAM_CODEX_ONBOARDING.md)。五包统一使用各自本机 Codex 与 Blockbench MCP。检出任务基线后，先完成[总设计阅读与首次回报](TEAM_CODEX_ONBOARDING.md#3-总设计必读首次回报和个人任务)，再选具体资产。

[TEAM-ASSET-001 入口](../tasks/TEAM-ASSET-001/README.md)列出五个并行资产包、各自的个人分支和机读替换契约。P0/P1 先做，P2/P3 按时间及阶段推进。规格缺项时先做可独立验证的部件。角色和道具分别采用下文的适用交付。点自己包的资产 ID 查看其[逐项制作入口](../tasks/TEAM-ASSET-001/README.md)，人物再查[已填写的角色档案和提示词](character_design/README.md)。

## 1. 第一次领任务前准备工具

在自己的电脑上使用 Codex 和 Blockbench 桌面版。本项目用 **Blockbench 5.2.2** 验证过以下流程。模型任务使用 Blockbench 的 **Generic Model（通用模型）**，交付 BBMODEL 和 GLB。[Blockbench 5.2.2 官方下载](https://github.com/JannisX11/blockbench/releases/tag/v5.2.2)

### 安装三个 Codex Skill

| Skill | 本项目用在哪一步 |
| --- | --- |
| `blockbench-mcp-modeling` | 对照参照图拆分部件，搭灰模，通过 MCP 检查多个机位。 |
| `blockbench-pixel-art` | 做 UV 和像素贴图，检查色板、朝向、接缝和重叠面。 |
| `blockbench-model-bridge` | 核对尺寸、部件命名、轴点、可编辑源与导出的完整性。 |

把下面整段发给你自己的 Codex。已装的项目可以跳过。

```text
请使用 $skill-installer，把以下三个 Skill 安装到我的 Codex 用户目录。
逐项检查 SKILL.md 和同目录的 references、scripts 等文件是否安装完整。
已经安装同名 Skill 的，列出位置并跳过。

1. 仓库 sosadly/blockbench-mcp，分支 main，
   路径 skills/blockbench-mcp-modeling，名称 blockbench-mcp-modeling。
2. 仓库 SwagRee/BlockBenchMCP，分支 main，
   路径 skills/blockbench-pixel-art/openai，指定安装名称 blockbench-pixel-art。
3. 仓库 wu-xiao-ya/codex-skill-blockbench-model-bridge，分支 main，
   路径 blockbench-model-bridge，名称 blockbench-model-bridge。
```

装完后开启一个新的 Codex 对话，检查能否通过 `$` 找到三个名字。第二项的上游目录名是 `openai`，安装时指定 `--name blockbench-pixel-art`，便于全队使用同一名称。[建模 Skill 源码](https://github.com/sosadly/blockbench-mcp/blob/main/skills/blockbench-mcp-modeling/SKILL.md) · [像素贴图 Skill 源码](https://github.com/SwagRee/BlockBenchMCP/blob/main/skills/blockbench-pixel-art/openai/SKILL.md) · [模型交付 Skill 源码](https://github.com/wu-xiao-ya/codex-skill-blockbench-model-bridge/blob/main/blockbench-model-bridge/SKILL.md)

### 连接第四项 · Blockbench MCP

Skill 提供步骤说明，MCP 把 Codex 的操作连接到你本机的 Blockbench。图片生成另外使用你能访问的图像工具，例如当前 Codex 会话提供的 imagegen。领任务后先确认自己能生成并保存本地 PNG。

1. 下载队内已实测的 [`blockbench_mcp.js`](https://raw.githubusercontent.com/sikorafranciszek/blockbench-mcp-addon/16a68be2a2ed516f95ddebb7724492cbb4ce9f8f/plugin/blockbench_mcp.js)，保存在稳定的本地工具目录。
2. 打开 Blockbench，进入 **File → Plugins → Load Plugin from File**，选择刚保存的 JS。根据界面提示允许插件使用本机网络，保持 Blockbench 打开。
3. 在 Blockbench 的 **Tools → MCP Server** 看服务器地址。默认是 `http://127.0.0.1:3939/mcp`。端口若经过调整，以该界面显示为准。
4. 在 Codex **设置 → MCP servers → Add server** 添加名称 `blockbench`，类型 **Streamable HTTP**，地址填上面的本机 URL。保存并重启 Codex。也可以在本机 PowerShell 配置：

```powershell
codex mcp add blockbench --url http://127.0.0.1:3939/mcp
codex mcp list
```

5. 从本地工程目录新开 Codex 对话，发「请用 Blockbench MCP 的 `get_state` 告诉我 Blockbench 版本和当前项目名称」。实际返回这两项就可以开始。失败时先确认 Blockbench 仍开着、地址端口一致，再检查 `codex mcp list` 和新对话里是否有该工具。

用 `127.0.0.1` 连接自己电脑即可。组员的 Codex 和 Blockbench 在同一台电脑运行。第三方 Skill 的示例可能使用其他插件、端口、工具名或 Minecraft 模型格式。做本项目时以任务卡指定的通用模型，以及本机 MCP 实际暴露的工具为准。[插件安装与排查](https://github.com/sikorafranciszek/blockbench-mcp-addon#quick-start) · [Codex MCP 配置说明](https://learn.chatgpt.com/docs/extend/mcp)

## 2. 从哪里领任务，做到什么范围

1. 在 Issue 确认身份和基线分支。按[一键开工文件](TEAM_CODEX_ONBOARDING.md#3-总设计必读首次回报和个人任务)读总设计并做理解回报，再读个人任务、资产 ID 和验收。已登记实例使用[游戏线灰模对照](../tasks/TEAM-ASSET-001/YC012A_CONTRACT_REVIEW.md)。
2. 把指定的建模清单分支拉到自己的电脑，从该基线建立个人任务分支。TEAM-ASSET-001 使用 `task/TEAM-ASSET-001-A-residents` 等各包指定的分支名，其他任务按 Issue。PR 目标为 `modeling-list`。
3. 任务卡应写明用途、尺寸或角色标尺、原点、正面朝向、部件结构、材质和哪些部分可以调整。尺寸、活动方式或验收口径缺失时，先在 Issue 里找复核人确认，再继续相应步骤。

团队负责给出风格参考、任务边界和验收要求。组员负责分解资产、出图、建模、自检及提交。可在任务允许范围内调整板缝、像素纹样、磨损和局部颜色。改变已定比例、用途或地图摆放时，先给浮风与泠朔看调整方案。[团队协作规范](TEAM_WORKFLOW.md)

## 3. 四张类型参照图怎么用

以下四图随清单提供。**木箱图是浮风确认的立体小体素风格参照**。门、锤和水波候选图用来说明各类资产的结构、运动方式或时序。每件新资产的尺寸与用途由它自己的任务卡确定。

| 团队参照 | 用来对照什么 | 建模和动画要求 |
| --- | --- | --- |
| [木箱](../asset_records/images/3D-FUR-005_REF_v02_20261127.png) | 静态小件。看盖板厚度、小方阶缺角、角木和底枕。 | 箱体与盖板分组，底面中心做原点。普通摆放版无需绑骨。 |
| [单扇门](../asset_records/images/3D-ANI-002_REF_DRAFT_v01_20261127.png) | 可活动刚体部件。看关门与开门两种状态和结构。 | 门框、门槛、门扇分组，门扇绕实际门轴转动，无需蒙皮。 |
| [铁锤](../asset_records/images/3D-TOL-005_REF_DRAFT_v01_20261127.png) | 可挂载刚体。看锤头、柄端和握持位置。 | 标注握点与朝向。锤子本身无需绑骨，接入时通过角色手部挂点跟随。 |
| [水波涟漪](../asset_records/images/3D-FXE-001_REF_DRAFT_v01_20261127.png) | 特效。对照触发、扩散、断开和消退的时序。 | 交分阶段参照与材质、粒子等实际实现和预览。若任务卡指定模型部件，再交相应模型。 |

### 《守望·永昌》的小体素风格

- 第一章是 **1556 年水乡**。用贴合场景的木、石、陶、竹、铁等材质，参照任务卡的设计与史料。
- **用几何做出立体像素感。** 盖沿、缺口、石阶、锤头转角应能看到小方块带来的上下与前后层次。大块面保持整洁，重点边缘做少量清楚的方阶。
- 木纹与石纹用有方向的小色块控制疏密，色板服从统一参照。避免均匀的粗棋盘纹，也避免写实木纤维、光滑圆化的轮廓。
- 用主视或侧视看比例和部件，用**高位斜俯视缩小图**看轮廓和识别点。两种检查都通过，再开始细化。[逐类试验与参照图记录](3D_ASSET_PILOT_PLAN.md)

## 4. 每个任务怎么做

1. **自己生成本任务的参照图。** 把任务卡的尺寸、部件、用途、色板和本次需要的机位提供给自己的出图工具。附上木箱图作为风格参考，并选最接近该资产类型的图作为结构或时序参考。静态道具至少提供正面、侧面和高位斜俯视，可合成一张，活动物件补拆件或开合状态，特效补时序。选定后保存原 PNG、最终提示词和所用工具或模型。
2. **先审图再开模。** 把选中的参照图发到任务 Issue 或草稿 PR。注明图里有哪些细节会沿用，尺寸和活动方式按任务卡填写。复核通过后，在生成参照使用的同一个 Codex 聊天实际打开确认的 PNG，先对照尺寸、分件和锚点，再建模。重要人物同时交总览、三组独立细节板及人物设计卡。普通同系列道具可按资产 ID 一起审图，各件保留原图和提示词。重要人物、关键建筑、主桥和码头逐个审批。
3. **Blockbench 灰模与贴图。** 用 MCP 新开独立 Generic Model 标签页，分组命名，设好原点、转轴或挂点。灰模用正侧和斜俯视检查比例，随后按色板处理 UV 和材质。需做修改时保留已有版本，另存新的版本号。
4. **导出和自检。** 将同一版本保存为 `.bbmodel` 与二进制 `.glb`。GLB 的纹理随文件一起携带，单独打开确认能读出几何与贴图。若导出结果实际是文本 glTF，可在 Blockbench 的 glTF 导出选项里选择二进制格式后重试。提交实际 Blockbench 预览，检查板件闪烁、穿插、悬空和轴点。需要动画的资产按任务卡测运动，完成 Dora 实机检查时附实际画面和结果。

给出图工具的指令可以从下面这段开始，请把方括号里的内容换成自己的任务卡信息，并附上团队参照原图。

```text
给《守望·永昌》的[资产编号与名称]生成一张用于 Blockbench 建模的参照板。
木箱图用于对照小体素几何和色块，[对应类型图]用于对照结构或时序。
这是 1556 年水乡的[用途]。尺寸与比例是[宽高深与标尺]，
部件、材质、朝向和活动方式是[任务卡规定]，允许发挥的是[可调整项]。
同一物件的正面、侧面和斜俯视必须保持尺寸、部件和配色一致。
有活动部件时补拆件或开合状态，特效按任务卡给阶段图。
小方阶要在斜俯视中看得见。生成后保存原 PNG 和最终提示词，供本任务审图。
```

审图通过后，给 Codex 的建模指令可以从下面这段开始：

```text
使用 $blockbench-mcp-modeling、$blockbench-pixel-art、$blockbench-model-bridge。
先读本任务的 PROMPT.md、ACCEPTANCE.md 和组员建模指南，并打开已审图的本任务参照。
先用 Blockbench MCP 的 get_state 检查连接，在独立的 Generic Model 标签页制作。
按任务卡的尺寸、原点、朝向、部件和运动方式搭灰模，先截图核对正面、侧面和斜俯视。
灰模复核后再做 UV、贴图和细节，导出同版 BBMODEL 与 GLB，并提供实际 Blockbench 预览。
把所用参照、模型和报告保存到这条任务指定的交付目录。
```

### 人物模块的交付

A/B 包先读 [ASSET-BASE-001-R1 精简母版](../asset_records/standards/ASSET-BASE-001-R1/README.md)。使用兼容体型的 27 骨核心，36 骨扩展用于授权角色。每个独立模块在版本目录包含 `model.bbmodel`, `albedo.png` 和 `module.json`。保持骨轴、槽位与覆盖区，贴图与模型内嵌内容一致。运行 lint 和组装，再按任务卡交角色级候选 GLB。模块由接入人按[开工文件中的工作副本办法](TEAM_CODEX_ONBOARDING.md#接入人收集模块)收集。顾溯川专属模型由浮风负责，当前运行候选继续留用。新体型先标明骨架与兼容范围。游戏线持有逻辑尺寸、碰撞、灰模和 registry。

## 5. 怎样把参照图和模型一起交回清单

每次交付集中放在同一个资产版本目录。下面沿用已有木箱试件的编号格式，由任务卡写出实际路径。

```text
asset_records/models/3D-资产编号_v01/
  REFERENCE.png             实际照着建模的自生成参考图
  REFERENCE_PROMPT.md       最终提示词、使用的团队参照、出图工具和其他素材来源
  3D-资产编号_v01.bbmodel   可编辑的 Blockbench 源文件
  3D-资产编号_v01.glb       同版本的运行候选，内嵌贴图
  PREVIEW.png               Blockbench 实际正视、侧视、高位斜俯视
  REPORT.md                 尺寸、原点、朝向、材质、验证结果与剩余问题
  textures/                 源文件有外部贴图时随附
```

1. 把文件推到自己的任务分支。在建模清单对应的**那一条**补资产编号、版本、状态与本次交付的链接。预览、参照和模型应指向同一版本。
2. 建 PR，base 选 Issue 指定的**建模清单分支**，在 PR 描述中写任务编号、改动文件、测试结果并链接报告。将状态标为**待复核**。
3. 泠朔对照已确认风格、任务卡和预览复核。接入负责人根据任务卡做 Dora 检查。浮风确认后合并，由维护清单的人标记**已验收**。需要修改的条目回到任务分支，提交递增版本后再审。

### 验收时看四件事

- **参照**：团队风格参考能追溯，本任务生成的图、提示词、图像工具和素材来源齐全。
- **造型**：比例、色板和小方阶符合任务卡，近看结构完整，斜俯视缩小后识别清楚。
- **模型**：BBMODEL 可编辑，GLB 有几何及正确贴图，轴点或挂点正确。动画、蒙皮和实机检查按任务卡逐项验收。
- **版本**：参照、模型、预览和报告对得上，清单对应条目能直接打开这套文件。

当前共用的流程以本指南和[建模与交付流程](3D_MODELING_WORKFLOW.md)为准。每次派工更新任务卡。多个资产需要同一条新规范时，由浮风与泠朔审阅后更新共用指南或团队 Skill。
