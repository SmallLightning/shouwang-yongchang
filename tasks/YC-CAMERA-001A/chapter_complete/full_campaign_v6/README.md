# 《守望·永昌》全战役 V6 试玩

Windows 版 Dora SSR 1.10.2.10。默认 1600×900，窗口保持 16:9。使用 Windows 自带的 Windows PowerShell 即可启动。

## 在项目工作空间试玩

```powershell
$game = Join-Path $env:APPDATA 'IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\chapter_complete\full_campaign_v6\run.ps1'
powershell.exe -NoProfile -ExecutionPolicy Bypass -File $game -Mode campaign
```

| `-Mode` 参数 | 入口 |
|---|---|
| `campaign` | 标题、新游戏、继续、章节选读 |
| `chapter1` 至 `chapter4` | 直接从相应章节开始 |
| `epilogue` | 现代回响 |
| `homestead` | 自由家园试玩 |
| `battle` | 战场演练 |

可追加 `-Width 1280`、`-Width 1600`、`-Width 1920` 或 `-Width 2560`。桌面有效面积不足时启动器会选择较小窗口。F10 退出。已打开其他 Dora 试玩时，启动器会提示先退出。

## 把试玩包带到另一台电脑

1. 解压 `distribution/YongChang-V6.zip` 到可写的本地目录，保留 `run.ps1` 和 `playdata` 的相对位置。
2. 准备完整的 Windows Dora SSR 1.10.2.10。可在解压目录放入包含 `Dora.exe`、`Font` 与 `Script/Lib` 的 `DoraSSR` 目录，或把 `DORA_SSR_HOME` 指向已有引擎。引擎单独提供。
3. 在解压目录打开 Windows PowerShell，执行以下命令。试玩不需要 Python、Git、浏览器或联网。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run.ps1 -Mode campaign
```

工作空间启动时从历史候选、YC-012A、项目立绘及 YC-AUDIO-001A 中读取公共资源。分发包将实际搜索顺序折叠成独立的 `playdata`。其中的 `asset-manifest.csv` 记录每份资源的原目录与哈希。开发者可在 V6 源码目录用 `python -B package_playtest.py` 重建分发包。

## 操作

- **探索**　WASD 随镜头移动，移动鼠标自由环视，按住 Alt 呼出指针，松开回到跟拍，滚轮缩放，R 主动回正，Shift 闪步后按住疾跑，空格跳跃。F/E 与附近人物或道具交互，M 舆图、B 行囊、H 引路、Esc 暂停。
- **战场**　M/Tab 收展战略图，V 切换战术和主角视角。选营后用 Z / X / C 观察主路、侧翼或水岸，按 G 或右键目的地复核调令。总览右键拖动旋转。Home 查看自己，Enter 开波。交战中展开战略图进入 0.35 倍战术时间。
- **亲自参战**　左键或 J 连击，右键或 K 格挡（迎击瞬间可弹反），E 惊鸿破浪斩（5H 突进，6 秒冷却），R 回风落雁诀（周身 3.8H，10 秒冷却），Shift 闪步，空格跳跃，Q 满战意号令，Y 申请局部回溯。头目抬刀时留意地面红色扇区，极限闪避后可接第四式重斩破架。
- **支援连**　在军务编队页给同一营配属鼓手、医护、火油工兵。实际伤员出现后医护才施治，工兵在射程内投罐。
- **家园**　在庭院菜畦播种、浇水与收获。在家私铺购鲜鱼、面粉或江蟹，在小馆选菜、备料、控火、上菜。每种不同家具首次摆入庭院或室内计 3 点雅致，同类再摆计 1 点。达到 3 点、9 点分别解锁灯盏糕、江蟹生，9 点开放荷影宫灯。收回家具会改变当前雅致，已经解锁的食谱保留。在庭院交互列表或小馆的「观景」切换时辰。
- **存档**　暂停页可以选择五个槽位，首次试玩可用空槽。自动档 `campaign-v6-autosave.sav`、手动档 `campaign-v6-slot1.sav` 至 `campaign-v6-slot5.sav` 位于 V6 启动目录。战场演练和家园直入各有自己的试玩档。

## 核验材料

`REPORT.md` 记录实际结果与限制。原生画面对照图和带乐宣传片位于 `review/`，FHD 逐帧样本位于 `evidence/`。宣传片采用实机帧与项目原声后期混音。

### 常驻静态合批版
所有试玩入口使用同一份静态场景。输入 `-Mode chapter4` 可直接检查守城视角。开发自检 `-Mode v6Static` 在独立测试存档中输出 QHD 原始节点与合批帧，并检查缩放穿过 56H 和 49H 两个边界。独立包需要已安装的 Dora SSR 1.10.2.10。

### V6 B2 · 石拱桥与宗祠

当前独立包为 `distribution/YongChang-V6.zip`，解压到空目录。用本机 Dora SSR 1.10.2.10，`-Mode campaign` 从头游玩，`-Mode chapter2` 从第二章急报进入，`-Mode chapter3` 查看第三章宗祠。主角可在主石桥上用 Shift 疾跑、Space 起跳。从码头到老船家的引路已跟随他的新站位。开发验证可用 `-Mode v6B2`，证据保存到启动目录下的 `evidence`。

V2–V5 的专项验收入口在对应历史版本的启动器中提供。V6 的本地回归入口为 `entrySmoke`、`journey` 和 `reload`。先运行 `journey`，再另起进程运行 `reload` 读取回归存档。
