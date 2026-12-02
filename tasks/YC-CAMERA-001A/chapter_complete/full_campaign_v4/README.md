# 《守望·永昌》全游戏 V4 试玩

在 Windows PowerShell 中运行以下命令进入封面。启动器使用本机已有的 Dora SSR、字体与前序章节资源。保留本目录在原项目中的相对位置。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$env:APPDATA\IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\chapter_complete\full_campaign_v4\run.ps1" campaign
```

把末尾参数换成 `chapter1`、`chapter2`、`chapter3`、`chapter4`、`epilogue`、`homestead` 或 `battle` 可以直接试玩相应入口。封面的继续选项读取本目录的 `campaign-v4-player.sav`。战场演练使用本目录的 `battle-practice.sav`。F10 退出。启动器若提示有试玩窗口正在运行，请从该窗口退出再启动。

## 观察特效

| 场景 | 操作与反馈 |
| --- | --- |
| 防区交战 | V 切到主角，使用 WASD 移动，连续按 J。在第四式攻击窗口出现剑弧与火星。 |
| 极限闪避与残时玉 | 在来袭攻击前按左 Shift 闪步，或在本波允许回溯时按 Y。玉青光环标记触发位置。 |
| 城防号令 | 用四式重击、极限闪避或推梯积攒战意。充满后按 Q，观察角色身边的金红环和火箭命中点。 |
| 城墙器械 | 在布阵时备好火油，交战中选对应防区释放守具。 |
| 决战末波 | 友军接敌后，用主角重击破开赤帜头目的架势，检查头目身上的金白闪光。 |
| 自由家园 | 到永昌小馆配料，在黄金火候区确认出锅。星火从灶面升起，摆盘结账时发放珍品收入。 |

## 复验

在本目录中用 Windows PowerShell 调用 `run.ps1`。模式 `v4FHD`、`v4QHD` 测六套特效、实战和家园，`v4Film` 录制原生帧和当前 Dora 进程的音轨，`v4Perf` 测第四章终战第三波。QHD 验收采用本机 QHD 显示器全屏。先运行 `journey` 再运行 `reload` 复测跨进程存档，`entrySmoke` 检查八个公开入口。自动化使用验收存档。

`effects/` 包含可编辑的 1.80.8 工程、原始 XML、透明纹理与实际供 Dora 加载的六份二进制。`make_effects.py` 和 `export_compat.py` 的导出顺序见 EFFEKSEER_VFX_REPORT.md。日常试玩使用已导出资源。