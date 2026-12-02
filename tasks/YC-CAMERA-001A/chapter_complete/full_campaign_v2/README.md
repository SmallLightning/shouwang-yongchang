# 《守望·永昌》全篇 V2 试玩

在 Windows PowerShell 粘贴以下命令打开封面。首次进入选「开始新章」，直接试家园可选「章节选择 → 通关后自由家园」。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$env:APPDATA\IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\chapter_complete\full_campaign_v2\run.ps1" campaign
```

末尾参数可换为 `chapter1`、`chapter2`、`chapter3`、`chapter4`、`epilogue`、`homestead` 或 `battle`。F10 退出。游戏依赖同一 Dora 工作空间中的全篇 V1、R8 及其只读前置资源和本机 Dora SSR。启动器只管理自己创建的进程。如已有试玩窗口，请先正常退出。

## 探索与战斗

- WASD 以镜头方向移动，右键拖动观察，滚轮缩放。Shift 点按闪步，按住接疾跑，空格跳跃。F/E 与附近对象互动。朱砂标记指向主线或舆图选定目标，蜜木标记提示 25H 内可做的筹备。H 是游戏逻辑尺。
- M/Tab 在战前或波间收放战略图。1–4 选队，点防区或 G 提请调动。核对人数、地点和 ETA，点「确认调动」才扣令。Esc 取消。Enter 开波。V 切换总览与主角视角，Home 飞回主角。交战中点右侧防区压力条可飞镜查看。
- 主角参战时，J 或点左键连击，K 格挡。前三式轻击，第四式重击。Shift 在即将命中的近战或飞行箭矢前闪步，触发玉青慢动作，随后两秒内的下一击双倍伤害。Y 使用原有本波回溯。
- 第三、四章可从主门内侧石阶登墙。梯子架起后，靠近梯顶按 F 推倒。水岸可观察敌船靠岸和乘员下船。校场木桩在王德常设训练点附近，扩一名士兵消耗 1 AP、1 粮，每队最多额外训练八人。章节基础编制依次为每队 6、8、10、12 人。

## 自由家园

全篇通关后在纪事卡点「翻阅致谢」，字幕结束进入家园。第四章胜利后的自由探索中也能使用别墅和两间街铺。

- 院门在别墅正面。靠近菜畦按 F，选种、浇水，约 22 秒游戏时间后可采收。种子和食材按品类记账，收获可在行囊查看。
- 从院门往东北回到街市，先到家私铺，再向东走到小馆。小馆的灶台与桌席在门前，靠近按 F 看熟客点菜。鱼丸还要鲜鱼，麦饼还要面粉；家私百货铺出售这些辅料、三种种子及十款家具。按客人所点的菜烹制才结账。
- 院内按 U 或用互动条打开装修。切换家具与格位、旋转九十度，确认放置；选择已有家具的格位可收回。八个室内格和八个庭院格均可保存。
- 院角青石碑可重温四章、宁村来客演出或开启守城挑战。重温中按 F8 返回家园，选章重温在该章结束时自动返回。家园哨报可先搁置，选择「交由乡兵自行击退」后约六秒收到捷报，期间可继续耕作、用餐和装修。
- 全篇使用 `campaign-v2-player.sav`。从封面直接试家园时，已有通关家园会继续读取；单独体验使用 `homestead-preview.sav`。青石碑重温使用 `memory-replay.sav`。故事检查点保留在战前与战后确认处，种植、购买、烹制和摆放在操作成功时写盘。

## 复验

同一启动命令可选 `v2Test`、`v2Pointer`、`v2Motion`、`worldChecks`、`v2Extra`、`v2HomeLoad`、`journey`、`reload`、`entrySmoke`、`v2HD`、`v2FHD`、`v2QHD`、`v2Film`、`siegeBench`。先运行 v2Test 再运行 v2HomeLoad，先运行 journey 再运行 reload。各测试使用专用存档。城外天梯另有 v2SiegeHD、v2SiegeFHD、v2SiegeQHD 三种取景。原始 TGA、日志和 WASAPI 音频见 evidence，连续录制的编号 TGA 以各轮 native-frames.zip 无损归档，逐帧校验值见同目录 native-frames.sha256。审阅用 PNG 与 MP4 见 review。运行和证据范围详见 REPORT.md。
