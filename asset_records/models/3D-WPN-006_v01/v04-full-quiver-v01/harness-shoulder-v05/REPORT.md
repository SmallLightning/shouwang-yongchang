# 弓箭手 v05 连续绕肩麻带

2026-12-05 · TEAM-ASSET-001-B。沿用 [v04 腰带布套](../harness-waist-v04/REPORT.md) 与满囊位置，把原来的前带、后带、两段硬直肩桥换成一条连续闭合的低模麻带。**本次肩顶贴合和动作筛查通过。整体外观仍未达到「完全符合」。** [候选稿、v04、连续带初版及最终实拍](SHOULDER_WRAP_SMOOTH_COMPARE.png)

## 做了什么

肩带在前胸沿原斜线向上，再沿衣片的前缘、顶部和背面转折。初版在肩前拐得较急，最终将横向走向分散到几段，侧近景和正面分别复核。两端仍沿用 v04 接入布套的位置。原麻带图集和逐面 UV 保留，新肩带在 Blockbench 的 Chest 下为一个网格，含 56 个相连顶点和 54 个四边面。原交领、腰端四布件、囊身以及五箭在原生 GLB 中保持位置和 UV。七段动作的原采样时间、输出值和插值逐项一致。 [可编辑工程](3D-SOL-001_v05_SHOULDER_EDITABLE.bbmodel) · [Blockbench 选中肩带实拍](BLOCKBENCH_SHOULDER.png) · [动作通道核对](ANIMATION_PARITY.json)

## 逐项复验

| 项目 | 核对结果 |
| --- | --- |
| 肩顶贴合 | 同相位侧近景看不到旧版那段外挑的硬桥。沿衣片顶部同一段取 21 点，量带体内表面的静止垂距，中位值由约 0.00718 降至 0.00219 源单位。v05 的该段读数为约 0.00077–0.00361。前后过渡处仍能看到低模折面。 [旧侧近景](frames/LEFT_OLD.png) · [新侧近景](frames/LEFT_NEW.png) · [新高俯](frames/TOP_NEW.png) |
| 正面斜带 | 最终版进一步收缓初版在肩前的急弯。初版和最终版的待机相位差约 0.64 毫秒，这组用于定性看片。v04 到最终版在同相位比较，前面有 797 个像素变化。浅色麻带与交领相邻处仍容易合读。 [v04](frames/FRONT_OLD.png) · [初版](frames/FRONT_INITIAL.png) · [v05](frames/FRONT_NEW.png) |
| 闭合形状与腰端 | 原生导出合并位置重复点后为 56 顶点、162 边、108 三角面，每条边由方向相反的两面共用。16 对宽相检测结果实际落在共同顶点或接边，未检出超出共同接边的正长度横穿。前后腰端四角都和 v04 原对应端点重合至 0.000002 源单位以内。 [拓扑、边界和回读](NATIVE_RESULTS.json) |
| 动作 | 七段各 481 个离散采样点，最终原生 GLB 的麻带与受测衣身、腰带、箭囊及适用姿态下的 C4 弓均未检出严格横穿。18 张原图中的 10 张最终版也按实际相位重算，未检出横穿。抬臂原动作为右臂抬起，左臂变化由步行和屈臂覆盖。 [抬臂](frames/RAISE_NEW.png) · [屈臂](frames/CROSS_NEW.png) · [密集相位](MOTION_EXACT.json) |

独立复核确认了肩前转折收窄、侧面硬桥改善、动画和贴图保留，以及闭合编辑网格。候选稿的织物层次、领袖形和箭囊轮廓仍有可见差距。肩部离衣间隙还有小量残留，离线取样不能覆盖连续布料贴合。正式游戏挂点和佩戴批准仍待。 [最终原生分件 GLB](3D-SOL-001_v05_SHOULDER_NATIVE.glb) · [Dora 原图与日志](DORA_SHOULDER.txt)

后续 v06 保留本轮肩带与挂具位置，补做箭囊连续斜口、削角和内衬。独立件与弓箭手完整装配均已原生导出和实拍。 [箭囊 v06 复验](../quiver-profile-v06/REPORT.md)

## 复现

在 D 盘用 `fit-shoulder-wrap.py <仓库> <v04 原生 GLB> <v03 独立肩带 GLB> <输出目录>` 生成独立绕肩网格。用 `make-editable.py <仓库> <v04 BBMODEL> <新肩带 GLB> <输出目录>` 生成可编辑工程，按 `export-rigid.js` 的参数用 Blockbench 5.2.2 导出原生分件 GLB。

用 `make-worn.py` 生成两版仅去弓的预览文件。将 v04、v05 各一份持弓和去弓试件及原地面放在 D 盘隔离 Dora 的 `SmokeAssets/yongchang-v05-shoulder-route-smooth`，运行 `shoulder-probe.lua`。保存日志和原图后运行 `check-native-wrap.py <仓库> <v04 原生 GLB> <Dora 试景目录> <本记录目录>`。
