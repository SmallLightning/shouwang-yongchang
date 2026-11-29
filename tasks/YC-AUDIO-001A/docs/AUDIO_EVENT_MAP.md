# 《守望·永昌》音频事件映射表（AUDIO_EVENT_MAP）

> 版本：v0.1（YC-AUDIO-001A 独立资产库）  
> 说明：本映射表为后续 Dora 音频管理器预留统一事件 ID、替换路径、声道/空间模式、循环属性、优先级与推荐初始增益。**本轮不接入正式 Dora 代码。**

---

## 1. 音乐事件（Music Bus，默认 Ducking：对白时 -7 dB）

| Event ID | 资产路径（相对 `tasks/YC-AUDIO-001A/`） | 模式 | 循环 | 优先级 | 建议初始增益 | 对应场景 / 镜头参考 |
|---|---|---|---|---|---|---|
| `MUS_THEME_WATER_TOWN` | `music/MUS_THEME_WATER_TOWN.wav` | 2D Stereo | 否（试听母版） | 80 | -6 dB | 试听 / 剧情展示 |
| `MUS_THEME_WATER_TOWN_LOOP` | `music/MUS_THEME_WATER_TOWN_loop.wav` | 2D Stereo | **是** | 80 | -8 dB | 码头至街市日常探索（C001-23–25） |
| `MUS_THEME_WATER_TOWN_MOTIF` | `music/MUS_THEME_WATER_TOWN_motif.wav` | 2D Stereo | 否 | 85 | -6 dB | 苏醒后/首次看水乡短提示 |
| `MUS_THEME_WATCH` | `music/MUS_THEME_WATCH.wav` | 2D Stereo | 否 | 95 | -5 dB | 守望主题完整演出 / 第一章结尾 |
| `MUS_THEME_WATCH_SIMPLE` | `music/MUS_THEME_WATCH_simple.wav` | 2D Stereo | 否 | 90 | -7 dB | 王氏考验认可 / 静谧情感段 |
| `MUS_THEME_WATCH_MOTIF` | `music/MUS_THEME_WATCH_motif.wav` | 2D Stereo | 否 | 90 | -6 dB | 章节过渡 / 主题变奏素材 |
| `MUS_THEME_JADE` | `music/MUS_THEME_JADE.wav` | 2D Stereo | 否 | 95 | -6 dB | 残时玉主题试听 |
| `MUS_THEME_JADE_MOTIF` | `music/MUS_THEME_JADE_motif.wav` | 2D Stereo | 否 | 95 | -5 dB | 残时玉特写（C001-07） |
| `MUS_THEME_JADE_CHARGE` | `music/MUS_THEME_JADE_charge.wav` | 2D Stereo | 否 | 95 | -5 dB | 回溯蓄能过渡（C001-08） |
| `MUS_THEME_JADE_RELEASE` | `music/MUS_THEME_JADE_release.wav` | 2D Stereo | 否 | 98 | -4 dB | 时空逆流释放（C001-09–12） |
| `MUS_THEME_JADE_TAIL` | `music/MUS_THEME_JADE_tail.wav` | 2D Stereo | 否 | 90 | -6 dB | 切入 1556 河面余音（C001-13–14） |
| `MUS_THEME_WANG` | `music/MUS_THEME_WANG_draft.wav` | 2D Stereo | 否（P1初稿） | 85 | -8 dB | 王氏宗祠（C001-26–33，待定型） |
| `MUS_THEME_BATTLE` | `music/MUS_THEME_BATTLE_draft.wav` | 2D Stereo | 否（P1初稿） | 90 | -6 dB | 守城战基础草案（待战斗系统冻结） |

---

## 2. 残时玉音效事件（Jade / Special Bus，高优先级）

| Event ID | 资产路径 | 模式 | 循环 | 优先级 | 建议初始增益 | 绑定动作/分镜事件预留 |
|---|---|---|---|---|---|---|
| `SFX_JADE_IDLE` | `sfx/jade/SFX_JADE_IDLE.wav` | 2D/3D Stereo | **是** | 70 | -10 dB | 玉佩激活待机 |
| `SFX_JADE_GLOW` | `sfx/jade/SFX_JADE_GLOW.wav` | 2D Stereo | 否 | 92 | -4 dB | `JADE_GLOW_START` / C001-07 |
| `SFX_JADE_CHARGE` | `sfx/jade/SFX_JADE_CHARGE.wav` | 2D Stereo | 否 | 94 | -3 dB | `ACT-HERO-REWIND` 蓄能段 |
| `SFX_JADE_CRACKLE` | `sfx/jade/SFX_JADE_CRACKLE.wav` | 2D Stereo | 否 | 88 | -6 dB | 碎片微光响应 / C001-07 |
| `SFX_JADE_RELEASE` | `sfx/jade/SFX_JADE_RELEASE.wav` | 2D Stereo | 否 | 98 | -2 dB | `REWIND_RELEASE` / C001-08 |
| `SFX_REWIND_START` | `sfx/jade/SFX_REWIND_START.wav` | 2D Stereo | 否 | 96 | -3 dB | 时空逆流开始 / C001-09 |
| `SFX_REWIND_LOOP` | `sfx/jade/SFX_REWIND_LOOP.wav` | 2D Stereo | **是** | 92 | -6 dB | 时空逆流持续 / C001-09–12 |
| `SFX_REWIND_END` | `sfx/jade/SFX_REWIND_END.wav` | 2D Stereo | 否 | 95 | -4 dB | 回溯结束切入码头 / C001-14 |

---

## 3. 水乡环境音效事件（Ambience Bus）

| Event ID | 资产路径 | 模式 | 循环 | 优先级 | 建议初始增益 | 使用说明 |
|---|---|---|---|---|---|---|
| `AMB_DOCK_WATER_SOFT` | `sfx/environment/AMB_DOCK_WATER_SOFT.wav` | 2D/3D Stereo | **是** | 40 | -6 dB | 码头主水声底层（安静不规则） |
| `AMB_BOAT_WOOD` | `sfx/environment/AMB_BOAT_WOOD.wav` | 3D 点声源/立体声 | 偶发 | 45 | -8 dB | 泊船木桩处随机间隔触发 |
| `AMB_ROPE_FRICTION` | `sfx/environment/AMB_ROPE_FRICTION.wav` | 3D 点声源/立体声 | 偶发 | 45 | -8 dB | 码头系缆/老船家整理船缆 |
| `AMB_PADDLE_WATER` | `sfx/environment/AMB_PADDLE_WATER.wav` | 3D 点声源/立体声 | 偶发 | 50 | -6 dB | 河道行船/船桨入水事件 |
| `AMB_REEDS_WIND` | `sfx/environment/AMB_REEDS_WIND.wav` | 2D/3D Stereo | **是** | 38 | -8 dB | 岸边芦苇微风层 |
| `AMB_BIRDS_NATURAL` | `sfx/environment/AMB_BIRDS_NATURAL.wav` | 2D Stereo | 偶发 | 20 | **默认静音（试用）** | 合成试验轨；建议替换为 CC0 实地录音后再启用 |
| `AMB_VILLAGE_FAR` | `sfx/environment/AMB_VILLAGE_FAR.wav` | 2D/3D Stereo | **是** | 35 | -10 dB | 远景聚落生活氛围（无清晰人声词句） |

---

## 4. 通用物体与材质音效事件（World SFX Bus，Mono 供 3D 空间化）

| Event ID | 资产路径 | 模式 | 循环 | 优先级 | 建议衰减距离 | 预留动作/交互绑定 |
|---|---|---|---|---|---|---|
| `SFX_WOOD_DOOR_OPEN` | `sfx/objects/SFX_WOOD_DOOR_OPEN.wav` | 3D Mono | 否 | 65 | 1–12H | `DOOR_CONTACT` 开门 |
| `SFX_WOOD_DOOR_CLOSE` | `sfx/objects/SFX_WOOD_DOOR_CLOSE.wav` | 3D Mono | 否 | 65 | 1–12H | 门扇闭合帧 |
| `SFX_WOOD_CRATE` | `sfx/objects/SFX_WOOD_CRATE.wav` | 3D Mono | 否 | 60 | 1–10H | 搬运/推放木箱 |
| `SFX_BAMBOO_BASKET` | `sfx/objects/SFX_BAMBOO_BASKET.wav` | 3D Mono | 否 | 58 | 1–8H | 街市/农户放置竹篮 |
| `SFX_COIN_LIGHT` | `sfx/objects/SFX_COIN_LIGHT.wav` | 3D Mono | 否 | 62 | 1–6H | 商贩交易少量铜钱 |
| `SFX_PAPER_FLIP` | `sfx/objects/SFX_PAPER_FLIP.wav` | 3D Mono | 否 | 60 | 1–6H | 宗祠翻阅地图/文书 |
| `SFX_FOOTSTEP_STONE` | `sfx/objects/SFX_FOOTSTEP_STONE.wav` | 3D Mono | 否 | 55 | 1–8H | `FOOT_L/R_CONTACT` 石板材质 |
| `SFX_FOOTSTEP_WOOD` | `sfx/objects/SFX_FOOTSTEP_WOOD.wav` | 3D Mono | 否 | 55 | 1–8H | `FOOT_L/R_CONTACT` 码头/室内木板 |
| `SFX_CLOTH_MOVE` | `sfx/objects/SFX_CLOTH_MOVE.wav` | 3D Mono | 否 | 48 | 1–5H | 转身/交互/起身衣料摩擦 |

---

## 5. 校场器械音效事件（Training / Combat Prep Bus，Mono 供 3D 空间化）

| Event ID | 资产路径 | 模式 | 循环 | 优先级 | 建议衰减距离 | 预留动作绑定（暂不接战斗逻辑） |
|---|---|---|---|---|---|---|
| `SFX_BOW_DRAW` | `sfx/training/SFX_BOW_DRAW.wav` | 3D Mono | 否 | 70 | 1–12H | 弓箭手拉弓帧 |
| `SFX_ARROW_RELEASE` | `sfx/training/SFX_ARROW_RELEASE.wav` | 3D Mono | 否 | 75 | 1–15H | 弓箭手放箭帧 |
| `SFX_ARROW_TARGET` | `sfx/training/SFX_ARROW_TARGET.wav` | 3D Mono | 否 | 74 | 1–15H | 箭矢命中木靶 |
| `SFX_SPEAR_SWING` | `sfx/training/SFX_SPEAR_SWING.wav` | 3D Mono | 否 | 72 | 1–12H | 长枪突刺/挥动帧 |
| `SFX_SHIELD_HIT` | `sfx/training/SFX_SHIELD_HIT.wav` | 3D Mono | 否 | 76 | 1–15H | 刀盾格挡受击 |
| `SFX_METAL_CLASH` | `sfx/training/SFX_METAL_CLASH.wav` | 3D Mono | 否 | 78 | 1–18H | 兵器金属交击 |
| `SFX_TRAINING_FOOTSTEP` | `sfx/training/SFX_TRAINING_FOOTSTEP.wav` | 3D Mono | 否 | 55 | 1–10H | 校场夯土地面队列步伐 |

---

## 6. UI 交互音效事件（UI Bus，2D Stereo，不受 3D 衰减）

| Event ID | 资产路径 | 模式 | 循环 | 优先级 | 建议初始增益 | 适配 HUD / 扩展 UI 动作 |
|---|---|---|---|---|---|---|
| `UI_HOVER` | `sfx/ui/UI_HOVER.wav` | 2D Stereo | 否 | 40 | -6 dB | 按钮/条目鼠标悬停 |
| `UI_PRESS` | `sfx/ui/UI_PRESS.wav` | 2D Stereo | 否 | 60 | -3 dB | 按钮按下 |
| `UI_CONFIRM` | `sfx/ui/UI_CONFIRM.wav` | 2D Stereo | 否 | 75 | -2 dB | 确认操作/对话提交 |
| `UI_CANCEL` | `sfx/ui/UI_CANCEL.wav` | 2D Stereo | 否 | 70 | -3 dB | 取消/返回 |
| `UI_ERROR` | `sfx/ui/UI_ERROR.wav` | 2D Stereo | 否 | 75 | -2 dB | 行动点不足/操作无效 |
| `UI_PAGE_OPEN` | `sfx/ui/UI_PAGE_OPEN.wav` | 2D Stereo | 否 | 65 | -3 dB | 打开任务/图鉴/地图面板 |
| `UI_PAGE_CLOSE` | `sfx/ui/UI_PAGE_CLOSE.wav` | 2D Stereo | 否 | 65 | -3 dB | 关闭面板 |
| `UI_ITEM_PICK` | `sfx/ui/UI_ITEM_PICK.wav` | 2D Stereo | 否 | 68 | -3 dB | 选中物品/兵种/防区 |
| `UI_TASK_COMPLETE` | `sfx/ui/UI_TASK_COMPLETE.wav` | 2D Stereo | 否 | 88 | -2 dB | 任务完成/里程碑解锁 |
