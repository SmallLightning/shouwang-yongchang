# 《守望·永昌》第一章 · R5 试玩

在 Windows PowerShell 中运行：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$env:APPDATA\IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\chapter_complete\r5\run.ps1" chapter
```

从封面可开始新章、继续本版存档、进入独立战场演练或退出。开始新章后阅读虚构声明；命名留空时使用顾溯川。也可把命令末尾的 `chapter` 换成 `battle` 直接练习布阵。当前已有 Dora 试玩时请先正常退出，F10 可结束游戏。

| 场景 | 操作 |
| --- | --- |
| 水乡探索 | WASD 移动，左 Shift 奔跑，右键拖动看四周，滚轮缩放，R 回正；F/E 与附近人物交谈，I 参与路边活动，H 引路。 |
| 典籍人物 | T/L 打开典籍，进入「角色详情」或从图鉴选择「查看人物立绘」。选中姓名可切换详情。M 舆图、B 行囊、Esc 暂停。 |
| 战前与间歇 | 点击队卡或按 1–4 选队，Z/X/C 选防区，G 调动，Enter 开波。波间最多两令。 |
| 交战 | V 切换战术与主角视角。主角使用 J 挥击、按住 K 格挡、空格翻滚、Y 发动当波回溯。战术视角可按当前防区援护。 |
| 存读与声音 | 暂停页保存或读取。玩家存档为 R5 目录的 `chapter-player.sav`，演练使用 `battle-practice.sav`。设置页可独立调音乐、环境、音效。 |

## 审阅与复验

[制作及回归报告](REPORT.md) · [有声实录](review/chapter1-final-showcase.mp4) · [三联战斗特效](review/vfx-combat-plate.jpg) · [王氏人物志](review/ui-codex.png) · [性能数据](performance.csv)。

本机引擎目录为 `C:\Daily_Software\Dora SSR`。运行器依次读取本版、R4/R3/R2、章节及 YC-012A 只读资源；立绘来自工程的 `assets/ui/portraits`，音频来自 YC-AUDIO-001A。新交付 `portrait_wang_de.png` 放在同一立绘目录后，下次构建立绘会优先加载。保持上述相对目录关系运行。

在 R5 目录执行 `python make_effects.py` 可重生成六个小型效果网格。以 `run.ps1 reviewFHD`、`reviewHD`、`reviewQHD` 采集三档验收帧；`reviewFilm` 采集展示片及本 PID 音轨；`combatAudit` 采集 FHD 帧时。通过 `campaignTest` 后运行 `continueTest` 可验证新进程读档。`checks`、`rulesAudit`、`settingsAudit` 分别检验路边事件、战斗规则及音量/分辨率。所有这些运行写入自己的 evidence 子目录，测试另用存档。

使用本机已有 Python、Pillow、NumPy 和 imageio-ffmpeg 生成交付：`python review_pack.py`，`python encode_review.py reviewFilm chapter1-final-showcase`，`python verify_release.py`，最后执行 `python package_review.py hash`。保护清单复验为 `python inventory.py verify`。