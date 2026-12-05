# 弓箭手 v04 腰端布套试装

2026-12-05 · TEAM-ASSET-001-B。沿用 v03 的交领、四段跨胸带和五箭满囊，把前后带端在人物右腰接到布质压片下。本轮是接缝和佩戴外观的隔离试作。**腰端接合与受测动作筛查通过。整套佩戴外观仍未达到「完全符合」。** [候选稿与 Dora 同姿对照](WAIST_POCKET_COMPARE.png)

## 固定件和编辑源

在腰带前后各加底折片和盖片，共四件，沿用原编织麻带材质，挂在 `Hips` 的新子组。底折片靠腰带表面，外缘与盖片内面相接。前后接合面分别约 0.000123、0.000159 个源模型平方单位。两对部件无正深度体积重叠，四个新件逐对检查没有严格的三角表面横穿。肩桥仍沿用 v03，侧面细缝待处理。 [接缝尺寸与逐件数据](MOTION_EXACT.json) · [Dora 独立试装部件](fixtures/waist-pockets.glb)

Blockbench 5.2.2 原生打开同版源，并逐一选中四件。原 111 个方块、原十件装备网格、五张内嵌贴图和七段动作保留。四件位置和 UV 回读与试装 GLB 一致。 [可编辑工程](3D-SOL-001_v04_WAIST_EDITABLE.bbmodel) · [Blockbench 实拍](BLOCKBENCH_WAIST.png) · [部件回读与图集](BLOCKBENCH_NATIVE.json)

从这份可编辑工程原生导出了同版分件 GLB，含 125 个网格和七段动作。在 Dora 对照整件与独立挂带的三组同相位定格。待机正面与 Walk 侧面各 0 个像素差，待机换位后斜只有 1 个像素的绿色通道差 1。 [原生 GLB](3D-SOL-001_v04_WAIST_NATIVE.glb) · [原生导出复验](BUNDLED_NATIVE_RESULTS.json) · [整件 GLB 的 Walk 定格原图](bundled-frames/WALK_NATIVE.png)

## 外观与动作证据

| 核对项 | 复验结果 |
| --- | --- |
| 正面固定端 | 同相位、同机位新增 521 个变化像素。浅布套让斜带末端压到原腰带上的关系更容易辨认。 [v03 正面](frames/FRONT_OLD.png) · [v04 正面](frames/FRONT_FIT.png) |
| 背面固定端 | 常规后斜视角被满囊遮挡，旧新画面逐像素一致。换到另一机位后可见背侧收口，满囊和暂去弓囊两组各变化 641 个像素。暂去弓囊用于检查布带路径。 [常规后斜](frames/REAR_FIT.png) · [满囊换位](frames/REAR_ALT_FIT.png) · [暂去弓囊](frames/OPEN_FIT.png) |
| 屈臂与腿部动作 | 检查序列覆盖原屈臂失败区间，同时补拍了屈膝和深屈。使用原生分件角色的精确几何与曲线复算最终布套 GLB，七段动作各 481 个时点，未检出布套与受测角色、麻带、满囊和适用姿态下 C4 弓的严格表面横穿。每侧 3,367 次取样中，带端四角都落在收口包络内。 [屈臂近景](frames/CROSS_FIT.png) · [屈膝](frames/KNEE_FIT.png) · [深屈](frames/DEEP_FIT.png) |
| 实机位置 | 两场 19 张原图、57 个 Hips 跟随控制点，以原生 GLB 同相位反算，最大世界距离误差约 0.0000000852 个试景单位。 [原机与像素核对](NATIVE_RESULTS.json) · [逐相位离线结果](MOTION_EXACT.json) |

独立复核核对了最终接缝的实际顶点、两场原片、机位遮挡以及可编辑源。现有证据覆盖局部接缝、机位可见性和受测离散动作。肩桥细缝、连续时间中的贴合、正式游戏挂点和获批图版的整体外观仍待验收。 [v03 佩戴对照](../harness-layers-v03/REPORT.md)

后续 v05 把分段硬肩桥改成一条连续绕肩带，保持本轮腰端的布套和斜带终点。肩顶距离、实拍与动作已另行复验。 [v05 绕肩证据](../harness-shoulder-v05/REPORT.md)

## 复现

在 D 盘以 v03 隔离试景为输入，运行 `fit-waist-pockets.py <仓库> <v03 试景目录> <输出目录>`。用 `make-editable.py <仓库> <v03 可编辑源> <新腰套 GLB> <v04 输出 BBMODEL>` 生成编辑源。在 Blockbench 打开并按 `export-rigid.js` 的参数导出二进制分件 GLB。

Dora 试景沿用 [上一轮实时配装文件](../harness-layers-v03/native-export-v01/live-bind-v01/REPORT.md)，加上 `fixtures/waist-pockets.glb` 和 `fixtures/pocket-track.lua`。分别把 `waist-probe.lua`、`rear-probe.lua`、`bundled-probe.lua` 放进 D 盘隔离宿主的对应试景入口，保存 PNG 与控制点日志，再运行目录下两份 `check-*.py` 复核。
