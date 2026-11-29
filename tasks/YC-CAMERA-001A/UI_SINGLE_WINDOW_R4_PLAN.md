# YC-CHAPTER-001-R4 预案：1:1 单窗口 Antigravity UI 整合与音频 v0.2.1 热替换

> 状态：**待 R3 结单验收后派发**（主制作 Codex 当前正在执行 R3，请勿提前重复派发）。
> 视觉拍板来源：Antigravity 对话 `0dcb9d3a-e83a-4ba5-820b-74557da66621`（浮风已确认满意「升级 1 竖排活字去框雕版对话 + 日常探索 HUD + 6 大扩展系统页」并在 Dora 实机 1:1 验图通过）。

## 1. 权威 UI 源目录（严禁另起风格）
- Dora 实机 1:1 参考实现：`C:\Users\章智皓\.gemini\antigravity\scratch\yc-dora-ui-test\`
  - 核心模块：`dora_voxel_ui.lua`、`panel.lua`、`ui_assets/portrait_gu.png`、`ui_assets/portrait_npc.png`、`ui_review/overlay-settings.png`、`overlay-pause.png`、`overlay-inventory.png`、`dialogue-boatman.png`、`dock.png`
- 完整交互与色板规范：`C:\Users\章智皓\.gemini\antigravity\scratch\yc-ui-research\UI_SYSTEM_DESIGN_v1.md`

## 2. R4 核心整合目标（在 `chapter_complete/r4/` 隔离构建）
1. **彻底取代原生调试 UI 与外置浏览器依赖**：
   - 将 `yc-dora-ui-test` 已通过浮风验图的 **0 圆角 ImGui + `DrawNode` 8px 阶梯切角暖墨面板 + 竖排活字柱 + 朱砂竖脊 + 底部细木界线 + 按钮外圈轮转体素粒子** 1:1 迁入 R4 单窗口。
   - 严禁出现圆角黑框、重复按钮或未填满视口的缩放错位；支持 1280×720 / 1920×1080 / 2560×1440 等比清晰渲染。
2. **接入真实游戏状态机（无假数据）**：
   - 探索 HUD：绑定真实日期/时段、AP、粮草/士气、任务目标、顾溯川状态与残时玉能量。
   - 升级 1 竖排活字对话：绑定全部三日主线与 9 处路边可选互动，保留残时玉折痕反馈与 `E/F` 推进。
   - 6 大功能页：舆图（hybrid 2D 图 + 真实 `MAP-003` 坐标定位与 3D 路标）、行囊（full 6 分类 + 残时玉玉青专属）、暂停（overlay 保留 3D 背景 + 存读档二次确认）、五分类设置（画面/声音/操作/游戏/辅助 + 真实音量与分辨率 15 秒确认）、战斗四态（战前布阵 / 战斗中 HUD / 波间两令调度 / 战后结算与残时玉回溯）、典籍与角色（兵书/图鉴/任务日志/角色详情，严格区分永昌堡与宁村汤和信俗）。
3. **音频 v0.2.1 热替换**：
   - 将 `YC-AUDIO-001A` 升级完成的 `MUS_THEME_WANG.wav` / `MUS_THEME_WANG_loop.wav`、`MUS_THEME_BATTLE.wav` / `_prep.wav` / `_low.wav` / `_high.wav` 替换掉 R3 中的 `v0.1_draft_replaceable`，完成第一章全五首核心主题 100% ACE-Step 1.5 v0.2 化。
4. **验收与回归**：
   - FHD/HD/QHD 截屏对照 `yc-dora-ui-test/ui_review/` 核验 1:1 视觉一致性；全章三日、五波真实战斗、存读档、输入防穿透、音频实录全部通过。
