# YC-PORTRAITS-002A — 对齐 A-pack 最新 3D 建模的全员明代体素半身立绘更新任务书

## 1. 任务背景与目标
在最新 `main`（试玩副本目录 `C:\Users\章智皓\Documents\ChatGPT\开源游戏大赛\shouwang-yongchang-main-playtest-9532e5a`，当前分支 `fix/v6-playtest`）中，团队合入了全新 A-pack 3D 人物建模，部分已有角色（如王沛、王德、王叔杲）的实际 3D 模型外观也已变动，并新增了多位可对话 NPC。

请使用 Codex 内置 ImageGen，**严格对照每位角色的最新 3D 模型截屏**（位于 `tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/ui_assets/dialogue_apack/*.png`），参照主角精绘立绘 `tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/ui_assets/portrait_gu.png` 的**精致小体素半身立绘画风、比例、暖色光影与纯透明抠底规范（RGBA PNG，高度约 1200px）**，统一重新制作并落盘全员立绘至 `assets/ui/portraits/`（位于上述副本目录内）。

## 2. 必须交付的立绘清单（严格对应 `DialogueActors.lua` 约定文件名）
请先实际打开并对照每张 `ui_assets/dialogue_apack/<key>.png` 的 3D 建模服装、发冠/斗笠、胡须、配色与手持物，再生成同风格高清透明抠底立绘：

| 角色 | 3D 建模参照图 | 输出文件路径（相对副本根目录） |
| --- | --- | --- |
| 王沛 | `.../ui_assets/dialogue_apack/pei.png` | `assets/ui/portraits/portrait_wang_pei.png`（按最新 3D 模型外观更新！） |
| 王德 | `.../ui_assets/dialogue_apack/de.png` | `assets/ui/portraits/portrait_wang_de.png`（按最新 3D 模型外观更新！） |
| 王叔杲 | `.../ui_assets/dialogue_apack/uncle.png` | `assets/ui/portraits/portrait_wang_shugao.png`（按最新 3D 模型外观更新！） |
| 王叔果 | `.../ui_assets/dialogue_apack/shuguo.png` | `assets/ui/portraits/portrait_wang_shuguo.png` |
| 老船家 | `.../ui_assets/dialogue_apack/boatman.png` | `assets/ui/portraits/portrait_boatman.png` |
| 宁村来客 | `.../ui_assets/dialogue_apack/visitor.png` | `assets/ui/portraits/portrait_visitor.png` |
| 铁匠 | `.../ui_assets/dialogue_apack/smith.png` | `assets/ui/portraits/portrait_smith.png` |
| 商贩 | `.../ui_assets/dialogue_apack/vendor.png` | `assets/ui/portraits/portrait_vendor.png` |
| 农户 | `.../ui_assets/dialogue_apack/farmer.png` | `assets/ui/portraits/portrait_farmer.png` |
| 仓管/乡亲 | `.../ui_assets/dialogue_apack/resident.png` | `assets/ui/portraits/portrait_resident.png` |
| 乡兵 | `.../ui_assets/dialogue_apack/instructor.png` | `assets/ui/portraits/portrait_instructor.png` |

## 3. 画风与技术硬规范
- **造型忠于最新 3D 模型**：帽子/发冠、胡须、交领/袍色、腰带、斗笠、木桨/工具等必须与 `dialogue_apack/*.png` 里的真实 3D 模型一一对应，不要自行脑补改成别的造型。
- **画风统一**：与 `portrait_gu.png` 保持同一套精致 3D 小体素立绘质感（3/4 侧正面、温柔神态、柔和顶暖光、低饱和明代水乡色板），**纯透明背景 RGBA PNG**（确保边缘干净无白边，底部自然收平），高度统一约 `1100–1209px`。
- **绝不改游戏代码**：`DialogueActors.lua` 已在 `fix/v6-playtest` 分支自动绑定上述全部 11 个文件名，你只需产出并质检图片（附拼图预览 `assets/ui/portraits/portraits_apack_sheet.png` 与 `tasks/YC-PORTRAITS-002A/REPORT.md`），不要修改 Lua 脚本或切换 Git 分支。
