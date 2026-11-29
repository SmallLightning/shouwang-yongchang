# 第一章 R3 试玩

从「开始第一章」进入序章和三日主线。从「继续检查点」恢复本候选保存的姓名、章节进度、可选事件与资源。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$env:APPDATA\IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\chapter_complete\r3\run.ps1" chapter
```

直接试第三日上金三波，把命令末尾的 `chapter` 改成 `battle`。这个入口使用单独的演练存档。F10 退出。手动启动前请退出已打开的 Dora 试玩窗口，启动脚本会检查窗口状态。

## 操作

| 场景 | 操作 |
|---|---|
| 水乡探索 | WASD 移动，左 Shift 奔跑，右键拖动观察，滚轮缩放，R 回正。F / E 交谈或操作附近的门，V 操作窗。I 参与路边小事，H 沿路引导，再按 H 或手动移动可取消。 |
| 剧情与页面 | 空格跳过剧情。M 舆图，B 行囊，T 见闻，Esc 章节菜单。命名可留空。 |
| 战术观察 | WASD 平移相机，右拖旋转/俯仰，滚轮缩放。1–4 选队，Z / X / C 选防区，G 调动，Enter 开波，Tab 看选中的队，R 看全局。也可点现有战术面板。 |
| 主角参战 | **V** 在战术与第三人称之间切换。WASD 相机相对移动，左 Shift 奔跑，右拖仍控制镜头。**J** 近身轻击、**按住 K** 向身前格挡、**空格** 翻滚。布阵时可先走到想守的位置。 |
| 援护、回溯与结算 | 战术视角 J 援护所选防区，参战视角可点「防区援护」。**Y** 每波可回溯一次，退回该波布阵，重新分配两令。战报中 F 继续主线。 |

## 存档与依赖

主线使用本目录 `chapter-player.sav`。战中退出可从战前检查点重来。标题页新游戏与继续分开，请在需要保留旧进度时选择继续。首次试玩无须运行测试脚本。

依赖同一项目内的 R2、R1、镜头任务、YC-012A 及 YC-AUDIO-001A。启动器按相对层级读取。引擎取自本机 `C:\Daily_Software\Dora SSR`。浏览器 HUD 可另起 Windows PowerShell，在本目录执行 `python ui_link.py`，按终端地址打开；Dora 窗口本身也支持上述操作。

## 查证与复跑

- `review` 内三个 MP4 取自本候选的 Dora 原生帧和目标游戏进程的 WASAPI 环回声道。每个 MP4 旁的 JSON 记录采样间隔、对时方法和声轨峰值。
- `run.ps1 soundAudit` 检查真实音乐播放、同曲去重、鸟鸣禁用和总线音量。`worldFilm` 复跑路边事件与宗祠门内外。`filmFinal` 录制序章至首次对话。
- `run.ps1 combatFilm` 录制三波交战。`combatAudit` 在 FHD 跑两次第三波，以同一段交战比较低、高机位。`rulesAudit` 验证跨区行军、回溯及场景生命周期。
- `run.ps1 paceTiming` 以正常速度跑完整三天。`checks` 验证路边互动，`campaignTest` / `continueTest` 依次执行全章回归及新进程读档。`python verify_pages.py` 从真实浏览器页面驱动 Dora。
- `python inventory.py verify` 检查保护基线。`python inventory.py audio` 从已校验音频目录重建绑定。`ProcessAudio.exe` 只在录像模式随本次 Dora PID 启动，其源码和本机编译命令在同目录。

## 音频组后续交付

音频组交付新的王氏或战场 WAV 和预期 SHA-256 后，可在本目录按 `python stage_audio.py 逻辑ID WAV路径 预期SHA256` 发布。可用 ID 为 `MUS_THEME_WANG`、`MUS_THEME_BATTLE`。脚本只在 R3 的 hot_audio 下写入校验副本并原子更新该主题指针。正在运行的候选约一秒内发现更新，同主题交叉淡化至新声源；原音频包继续保存。专项实测为 `run.ps1 hotAudit`，测试副本位于证据目录。
