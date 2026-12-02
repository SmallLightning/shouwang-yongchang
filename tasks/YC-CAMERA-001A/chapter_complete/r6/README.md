# 《守望·永昌》第一章 R6 试玩

在 Windows 自带的 PowerShell 粘贴下行，进入 R6 封面。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$env:APPDATA\IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\chapter_complete\r6\run.ps1" chapter
```

将末尾的 `chapter` 替换为 `battle` 可直接试玩第三日布阵。若已有 Dora 试玩窗口，请从原窗口正常退出再启动。F10 结束本次试玩。暂停页可保存或读取 R6 的 `chapter-player.sav`，封面演练使用独立的 `battle-practice.sav`。

| 地点或状态 | 操作 |
| --- | --- |
| 码头至街巷 | 右键拖动水平或上下观察，滚轮调距。W 向镜头前方移动，A/D 横移，左 Shift 跑。镜头方位保留，按 R 主动回到角色身后。顶部文字指示目标相对方位。 |
| 与人物交谈 | F 或 E 开始或继续交谈。先看建立镜头，再读对白。船家询问处可选回应。空格可跳过剧情或日历转场。 |
| 日常活动与菜单 | I 参与就近的路边活动，H 切换引路。M 舆图、B 行囊、T/L 典籍、Esc 暂停。 |
| 布阵与波间 | 1–4 选队，Z/X/C 选防区，G 下令调动，Enter 开波。地图徽章显示实际到位人数，移动亮点展示路线，ETA 为行军剩余秒数。 |
| 交战 | V 切换战术与主角视角。主角按 J 挥击，按住 K 格挡，空格翻滚，Y 回溯当波。受伤敌兵出现细血条；成功挥击命中时短暂停顿。 |

### 审阅文件

[实测报告](REPORT.md) · [有声展示片](review/r6-polish-showcase.mp4) · [QHD 声明](review/ui-declaration-QHD.png) · [QHD 暂停](review/ui-pause-QHD.png) · [宗祠对话](review/ui-dialogue-wang-pei.png) · [木活字落印](review/ui-day-transition-02.png) · [调度](review/ui-battle-deploy.png) · [交战](review/ui-battle-live.png)

### 在同一工作空间复验

运行器使用本机 Dora SSR 和 R6 独立游戏标识。父目录 R5 至 R1、YC-012A、YC-AUDIO-001A、工程立绘目录为读取依赖；Dora 安装路径见 [run.ps1](run.ps1)。所有测试输出写入本版 evidence 的唯一运行目录。

- `campaignTest`、`continueTest` 分两个进程验证完整章节及读档。`checks` 验证九个路边事件，`rulesAudit` 验证行军、命令、回溯与场景释放，`settingsAudit` 验证三路音量与分辨率恢复。
- `typeHD`、`typeFHD`、`typeQHD` 检验实际按钮矩形、绘制外框和字形布局，同时采集暂停、声明等原帧。`reviewHD`、`reviewFHD`、`reviewQHD` 实测镜头、对白、跨日和真实近战命中。
- `combatAudit` 在 FHD 采样第三日第三波低、高机位。`reviewFilm` 录制原速原生帧及同 PID 音轨。采集与性能测试分别运行。
- 进入 R6 目录，执行 `python encode_review.py reviewFilm r6-polish-showcase` 输出 MP4。执行 `python inventory.py verify` 核对 R1–R5，`python release.py` 导出并验证 PNG、视口和性能表，`python release.py hash` 重建交付 SHA-256 清单。
