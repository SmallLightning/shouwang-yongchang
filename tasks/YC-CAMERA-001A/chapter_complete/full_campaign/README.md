# 《守望·永昌》全篇试玩

在 Windows PowerShell 里执行以下命令进入封面。首次游玩选「开始新章」，想先看筑堡或守城可点「章节选择」。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$env:APPDATA\IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\chapter_complete\full_campaign\run.ps1" campaign
```

| 末尾参数 | 入口 |
|---|---|
| campaign | 封面，新游戏或继续 |
| chapter1 | 未来虚构序章、命名、1556 年三日主线 |
| chapter2 | 《烽火乡关》，渡口接信，驰援、撤离与追思 |
| chapter3 | 《石筑永昌》，勘线、筹材、护工、合拢 |
| chapter4 | 《百年守望》，巡城、守堡、宁村来客 |
| epilogue | 《记忆长存》，现代遗存巡览与守望纪事 |
| battle | 第一章的独立三波练习 |

**操作。** WASD 按相机方向移动，右键拖动观察，滚轮缩放，R 回到身后，探索时左 Shift 奔跑，空格跳跃。靠近人物按 F/E；H 开关引路，Tab 轮选附近互动；M 舆图，B 行囊，T 典籍，Esc 暂停。电影和跨日转场支持空格跳过。

**立体部署。** 布阵或波间按 M / Tab 收起战略图。点世界中的小队旗标或右侧小队卡，再点世界中的防区标记或右侧防区名即可下令。键盘用 1–4 选队，Z/X/C 选防区，G 调动，Home 看主角，Enter 开波。行军线按实际路段延伸，旗标显示剩余 ETA；同一波间最多两令，在途小队抵达后计入战力。V 切换战术与主角，J 挥击，K 格挡，Shift/C 翻滚，空格跳跃，Y 回溯本波。战报按「继续剧情」交接。

**进度。** 每日 3 AP，自选筹备消耗 AP，主线免费。第三章的木石可在行囊查看。宁村来客的回忆可看完或跳过，两条路径均解锁文化图鉴。封面任选章节会从该章的默认状态开始；触发后续检查点会写入本候选的 `campaign-player.sav`。完整旅程的累计数由逐场结算产生。直入模式只累计实际经历的场次。战场练习使用单独的 `battle-practice.sav`。F10 退出，下次用「继续存档」。测试脚本使用专用存档。

**运行条件。** 使用本机 Dora SSR，保留此目录与 R8、前序任务、项目音频和 UI 图集的相对位置。启动器从 `C:\Daily_Software\Dora SSR` 建立本地运行缓存，临时映射空闲盘符用于原生截图。完整候选复用这些只读依赖。已有试玩窗口请先正常退出。

**复验。** 同一个 PowerShell 命令的末尾参数可换成 `worldChecks`、`journey`、`reload`、`reviewFHD`、`reviewQHD`、`reviewFilm`。先运行 journey 再运行 reload。图像在 evidence 目录按运行编号保存。审阅视频的剪辑由 FullReview.lua 在原生引擎里调度，每段取自实际模型、镜头及声音；连续通关回归另见 journey.log。重建阶段模型使用 `python build_world.py`。

实测工具还包括 `entrySmoke`（七个入口各运行 45 帧并退出）、`endingReview`（读取完整通关测试存档的纪事卡）和 `siegeBench`（分别从低、高机位实跑整个第三波）。在查看全篇纪事后点「翻阅致谢」，字幕停留 6 秒后回到封面。
