# YC-FULL-CAMPAIGN-V4：Effekseer 1.80.8 原生 3D 粒子特效全量实装与终极细节精雕

V3（`chapter_complete/full_campaign_v3/`）已通过泠朔严格实视与全量回归验收（25,779 份保护文件全过、FHD 59.89/59.98 FPS、所有黑框/外景/尘歌壶/终末地做菜/支线/Boss 战全部达标）。浮风睡前特别提供了本机 **Effekseer 1.80.8** 工具用于打造真正的 3D 粒子特效，并授权泠朔通宵自主定调推进。请在独立隔离目录 `tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v4/` 基于 V3 连续施工，**严禁停工等待确认**，完整保留 R1–R8 与 V1–V3 基线只读不改。

## 0. 工具路径与隔离安全
- 本机 Effekseer 工具目录：`C:\Users\章智皓\Documents\ChatGPT\AI百度游戏\work\tools\Effekseer-1.80.8\Effekseer1.80.8Win\Tool`（含 `Effekseer.exe`）
- 独立构建目录：`tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v4/`，独立存档 `campaign-v4-player.sav`；
- 严禁强杀非本脚本启动的已有 Dora 窗口，严禁擅自 `git commit / push`。

---

## 1. 核心目标：接入本机 Dora SSR `EffekNode` 原生 Effekseer 3D 粒子特效体系
1. **先验证 Dora SSR 1.10.2.10 原生 `EffekNode` API 与 `.efk` 版本兼容性**：
   - 检查本机 `Dora/en/Dora.d.ts` 中 `EffekNode`（`play` / `stop` / `position` / `scale` / `angle` / `speed` 等）接口；
   - 使用本机 `Effekseer 1.80.8` 制作/导出标准 `.efk`（及保留 `.efkefc` 工程源，若需指定导出版本以适配 Dora 1.10.2.10 内置 Effekseer runtime，请实机跑通无报错并验证真实像素渲染！），统一存放于 `full_campaign_v4/effects/` 并登记 SHA-256。
2. **打造 6 套克制、典雅、极具打击感与明代东方美学的 Effekseer 3D 特效并全量实机接入**：
   - **`fx_combo_heavy.efk`（主角第四式「破阵」重击爆发）**：金红/月白剑气弧光 + 细碎火星四溅，与 `Attack01` 第 4 式重击判定同步触发；
   - **`fx_perfect_dodge.efk`（玉青极限闪避 & 残时玉回溯爆发）**：标志性 **玉青（`#6FA597`）时空涟漪光环 + 晶莹上浮玉屑流光**，用于极限闪避触发与 `Y` 残时玉波次内回溯；
   - **`fx_rally_horn.efk`（`Q` 众志成城号令光环）**：主角周身向外扩散的暖金/朱砂战意冲击环 + 上升燃火气浪，与号角音效及全军火箭齐射同步；
   - **`fx_oil_fire.efk`（城防器械火油罐爆燃 & 火箭命中）**：暖橙红火焰爆裂 + 上升烟尘与火星，用于城墙火油罐触发及众志成城火箭落点；
   - **`fx_boss_break.efk`（赤帜浪人头目架势击破）**：震撼金白十字破防闪光 + 环形气浪，让破架瞬间爽感炸裂；
   - **`fx_cook_golden.efk`（永昌小馆「珍品」黄金火候出锅）**：温暖金色星火与袅袅轻烟在灶台上空绽放，配合珍品双倍铜钱结账！
3. **资源池与性能守卫**：
   - 统一通过 `EffekManager.lua` 管理 `EffekNode` 生命周期、最大并发上限与世界 3D 坐标同步，确保播放结束后干净清理无泄漏；
   - FHD 第四章终战第三波（同时包含火箭、火油爆燃、众志成城与头目破架特效）仍稳定保持 **~60 FPS**！

---

## 2. 终极 UI 细节精雕（修完 V3 审图最后 2 处微小瑕疵）
1. **宣纸手札底部按钮居中**：修正 `story-paper-dispatch-echo-QHD.png` 中底部 `收好信笺` 按钮文字略微偏左的问题，改为精确水平居中，视觉更庄重典雅。
2. **战意充能条双色呼吸脉动**：优化战斗左上 `众志成城 [Q]` 充能条，未满时显示清晰玉青进度条，满格 100% 时转为朱砂金亮并带柔和呼吸脉动提示玩家按 `Q` 释放。

---

## 3. V4 验收与交付物（全部落盘于 `chapter_complete/full_campaign_v4/`）
1. `full_campaign_v4/run.ps1`（支持 `campaign`、`chapter1`–`chapter4`、`epilogue`、`homestead`、`battle`）、`README.md`、`REPORT.md`、`EFFEKSEER_VFX_REPORT.md`、`verification.txt`、`performance.csv`、`FILES_SHA256.csv`。
2. **核心自动化回归全 PASS**：
   - 逐一实测 6 个 `.efk` 在 Dora 1.10.2.10 `EffekNode` 中真实加载、播放、像素差分非空（证明画面中真实渲染出粒子，不是空句柄）与干净销毁；
   - 全篇 32 节点/18 波连续通关、跨进程读档、自由家园建造与做菜、59 音频 v0.2.1、15 图标、FHD 第四章第三波含特效性能 ~60 FPS 与全部历史保护基线哈希 PASS。
3. **重点实机验图与展示片（`full_campaign_v4/review/`，FHD + QHD）**：
   - `v4-effekseer-vfx-plate-QHD.png`（6 格高清实拍拼图：破阵重击、玉青极限闪避/回溯、众志成城号令、火油爆燃、头目破架、珍品出锅金花）
   - `v4-siege-climax-QHD.png`（第四章城墙守卫 + Effekseer 特效 + 满格脉动战意条实拍）
   - `v4-paper-centered-QHD.png`（修复按钮居中后的宣纸手札实拍）
   - `v4-master-showcase.mp4`（原速 + 同 PID WASAPI 真录音轨终极展示片）。
