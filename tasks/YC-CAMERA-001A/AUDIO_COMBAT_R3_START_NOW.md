# YC-CHAPTER-001-R3：音频 v0.2 实机接入、真实战场交战与主角主动参战深化

浮风已审核并满意 `YC-AUDIO-001A` v0.2 音乐与音效资产，并授权按既定设计方案继续推进第一章核心体验收口。R2（`chapter_complete/r2/`）经泠朔复核**条件通过**，作为受保护基线保留。请直接开始 R3 施工，无需停工等待二次确认。

## 0. 隔离边界与运行安全
- 在 `tasks/YC-CAMERA-001A/chapter_complete/r3/` 建立独立 R3 候选目录，**完整保留 `chapter_complete/`（R1）与 `chapter_complete/r2/`（R2）只读基线**，严禁覆盖 `YC-012A`、`MAP-003/MAP-007` 正式源或 `C:\Users\章智皓\.gemini\antigravity\scratch\yc-ui-research` UI 原型，严禁擅自 `git commit / push`。
- 启动任何自动化 Dora 进程前，**严禁强杀非本脚本启动的已有 Dora 窗口**（如浮风正在试玩，请确保仅管理本脚本自己拉起的进程 PID）。
- 继续遵循 `docs/GAME_DESIGN.md` → `docs/CAMERA_DIRECTION_AND_CINEMATIC_GUIDE.md` → `docs/CHAPTER_01.md` → `docs/DECISIONS.md`（D046/D047）的最高优先级。

---

## 1. 模块 A：接入已批准的 `YC-AUDIO-001A` v0.2 真实音频（结束静音预览）
资产目录：`C:\Users\章智皓\AppData\Roaming\IppClub\DoraSSR\守望·永昌\tasks\YC-AUDIO-001A\`（详见其 `docs/ASSET_CATALOG.md`、`logs/SHA256SUMS.txt`）。
1. **真实接线 `AudioBindings.lua` 与升级 `ChapterAudioRouter.lua`**：
   - 将 `YC-AUDIO-001A` 中已验收的 53 条 48kHz/16-bit WAV 按逻辑映射接入 R3（优先复用项目相对/只读路径或校验 SHA-256 的受控索引，不破坏原目录）。
   - **音乐流（BGM）**：
     - 标题/王氏考验/守望主线/战后收束：`MUS_THEME_WATCH.wav` / `MUS_THEME_WATCH_simple.wav` / `MUS_THEME_WATCH_motif.wav`
     - 水乡日常（码头/街市/农田/粮仓）：`MUS_THEME_WATER_TOWN_loop.wav`（无缝循环）与 `MUS_THEME_WATER_TOWN.wav`
     - 残时玉回溯与玉光：`MUS_THEME_JADE.wav` / `MUS_THEME_JADE_charge.wav` / `MUS_THEME_JADE_release.wav` / `MUS_THEME_JADE_tail.wav`
     - 宗祠（`MUS_THEME_WANG`）与战场（`MUS_THEME_BATTLE`）：当前 `YC-AUDIO-001A` 内为 `v0.1` draft（`MUS_THEME_WANG_draft.wav`、`MUS_THEME_BATTLE_draft.wav`）。请在 `AudioBindings.lua` 中接入并**明确标注 `v0.1_draft_replaceable`**，确保后续音频线升级 v0.2 时零代码热替换；`MUS_THEME_SILENCE` 保持真正淡出留白。
     - 实现状态防抖（同主题不重复重启）、平滑交叉淡入淡出。
   - **区域环境声床（Ambience）**：
     - 码头 `AMB_DOCK_WATER_SOFT.wav` + 偶发 `AMB_BOAT_WOOD.wav` / `AMB_ROPE_FRICTION.wav` / `AMB_PADDLE_WATER.wav`；农田 `AMB_REEDS_WIND.wav`；街市/村落 `AMB_VILLAGE_FAR.wav`。
     - **`AMB_BIRDS_NATURAL.wav` 严格按规范保持默认静音/禁用**，不得自动播放。
     - 进出宗祠室内（`ANCESTRAL_HALL_IN`）时平滑压低室外环境声床。
   - **动作、剧情、物件、训练与 UI 音效（SFX）**：
     - 脚步（`SFX_FOOTSTEP_STONE.wav` / `SFX_FOOTSTEP_WOOD.wav` / `SFX_TRAINING_FOOTSTEP.wav`）按 `CLIPS.json` 30 Hz 真实步态帧触发，并区分木栈道/室内木地与石板/夯土，避免连发破音。
     - 门开关、木箱、竹筐、布料、纸页、铜钱、残时玉充能/释放/回溯循环、UI 悬停/确认/取消/翻页/任务完成、以及战场弓弦/放箭/中靶/挥枪/刀剑交击/盾牌受击全部映射真实 WAV。
   - **对白与演出混音压低（Ducking）**：进入对白或关键演出时自动压低 BGM 与环境声床音量（建议 -6 dB 左右，实际以 Dora Audio API 支持的增益/音量接口实测为准），结束后平滑恢复。
2. **音频验收证据**：
   - 更新 `r3/AUDIO_CUE_PLACEMENT.csv` 与 `r3/AUDIO_INTEGRATION_REPORT.md`，真实区分 `playback_verified`（引擎实机触发且文件存在、无报错）、`v0.1_draft_replaceable`、`disabled_by_policy`（如鸟鸣）与 `reserved`。禁止批量标绿。

---

## 2. 模块 B：第一章真实战场交战与主角主动参战深化（补齐核心玩法缺口）
在完整保留 R1/R2 已通过的三防区（主陆路/侧翼/水岸）、四队（弓/枪/刀盾/预备队）、路线 ETA、在途不计战力、波间暂停最多两令、士气伤亡延续、敌方试探/集中/佯攻预警的基础上，将战斗从“抽象代理状态机”升级为**真正可玩、可见、可听的 3D 实时轻策略 + 主角主动参战**：
1. **个体敌人与我方小队真实交锋**：
   - 将敌军与我方小队拆分为具象个体士兵实例（保留高效低 draw-call 策略，沿用单 primitive/批处理经验，不破坏帧率），每个敌兵具备独立 **HP、位置、朝向、目标防区/锁敌对象、受击硬直/击退与真实阵亡倒地/移除**。
   - 我方弓队发射真实可见抛物线/飞行箭矢并按命中结算伤害与 `SFX_ARROW_RELEASE` / `SFX_ARROW_TARGET`；枪队在前排形成拒马/突刺交锋区并触发 `SFX_SPEAR_SWING`；刀盾队承伤格挡并触发 `SFX_SHIELD_HIT` / `SFX_METAL_CLASH`。
   - 战后结算的伤亡、击退敌数、防区完整度与物资损失必须由**真实个体交战结果**汇总，不再是纯数值公式空转。
2. **主角顾溯川主动参战与局部援护**：
   - 战斗交战期，玩家在自由切换战术视角（全战式自由平移/旋转/俯仰/缩放）与第三人称跟随视角之间**不暂停战斗、不抢控制权**。
   - 在第三人称下，玩家可直接操控顾溯川奔赴任意防区主动参战：
     - **基础动作**：移动/奔跑、轻击/挥击（左键或 `J`）、格挡/架势（右键按住或 `K`，不与镜头旋转冲突，键位请在 `README.md` 写明）、闪避/翻滚（空格或 `L`/双击方向）。
     - **真实战斗效果**：主角攻击可真实削减范围内敌兵 HP、打断敌兵推进并提振所在防区小队士气；格挡成功触发减伤与 `SFX_METAL_CLASH` / `SFX_SHIELD_HIT`；若主角承伤过高触发退避提示或可激活**残时玉局部回溯**（附带 `MUS_THEME_JADE_release` / `SFX_REWIND_START` 音画反馈，允许重调本波防线，但不改写历史大结局）。
   - 优先使用 `GuSuchuan-ACT-R2.glb` 中已有的 `Roll` / `Dodge` / `Block` / `Grip` 等真实动画片段；如确需补强劈砍/收剑动作，主动通过桌面通道联系建模线程 `01a2187c-0e5f-72f2-8028-29caa352572a` 申请补充并登记 `MODEL_TEAM_HANDOFF_LOG.md`，先用已登记可替换动作继续，不等待阻塞。
3. **性能守卫**：
   - 在 FHD（1920×1080）下实测第三日第三波最大规模交战（低机位 + 战术高机位），输出 `r3/performance.csv`，确保平均帧率接近 60 FPS、无持续卡顿或内存泄漏。

---

## 3. 模块 C：R2 余留长路段微调与全章回归
1. **长路段再检视**：在不缩放或重排 MAP-003/MAP-007 正式骨架前提下，重点复核第一日 `keeper → pei`（R2 为 35.8s）与第二日 `smith → scout`（R2 为 25.1s），通过更顺滑的动线衔接或沿途可视生活动态，力争将无选做直跑走路占比从 `43.3%` 进一步优化至更舒适区间，并更新 `r3/PACING_AUDIT.csv`。
2. **全量回归**：
   - 三日 14 主线节点、五波战斗、跨进程读档、9 个路边可选事件（不重复领奖/不锁主线）、11 项浏览器→Dora UI 焦点联调、以及 `BASELINE_SHA256.csv` 保护校验全部通过。

---

## 4. R3 交付与验收物（全部落盘于 `chapter_complete/r3/`）
1. `r3/run.ps1`（独立试玩入口与独立存档 `chapter-player.sav`，不影响 R1/R2 存档）、`r3/README.md`（清晰列明探索与战斗键位）。
2. `r3/REPORT.md`、`r3/AUDIO_INTEGRATION_REPORT.md`、`r3/AUDIO_CUE_PLACEMENT.csv`、`r3/BATTLE_COMBAT_REPORT.md`、`r3/PACING_AUDIT.csv`、`r3/performance.csv`、`r3/FILES_SHA256.csv`。
3. **原速实录视频**（放于 `r3/review/`，尽量**带真实录制的音频轨**或明确注明音频合成/实录方式，严禁伪造音画同步）：
   - 序章城破 + 回溯 + 码头苏醒（验证 `MUS_THEME_JADE` / `MUS_THEME_WATER_TOWN` / `AMB_DOCK_WATER_SOFT` 与对白压低）
   - 水乡探索 + 进出宗祠 + 路边事件（验证区域声床与室内外切换、脚步与物件 SFX）
   - 第三日上金三波实战（展示布阵、自由战术视角、个体敌兵攻防与阵亡、主角切换第三人称主动参战/格挡/残时玉回溯与战后结算）
4. 完成后保持线程清晰汇报实际数据、已知限制与下一步建议。
