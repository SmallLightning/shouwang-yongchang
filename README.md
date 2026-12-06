<a href="https://2026gamejam.osgame.org/"><img src="https://atompie.osgame.org/api/v1/promotions/9/revisions/14/image?file_id=2963" alt="2026 开源游戏开发大赛" width="100%" /></a>

# 剑守东瓯 · Jian Shou Dong Ou

![Dora SSR 1.10.2](https://img.shields.io/badge/Dora%20SSR-1.10.2-526D82?style=for-the-badge)
[![代码许可 AGPL-3.0-only](https://img.shields.io/badge/License-AGPL--3.0--only-527A35?style=for-the-badge)](LICENSE)
[![原创资产 CC BY 4.0](https://img.shields.io/badge/Assets-CC%20BY%204.0-647B36?style=for-the-badge)](LICENSES/CC-BY-4.0.txt)

## 游戏介绍

《剑守东瓯》是一款以明代温州永昌堡为背景的单人历史叙事与轻策略守城游戏。玩家从 1556 年的水乡码头醒来，走进街市、农田和宗祠，与乡民筹措物资、操练乡兵，参与筑堡与守城。

战斗中可以用战术总览部署和调度混编乡勇，也能切回第三人称亲自驰援。残时玉可以回溯局部战局，让玩家重新选择如何救援和守住防线。主战役包含四章与尾声，通关后可继续在家园生活。

![《剑守东瓯》游戏实机封面](.dora/banner.png)

![第一章内弯码头探索实机](tasks/YC-OSGJ-SUBMIT-PREP-001/exploration.png)

## 操作说明

1. **启动（Windows 10/11）**。安装 Dora SSR 1.10.2，下载或克隆整个仓库到 Dora 工作空间。打开 Dora SSR，在项目列表运行《剑守东瓯》。也可在 Web IDE 中打开仓库根目录的 `init.lua` 并运行当前项目。首次启动先预览并确认分辨率。15 秒未确认会恢复上一档，后续启动沿用已保存的设置。封面可选「开始新章」，也可从「章节选择」直接试玩指定章节或战场演练。本地验收使用 Dora SSR 1.10.2.10。
2. **退出**。探索时按 `Esc` 打开暂停，选「退出游戏」并确认保存。也可按 `F10` 快捷退出游戏。Dora 开发宿主中的项目可用 `Ctrl+Q` 停止。
3. **存档**。暂停页可管理五个存档槽。根入口把进度保存在 Dora 可写目录下的 `JianShouDongOu`，从封面「继续存档」读取。营名、营旗和征募进度随存档保存。
4. **军务 · 编队**。探索时按住 `Alt` 点击底栏入口，首波战前部署也可打开。分配兵力后，新营会进入战场名单。征募消耗 1 行动力和 1 粮草，增加 3 名所选兵种。

| 场景 | 操作 | 键鼠 |
| --- | --- | --- |
| 通用 | 移动或平移战术相机 | `WASD` |
| 第三人称 | 环视、呼出指针、缩放 | 移动鼠标、按住 `Alt`、滚轮 |
| 探索 | 奔跑、跳跃、相机回正 | `Shift`、`Space`、`R` |
| 探索 | 交互、继续对话、引路 | `F` / `E`、`Enter`、`H` |
| 探索 | 打开舆图、行囊、典籍、暂停 | `M`、`B`、`T` / `L`、`Esc` |
| 演出 | 跳过当前演出或转场 | `Space` |
| 战术总览 | 在战术与第三人称之间切换、旋转或缩放 | `V`、右键拖动、滚轮 |
| 战术总览 | 展开或收起战略图、选择小队与防区 | `M` / `Tab`、`1`–`6`、`Z` / `X` / `C` |
| 战术总览 | 复核调令、查看主角、开波 | `G` 或右键目的地、`Home` / `F1`、`Enter` |
| 亲自参战 | 挥剑连击、格挡或迎击弹反 | 左键 / `J`、右键 / `K` |
| 亲自参战 | 惊鸿破浪斩、回风落雁诀、闪步、跳跃 | `E`、`R`、`Shift`、`Space` |
| 交战 | 众志成城、申请局部回溯 | `Q`（战意满额）、`Y` |
| 交战 | 启用已布置的守具、靠近敌梯时推下梯子 | `F` |
| 自由家园 | 家具摆放、旋转预览、离开回忆 | `U`、`R`、`F8` |

## 开源协议

| 范围 | 适用许可 | 署名 |
| --- | --- | --- |
| 项目原创代码 | [AGPL-3.0-only](LICENSE) | © 2026 浮风与《剑守东瓯》项目贡献者 |
| 团队原创非代码资产 | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) | 浮风与《剑守东瓯》项目贡献者。再利用时保留作品名、来源和许可，并注明所作修改。 |

第三方组件与字体沿用下列各自的许可。项目贡献者可参阅 Git 历史与游戏致谢。

## 第三方素材与组件

- **赛前已有内容比例为 0%**（团队参赛口径）。可追溯的首个可运行工程提交为 2026 年 11 月 27 日 11:22（北京时间），核心战役、场景与交互为本届开发期内容。历史题材和史料参考用于创作依据。
- **已识别第三方视听素材约占 0.2%**（按文件数量估算）。该比例采用参赛准备阶段的 V6 资源清单估算。游戏另直接使用宿主中的两种字体。引擎及其运行库单列，赛事横幅仅在本页引用。

| 素材或组件 | 作者与来源 | 许可证或授权依据 | 使用情况 |
| --- | --- | --- | --- |
| Dora SSR 1.10.2 | Li Jin 与 [Dora SSR 贡献者](https://github.com/IppClub/Dora-SSR) | [MIT](LICENSES/Dora-SSR-MIT.txt) | 独立安装的游戏宿主，源码仓库通过其公开 API 加载场景、音频和输入。 |
| Effekseer | [Effekseer Project](https://github.com/effekseer/Effekseer) | [MIT](LICENSES/Effekseer-MIT.txt) | 通过 Dora SSR 内置运行时播放项目制作的粒子效果。 |
| Sarasa Mono SC（更纱黑体） | Renzhi Li 与 [Sarasa Gothic 贡献者](https://github.com/be5invis/Sarasa-Gothic) | [SIL OFL 1.1 与版权声明](LICENSES/OFL-1.1-Sarasa-Gothic.txt) | Dora 内置字体，用于标题、对话、按钮和战斗界面。 |
| Noto Emoji | Google LLC 与 [Noto Emoji 贡献者](https://github.com/googlefonts/noto-emoji) | [SIL OFL 1.1 与版权声明](LICENSES/OFL-1.1-Noto-Emoji.txt) | Dora 内置的缺字回退字体，按宿主原样调用。 |
| 赛事横幅 | [2026 开源游戏开发大赛](https://2026gamejam.osgame.org/) | 赛事官方 README 模板指定在线引用 | 只用于 README 顶部赛事标识。 |

## AIGC 声明

| 工具或模型 | 生成或辅助内容 | 团队核对 |
| --- | --- | --- |
| OpenAI Codex | Dora Lua 实现与调试、场景和工具脚本、回归自动化、文档整理 | 团队确定设计与历史边界，按功能审阅，使用 Windows Dora 实机核对流程、输入和存档。 |
| Antigravity | UI 原型、体素图标、典籍插画及部分人物立绘草稿；音频制作协作 | 团队核对人物与历史场景，挑选并验证实际游戏画面、按钮与字幕。 |
| OpenAI ImageGen、Blockbench 辅助建模流程 | 部分人物立绘和资产视觉参照，配合小体素模型制作 | 对照最新 3D 模型调整配色、裁切和透明边缘，核对场景比例及资产来源。 |
| 本地 ACE-Step 1.5 Turbo | 曲目、环境声及部分音效的生成辅助 | 按场景裁切、处理循环、配平并绑定音频事件，保留生成与哈希记录。见[音频来源清单](tasks/YC-AUDIO-001A/docs/LICENSE_AND_SOURCE.md)。 |
