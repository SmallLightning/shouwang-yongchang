# 泠朔复核报告 · YC-CHAPTER-001-R3（音频 v0.2 实机接入与真实战场深化）
**日期：2026-11-28｜复核人：泠朔｜结论：通过（技术/音频/真实战斗/性能均达标，零致命阻断，立刻转入 R4 单窗口 UI 整合与音频 v0.2.1 热替换）**

## 1. 核验范围与实测证据
- 审阅报告：`chapter_complete/r3/REPORT.md`、`AUDIO_INTEGRATION_REPORT.md`、`BATTLE_COMBAT_REPORT.md`、`performance.csv`、`verification.txt`。
- 视觉抽检：`chapter_complete/r3/review/FHD-low.png`、`Attack01.png`。
- 自动化回归：14/14 项全通过（`paceTiming`、`campaignTest`、`continueTest`、`checks`、`chapterUITest`、`filmFinal`、`worldFilm`、`combatFilm`、`combatAudit`、`rulesAudit`、`cueAudit`、`soundAudit`、`hotAudit`、`entryAudit`）；20,124 份 R1/R2 保护基线文件逐个 SHA-256 一致。

## 2. 核心达标项
1. **真实音频全链路打通**：53 条 `YC-AUDIO-001A` 资产全部校验 SHA-256 与 48kHz/16-bit PCM；48 条实机 `playback_verified`，`AMB_BIRDS_NATURAL` 按规 `disabled_by_policy`，4 条预留。实现音乐/环境/音效三总线混音、对白 `-6.02 dB` 压低（`0.70 → 0.35`）、宗祠室内底声压低（`0.065`）、30 Hz 步态帧分材质触发与防抖、运行期热替换验证，并产出 3 条带同 PID WASAPI 实录音轨的原速审阅视频。
2. **真实个体战场与主角主动参战**：`CombatPeople.lua` 落盘个体士兵 HP/索敌/飞行箭矢/受击/阵亡与真实结算；`V` 键无缝切换战术观察与第三人称主动参战（`J` Attack01 挥击、`K` 格挡、`Space` 翻滚、`Y` 残时玉波次内回溯、HandR 训练刀挂点）；`combatFilm` 实测 28 敌击退、34/47 箭命中、主角 4 命中 13 格挡与第 2 波回溯重开。
3. **性能与节奏**：FHD 1920×1080 第三波密集交战低机位 **59.98 FPS**（P99 16.79ms）、高机位 **59.99 FPS**（P99 16.75ms），连续 8 场战斗 Lua 内存稳定在 3903–3907 KiB。主线步行继续缩减至 `297.55H / 123.07s`，仓管→王沛最长空白压至 `14.57s`。

## 3. 转入 R4 的明确收口项
1. **单窗口 UI 视觉统一（R4 核心）**：从 `FHD-low.png` 与 `Attack01.png` 可见，当前 Dora 窗口内仍在使用旧灰底圆角 ImGui 调试面板，与浮风已在 `yc-dora-ui-test` 拍板的 1:1 Antigravity 视觉风格不一致；R4 必须彻底替换为 1:1 统一风格单窗口 UI。
2. **宗祠与战场音乐热替换 v0.2.1**：`YC-AUDIO-001A` 已新增 6 首 ACE-Step 1.5 v0.2.1 音轨（`MUS_THEME_WANG.wav` / `_loop.wav`、`MUS_THEME_BATTLE.wav` / `_prep.wav` / `_low.wav` / `_high.wav`，59/59 PASS），浮风授权免耳听直接热替换入 R4。
