# YC-CHAPTER-001-R4：单窗口 1:1 Antigravity UI 正式整合与音频 v0.2.1 热替换

R3（`chapter_complete/r3/`）经泠朔复核**通过**（音频接入、个体战场、主角主动参战、FHD 60 FPS 与 14/14 回归全过），作为受保护基线保留。浮风已授权由中央设计直接推进第一章最终收口，请立即在独立目录 `chapter_complete/r4/` 施工，无需停工等待二次确认。

## 0. 隔离边界与权威视觉铁律
- 在 `tasks/YC-CAMERA-001A/chapter_complete/r4/` 新建独立 R4 候选，**完整保留 R1/R2/R3 基线、`YC-012A`、`MAP-003/MAP-007` 正式源与 `yc-ui-research` / `yc-dora-ui-test` 原目录只读不改**，严禁擅自 `git commit / push`，严禁强杀非本脚本启动的已有 Dora 窗口。
- **最高视觉优先级（浮风明确要求）**：UI 风格、比例、字体层级、颜色、0 圆角、阶梯切角与动效必须 **1:1 对齐浮风已拍板的 Dora 实机参考实现与 HTML 原型**，严禁保留旧灰底圆角 ImGui 调试面板（如 R3 截图里的圆角灰框 `战场沙盘`），严禁自行改写视觉风格：
  - **权威 Dora 1:1 实机参考目录**：`C:\Users\章智皓\.gemini\antigravity\scratch\yc-dora-ui-test\`
    - 重点参考：`dora_voxel_ui.lua`、`panel.lua`、`ui_assets/portrait_gu.png`、`ui_assets/portrait_npc.png`、`ui_review/dock.png`、`dialogue-boatman.png`、`overlay-pause.png`、`overlay-settings.png`、`overlay-inventory.png`、`overlay-map.png`
  - **完整交互与色板规范**：`C:\Users\章智皓\.gemini\antigravity\scratch\yc-ui-research\UI_SYSTEM_DESIGN_v1.md`
  - 色彩铁律：暖墨 `#2E2924`、月白 `#F1EEE4`、蜜木 `#C89B63` / 檀木 `#8A5A3B`、朱砂 `#B5402F`、柳黄绿 `#A5AE6A`、玉青 `#6FA597`（残时玉唯一冷色）；图册浅纸白 `#F3EFE4 / #EAE3D3`。
  - 绘制铁律：全局强制 `WindowRounding = 0`、`FrameRounding = 0`；底层用 Dora 原生 `DrawNode` 绘制 **8px 阶梯切角暖墨大面板、左栏朱砂竖脊、底部细木界线**，上层透明 `ImGui` 承载锐利 0 圆角交互；避免 Lua `and/or` 重复按钮坑；按钮悬停外圈轮转体素粒子坐标与按钮矩形严格锁定。

---

## 1. 模块 A：单窗口全量 UI 整合（彻底告别外置浏览器依赖与调试框）
将 `yc-dora-ui-test` 的视觉与交互体系完整接入 R4 单窗口，并全部绑定 R3 的真实游戏状态机（无假数据，无外置浏览器强依赖；原有 `ui_link.py` 可保留兼容但不再作为玩家主界面）：
1. **标题封面 & 序章声明 & 命名**：保持水乡/守望视觉语言，0 圆角体素阶梯面板 + 竖排活字标题，支持自定义主角名（默认顾溯川）与继续存档。
2. **日常探索 HUD**：
   - 左上/顶部状态条（日期/时段、行动力 3 AP、粮草/士气、当前任务目标）、左下顾溯川与玉青残时玉状态、底栏/快捷功能入口（`[M] 舆图`、`[B] 行囊`、`[T/L] 典籍`、`[Esc] 暂停`）、接近 NPC 显示 `[F/E]` 与路边可选事件 `[I]` 轻提示。
3. **升级 1 精修对话（竖排活字去框雕版）**：
   - 朱砂竖排名牌柱 + 去实体大框轻渐变阅读面 + 顾溯川/NPC 立绘（复用 `portrait_gu.png` / `portrait_npc.png`，其他 NPC 清晰区分名牌不混用）+ 右侧锐利选项按钮（含悬停外圈轮转体素粒子与压印反馈），服务全部 14 个主线节点与 9 处路边可选互动。
4. **6 大功能页（单主窗口互斥 + 打开时暂停世界并拦截 3D 鼠标/键盘防穿透）**：
   - **舆图（`#map`，hybrid）**：2D 1556 水乡图册 + 真实 `MAP-003` 坐标映射当前主角位置、当前任务目标、9 处路边活动与未开放的未来筑堡边界，支持点击设置导航目标。
   - **行囊（`#inventory`，full）**：6 分类页签 + 左格右详 + 真实粮草/物资/任务物品 + **残时玉**玉青专属边框与禁丢弃提示。
   - **暂停叠层（`#pause`，overlay）**：保留 3D 背景压暗 + 左侧竖排「暂停」活字柱 + 中间无外框悬浮大按钮列 + 右侧 8px 阶梯切角章节状态卡 + 读档/返回标题/退出二次确认弹窗。
   - **五分类设置（`#settings`）**：画面/声音/操作/游戏/辅助五栏；**声音滑条必须真实驱动 R3 的三总线音量（音乐/环境/音效）并持久化保存**；画面分辨率切换保留 15 秒自动回退确认弹窗。
   - **战斗四态 HUD（替换旧灰底 `战场沙盘`）**：
     1. 战前布阵（三防区 + 弓/枪/刀盾/预备队部署 + 敌情预警）
     2. 战斗进行中（轻量化顶栏波次/击退/防区压力 + 小队卡 + 主角体力与 `V` 视角切换 / `J` 挥击 / `K` 格挡 / `Space` 翻滚 / `Y` 玉青残时玉回溯提示，绝不遮挡大片战场）
     3. 波间调度（严格 2 条命令上限 + 真实行军 ETA + 指令日志）
     4. 战后结算（真实击退/突破/伤员/物资损失/救援统计 + 残时玉回溯战前或继续剧情）
   - **典籍与角色（`#codex`）**：浅纸白阅读页，含兵书、图鉴（严格区分永昌堡与宁村汤和信俗独立脉络）、任务日志（支持跳转舆图定位）、顾溯川角色详情。
5. **多分辨率适配**：在 **1280×720（HD）、1920×1080（FHD）、2560×1440（QHD）** 三档视口下均填满窗口、无裁切、无文字重叠、无按钮错位。

---

## 2. 模块 B：音频 `YC-AUDIO-001A` v0.2.1 全量热替换（零草案收口）
`YC-AUDIO-001A` 已由本机 ACE-Step 1.5 补齐最后两首核心主题并完成 59/59 自动质检 PASS（浮风已授权免耳听直接正式接入）：
- 宗祠主题：`music/MUS_THEME_WANG.wav`、`music/MUS_THEME_WANG_loop.wav`
- 战场分层主题：`music/MUS_THEME_BATTLE.wav`、`music/MUS_THEME_BATTLE_prep.wav`（战前布阵/波间）、`music/MUS_THEME_BATTLE_low.wav`（常规交战）、`music/MUS_THEME_BATTLE_high.wav`（高危交战压力 > 6）
- 请在 R4 中用这 6 首正式 v0.2.1 WAV 替换掉 R3 中的 `MUS_THEME_WANG_draft.wav` 与 `MUS_THEME_BATTLE_draft.wav`，实现战场 `PREP / LOW / HIGH` 三层真实动态平滑切换；继续保持 `AMB_BIRDS_NATURAL` 默认静音/禁用、`inventory.py` 全量 59 项 SHA-256 校验通过，并更新 `r4/AUDIO_CUE_PLACEMENT.csv` 与 `r4/AUDIO_INTEGRATION_REPORT.md`（确认 0 条 `v0.1_draft_replaceable`）。

---

## 3. 交付与验收物（全部落盘于 `chapter_complete/r4/`）
1. `r4/run.ps1`（独立试玩入口与独立存档 `chapter-player.sav`，支持 `chapter` 与 `battle` 直入）、`r4/README.md`。
2. `r4/REPORT.md`、`r4/UI_INTEGRATION_REPORT.md`、`r4/AUDIO_INTEGRATION_REPORT.md`、`r4/AUDIO_CUE_PLACEMENT.csv`、`r4/performance.csv`、`r4/FILES_SHA256.csv`、`r4/verification.txt`。
3. **1:1 视觉验收截屏（`r4/review/`，FHD 1920×1080，另附 HD/QHD 代表帧）**：
   - `ui-title.png`（标题/封面）、`ui-hud-dock.png`（水乡探索 HUD）、`ui-dialogue-boatman.png`（升级 1 竖排活字对话）、`ui-map.png`（舆图）、`ui-inventory.png`（行囊与残时玉）、`ui-pause.png`（暂停叠层）、`ui-settings.png`（五分类设置）、`ui-codex.png`（典籍与角色）、`ui-battle-deploy.png`（战前布阵）、`ui-battle-live.png`（战斗中含主角参战与轻量化 HUD）、`ui-battle-settle.png`（战后结算）。
4. **原速有声实录（`r4/review/`）**：至少交付一段完整展示单窗口 UI 切换 + 宗祠 v0.2.1 音乐 + 战场 `PREP/LOW/HIGH` 动态切曲与新战斗 HUD 的原速有声实录视频。
5. **完整回归**：三日 14 主线节点、9 处路边事件、五波真实战斗、主角参战与残时玉回溯、跨进程读档、UI 打开时输入防穿透、设置音量实时生效、FHD 60 FPS 性能守卫与 R1/R2/R3 保护基线哈希校验全部 PASS。
