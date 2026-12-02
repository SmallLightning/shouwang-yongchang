<!-- YC-CHAPTER-001 begin -->
# 第一章试玩 · 2026-11-28

在 Windows PowerShell 当前窗口粘贴这一行。若已有 Dora 试玩窗口，请先聚焦旧窗口按 F10 正常退出。

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "$env:APPDATA\IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\chapter_complete\run.ps1" chapter
```

点「开始第一章」，序章后输入姓名，留空使用顾溯川。按 WASD 移动，Shift 跑，右键拖动转镜，滚轮调距。H 沿现有道路前往目标，再按 F 或 E 交谈；手动移动取消引路。P 打开章节菜单，M 舆图、B 行囊、T 当日任务；Esc 返回，演出中空格跳过。对话停在船家提问时可按 F 或点选回复。门边 F 开门、V 开窗。

战场选 1–4 队，Z/X/C 选主陆、侧翼、水岸，G 调动，Enter 开波，J 援护，Tab 看所选队，R 看全局。战报选继续或重返本场布阵前。第三日战后还要回报王叔杲才到章末。

命名、任务及奖赏等安全节点写入 chapter_complete/chapter-player.sav。标题「继续检查点」可恢复。探索中打开操作说明可确认重新开章。F10 退出。测试模式使用独立存档。只想看三波战场，可将启动命令末尾的 chapter 改为 battle。

运行依赖为本机 Dora SSR 1.10.2.10、同级 YC-012A 和上级镜头样片资源。启动器在子目录建私有引擎缓存并临时映射空闲盘符，退出释放。纯 PowerShell 试玩无需 Python；复验工具使用本机已有 Python、Pillow/NumPy/Shapely、Playwright/Edge 和 FFmpeg。

[章节验收与实测](CHAPTER_COMPLETION_MATRIX.md) · [全章演练录像](chapter_complete/delivery/chapter-flow-4x-silent.mp4) · [三波战场录像](chapter_complete/delivery/three-waves-silent.mp4)
<!-- YC-CHAPTER-001 end -->

# 第一章试玩与镜头预演

在 Dora 工作空间展开「守望·永昌 → tasks → YC-CAMERA-001A」，打开 **chapter.lua** 并选 **Run This / 运行当前文件**。标题页选「开始第一章」，序章演出后在码头输入姓名，留空使用顾溯川。到章末会显示本防区伤员、物资损失、救援和第二章引子。

| 操作 | 第一章中的效果 |
|---|---|
| WASD、右键拖动、滚轮 | 按镜头方向行走，自由观察，调节距离 |
| R | 镜头回到角色身后 |
| F / E、H | 与目标交谈并继续，或自动沿既有道路引路。手动移动取消引路。靠近门口且无剧情交互时，F 开门 |
| V、J | 操作邻近窗户，演练时援护已选防区 |
| 空格 | 跳过当前演出并走同一个收尾流程。船家等回应时按 F |
| Esc | 关闭当前输入页，或打开章节进度并返回标题。标题可继续已有检查点 |
| F10 | 退出当前独立试玩 |

第 1 天可在船家、商贩和农户处选择额外劳作。校场和后续演练沿用原任务面板的部队选择、调往防区、开始本波和援护按钮。结束第 3 天三波后，还需向王叔杲回报才能完章。

**存档。** 玩家槽为本目录 `chapter-player.sav`。默认命名、剧情节点和演练结束触发检查点。标题「继续检查点」恢复当前大节点。波内队列、行军秒数、镜头姿态和正在播放的镜号均为临时状态。「操作与进度 → 重新开章」带二次确认。自动验收另用 `chapter-acceptance.sav`。

**运行依赖。** 章节只读使用同级 `../YC-012A/` 的 Lua、GLB、碰撞、路网和任务表。在 Windows PowerShell 7 中进入本目录后也可运行 `./run.ps1 chapter`。独立启动器使用已安装的 `C:\Daily_Software\Dora SSR`，在本任务缓存中硬链接引擎/字体，并为该次运行选择空闲盘符。已有 Dora 正运行时请使用工作空间的 Run This。

**镜头实验场。** 单独运行 `preview.lua` 或 `./run.ps1 play`。F5 播放整套镜头，空格跳过，F 回应；F6 进入自由观察，Esc 返回。观察场支持 WASD、右拖和滚轮。实验场和章节入口各自持有自己的场景。

**Antigravity 联调。** 运行 `python ui_link.py`，浏览器访问 `http://127.0.0.1:18741/?page=hud`。原型及图片从已安装的 Antigravity 目录只读提供。点击舆图、返回、设置应用等，轮询适配器会把页面焦点和配置交给本任务内正在运行的 Dora。关页后回到 Dora 窗口继续操作。这个可选联调使用两个窗口。原生章节演练和任务面板沿用 YC-012A。关闭服务用 Ctrl+C。

**复验。** 单独依次运行 `./run.ps1 campaignTest`、`./run.ps1 continueTest`；再按需运行 HD、FHD、QHD、film、chapterFilm。每次建立独立证据目录。浏览器联调用 `python verify_ui.py`，依赖本机已有 Edge、Python Playwright。视频由 `archive.py` 调用已有 imageio-ffmpeg 编码。具体结果见 REPORT.md、review/runs.json 和原始运行日志。

## 第一章战术试玩

在 PowerShell 中运行下方命令，可直接打开第三天三防区战场。此独立练习使用自己的存档，F10 退出。将最后一个参数换成 chapter，可从正常章节入口体验三天剧情。

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "$env:APPDATA\IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\run.ps1" battle
```

可用鼠标点队伍和防区，或用 1–4 选队、Z/X/C 选主陆路／侧翼／水岸、G 调动、Enter 开波、J 援护、Tab 聚焦、R 总览。战中 Esc 可返回标题，战后 F 可继续剧情。布局与实测见 [战术试玩报告](battle/REPORT.md)。

可选伴随界面沿用 Antigravity 的原型。在本目录的第二个 PowerShell 运行 `python ui_link.py`，浏览器打开 `http://127.0.0.1:18741/?page=battle&liveBattle=1`。原生窗口和伴随页面任选其一即可发令。

<!-- R1_RESULT -->
## R1 试玩入口

在 Windows PowerShell 运行以下指令。若已打开另一个试玩窗口，先在那个窗口按 F10 退出。

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "$env:APPDATA\IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\chapter_complete\run.ps1" chapter
```


[首次游玩观察表](FIRST_PLAYTEST_GUIDE.md) · [质量报告与录像](QUALITY_REWORK_REPORT.md)
<!-- /R1_RESULT -->
