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

1. 在 V6 源码目录运行 `python -B package_playtest.py` 生成试玩包。解压到可写的本地目录，保留启动器和 `playdata` 的相对位置。
2. 准备完整的 Windows Dora SSR 1.10.2.10。可在解压目录放入包含 `Dora.exe`、`Font` 与 `Script/Lib` 的 `DoraSSR` 目录，或把 `DORA_SSR_HOME` 指向已有引擎。引擎单独提供。
3. 在解压目录打开 Windows PowerShell，执行以下命令。试玩不需要 Python、Git、浏览器或联网。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run.ps1 -Mode campaign
```

工作空间的资源路径由 V6 的 RuntimePaths.json 维护，包含 YC-012A、现行立绘、音频和共享场景。分发包按同一顺序选择资源，并把当前角色绑定一并收录到 playdata。

## 操作

- **探索**　WASD 随镜头移动，移动鼠标自由环视，按住 Alt 呼出指针，松开回到跟拍，滚轮缩放，R 主动回正，Shift 闪步后按住疾跑，空格跳跃。F/E 与附近人物或道具交互，M 舆图、B 行囊、H 引路、Esc 暂停。
- **战场**　M/Tab 收展战略图，V 切换战术和主角视角。选营后用 Z / X / C 观察主路、侧翼或水岸，按 G 或右键目的地复核调令。总览右键拖动旋转。Home 查看自己，Enter 开波。交战中展开战略图进入 0.35 倍战术时间。
- **亲自参战**　左键或 J 连击，右键或 K 格挡（迎击瞬间可弹反），E 惊鸿破浪斩（5H 突进，6 秒冷却），R 回风落雁诀（周身 3.8H，10 秒冷却），Shift 闪步，空格跳跃，Q 满战意号令，Y 申请局部回溯。头目抬刀时留意地面红色扇区，极限闪避后可接第四式重斩破架。
- **支援连**　在军务编队页给同一营配属鼓手、医护、火油工兵。实际伤员出现后医护才施治，工兵在射程内投罐。
- **家园**　在庭院菜畦播种、浇水与收获。在家私铺购鲜鱼、面粉或江蟹，在小馆选菜、备料、控火、上菜。每种不同家具首次摆入庭院或室内计 3 点雅致，同类再摆计 1 点。达到 3 点、9 点分别解锁灯盏糕、江蟹生，9 点开放荷影宫灯。收回家具会改变当前雅致，已经解锁的食谱保留。在庭院交互列表或小馆的「观景」切换时辰。
- **存档**　暂停页可以选择五个槽位，首次试玩可用空槽。自动档 `campaign-v6-autosave.sav`、手动档 `campaign-v6-slot1.sav` 至 `campaign-v6-slot5.sav` 位于 V6 启动目录。战场演练和家园直入各有自己的试玩档。

## 本地回归

[近期场景、交互、性能和音频验收汇总](../../V6_REVIEW_20261206/REPORT.md)

运行 entrySmoke 检查试玩入口，运行 journey 后另起 Dora 进程运行 reload 检查回归存档。v6B2 可检查石拱桥和宗祠，v6Static 可检查合批视图。启动器在证据目录重新生成当前轮次的输出。


## r02 场景资产

运行时的场景替换沿用原有地图标识与碰撞。新增摆件及静态、战术场景使用 `scene_new`。主桥的可见网格与寻路轮廓分别由 `V6Scene` 和 `StoneArch` 管理。打包脚本根据 `V6RetiredModels.json` 排除退役 GLB，包括其他试景仍在使用的同名共享文件。

`static_sources.csv`、`rigid_sources.csv` 和旧的场景烘焙脚本保留为旧版构建记录。它们使用旧版的模型、图集或哈希。现行 r02 的场景编译源、批准的 101 件资产和资产到运行路径的接入索引随本地制作候选归档。正式接入与碰撞验收见 [场景重建 r03](SCENE_REBUILD_R03.md)。
