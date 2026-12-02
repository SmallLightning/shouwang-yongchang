# 《守望·永昌》第一章 R8

在 Windows PowerShell 粘贴下行启动。按 F10 正常退出。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$env:APPDATA\IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\chapter_complete\r8\run.ps1" chapter
```

末尾改为 `battle` 可直接进入第三日布阵。章节和演练分别使用本目录的 `chapter-player.sav` 和 `battle-practice.sav`。已有游戏窗口时，先在其窗口正常退出。

### 试玩路线

1. 开始新章。城门远景可见两侧兵士交锋，留意箭矢落地与第五镜的逆飞。空格可跳过序章。
2. 码头命名后按 WASD 行走、左 Shift 奔跑、空格跳跃。右键拖动镜头、滚轮调距离、R 回正。右下罗盘中朱砂是主角，金点是任务，绿色为附近活动。
3. 用 F/E 交谈。接过农户的粮袋后，右侧获得卡滑入。按 B 可见真实任务物品，交给仓管后数量转入粮草。底栏依次为舆图 M、行囊 B、典籍 T、暂停 Esc、引路 H。
4. 首次进入布阵可阅读三步乡防指引。「下一步」和「跳过指引」随时可用，直接开始本波也会收起指引。
5. 在战略图点小队徽章选队，再点防区名称下达调令。也可按 1–4 选队、Z/X/C 选防区、G 确认。波间限两令。M 或 Tab 收起、展开战略图。收起后用 WASD、右键拖动和滚轮观察真实战场；点右侧队卡飞向该队，Home/F1 查看主角，Enter 开波。
6. 交战时 V 切换视角，J 挥击、K 格挡、左 Shift/C 翻滚、空格跳跃、Y 回溯。看完战报后继续推进章节。

### 复验与取证

运行器使用本机 Dora SSR、既有章节模块、战场代理、音频与美术资源。所有新增运行记录、存档和媒体保存在本候选内。图标来自工程 `assets/ui/icons`；第十五枚以外的预览拼图不参与运行。运行 `python build_flags.py` 可校验图标并重建四面带图标的 GLB 旗面。

同一启动命令可指定 `reviewHD`、`reviewFHD`、`reviewQHD` 采集原生图，`reviewFilm` 采集同 PID 音频和逐帧时间戳，`combatAudit` 采集 FHD 第三波性能。用 `campaignTest` 和 `continueTest` 先后启动两个进程检查通关与读档，`checks` 和 `rulesAudit` 用于路边事件及战斗规则回归。在本目录运行 `python encode_review.py reviewFilm r8-grand-showcase` 编码实录，`python release.py` 导出 PNG、视口及性能表，`python inventory.py verify` 比对基线，`python release.py hash` 更新交付清单。

[实测报告](REPORT.md) · [有声实录](review/r8-grand-showcase.mp4) · [QHD 城门远景](review/prologue-battle-QHD.png) · [QHD 收起战略图](review/ui-battle-3d-toggle-QHD.png)
