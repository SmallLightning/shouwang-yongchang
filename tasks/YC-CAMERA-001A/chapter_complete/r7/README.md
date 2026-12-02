# 《守望·永昌》第一章 R7 试玩

在 Windows PowerShell 粘贴下行，从命名、码头探索玩到第三日战后。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$env:APPDATA\IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\chapter_complete\r7\run.ps1" chapter
```

将末尾 `chapter` 改为 `battle`，即可从第三日战前布阵直接试玩。若已有 Dora 游戏窗口，先在原窗口正常退出。F10 退出 R7。章节使用本目录的 `chapter-player.sav`，独立演练使用 `battle-practice.sav`。暂停页可存读章节进度。战报确认后保存结算及下一节点。

| 状态 | 操作 |
| --- | --- |
| 命名 | 中文输入法可直接输入。左右键移动光标，退格编辑。空白使用顾溯川；点击「应声上岸」确认。 |
| 探索 | WASD 相对镜头移动，左 Shift 奔跑，空格跳跃。右键拖动观察、滚轮缩放，R 手动回正。 |
| 交互 | F 或 E 执行右侧高亮选项。多项并列时 Tab 循环，亦可直接点击。路人头顶的短句会自行淡出。领取的任务粮袋在 B → 任务物品中，交仓后查看粮食。 |
| 快捷入口 | M 舆图、B 行囊、T 典籍、Esc 暂停、H 引路。小地图上朱砂为主角，金色为主线，绿色为附近活动。 |
| 剧情、日末 | F/E 回应对白。空格可跳过演出或日历。看完「乡防纪事」点继续，才会推进章节。 |
| 布阵、调度 | 1–4 或点小队卡选队，Z/X/C 选择防区，G 下令，Enter 开波。行军中的队伍按实际 ETA 抵达。 |
| 交战 | V 切换战术总览和主角跟随。总览下选队飞向该队，Home/F1 或「查看主角」飞回主角。主角按 J 挥击，K 格挡，左 Shift/C 翻滚，空格跳跃，Y 激活残时玉。 |

[实测报告](REPORT.md) · [原速有声展示](review/r7-final-showcase.mp4) · [QHD 命名](review/ui-naming-QHD.png) · [QHD 调度](review/ui-battle-deploy-clean-QHD.png) · [验收日志](verification.txt)

### 在本机复验

R7 的 Lua 查找顺序从本目录开始，随后只读加载项目中的 R6–R1、YC-012A、YC-AUDIO-001A、工程立绘和本机 Dora SSR。运行器为每次实测创建独立 evidence 子目录。

- `reviewFHD`、`reviewQHD`、`reviewHD` 采集命名、HUD、粮袋、宗祠、结算、跨日和战场原帧。`reviewFilm` 使用本次引擎 PID 的 WASAPI 回环录制音频及逐帧时间戳。
- `campaignTest`、`continueTest` 分两个进程验证三天流程和读档。`checks` 验证九处 F/E 互动与奖励去重。`combatAudit` 采样第三日第三波 FHD 低、高机位。`rulesAudit` 检查行军、调度、回溯与多轮退出。
- 在本目录运行 `python encode_review.py reviewFilm r7-final-showcase` 编码视频，`python release.py` 导出并校验图片、测量数据和音轨，`python inventory.py verify` 比对受保护基线，`python release.py hash` 重建文件清单。
