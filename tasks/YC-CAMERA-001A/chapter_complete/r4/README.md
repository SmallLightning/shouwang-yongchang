# 《守望·永昌》第一章 · R4 单窗口试玩

从第一章标题开始，在 Windows PowerShell 中运行：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$env:APPDATA\IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\chapter_complete\r4\run.ps1" chapter
```

直接体验上金战场，把末尾的 `chapter` 换成 `battle`。请先用 F10 正常退出自己的其他 Dora 游戏窗口。首次启动会在本目录创建引擎硬链接和运行缓存。当前本机使用 `C:\Daily_Software\Dora SSR`，游戏与音频按项目相对目录读取。保留同级 r3、r2、上层章节候选、YC-CAMERA-001A、YC-012A 及 YC-AUDIO-001A。试玩全程只需 Dora 窗口。

| 场景 | 操作 |
| --- | --- |
| 标题与码头 | 开始或继续，阅读序章声明，命名时可留空使用顾溯川。F/E 交互，空格跳过演出。 |
| 探索 | WASD 行走，左 Shift 奔跑，拖动旋转、滚轮缩放，R 回正，H 引路，I 与附近路边活动互动。 |
| 查看状态 | M 舆图、B 行囊、T/L 典籍、Esc 暂停。舆图可选地标和路边活动。功能页拦截世界输入。 |
| 布阵与间歇 | 点击队卡或 1–4 选队，Z/X/C 选防区，G 调动，Enter 开波。读队卡上的 ETA；在途人员抵达后才计入防区。波间最多两条调令。 |
| 交战 | V 切换战术观察与主角参战。参战时 J 挥击、按住 K 格挡、空格翻滚、Y 发动当波局部回溯。战术视角可点击援护。 |
| 结算 | 查看实际击退、突破、伤员、物资和救援数，继续剧情或选残时玉返回战前。 |
| 存读与退出 | 暂停页可保存、读档、回标题或退出。玩家存档为本目录 `chapter-player.sav`，战场直入使用 `battle-practice.sav`，自动回归另用测试档。需要保留旧进度时先备份自己的存档。 |
| 设置 | 声音页分别调音乐、环境和音效，保存在本目录 `ui-settings.txt`。画面页切换后须在 15 秒内确认，超时恢复上一个窗口状态。 |

## 审阅与复验

- [交付报告](REPORT.md) · [界面与输入](UI_INTEGRATION_REPORT.md) · [音频](AUDIO_INTEGRATION_REPORT.md)
- [原速有声实录](review/single-window-audio.mp4) · [FHD 码头](review/ui-hud-dock.png) · [船家对话](review/ui-dialogue-boatman.png) · [战斗中](review/ui-battle-live.png)
- `evidence/` 存原生 TGA、运行与采样记录，`review/` 提供同尺寸 PNG。带 HD 或 QHD 后缀的是对应分辨率实拍，无后缀的是 FHD。
- 开发复验可在此目录按顺序执行 `run.ps1 campaignTest`、`run.ps1 continueTest`、`run.ps1 checks`、`run.ps1 rulesAudit`、`run.ps1 settingsAudit`、`run.ps1 combatAudit`。用 `reviewHD`、`reviewFHD`、`reviewQHD`、`reviewFilm` 重采原生画面。每次使用独立 evidence 子目录。
- 重新打包需现有 Python、Pillow、NumPy、imageio-ffmpeg。依次执行 `python inventory.py verify`、`python inventory.py audio`、`python package_review.py`、`python encode_review.py reviewFilm single-window-audio`。最后生成 `python package_review.py hash`；清单不包含自身及可再生运行缓存。