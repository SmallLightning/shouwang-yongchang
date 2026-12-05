# 3D-WPN-006 箭囊 v06 连续斜口与内衬试作

2026-12-05 · TEAM-ASSET-001-B。依据箭囊任务和独立候选板，在 v05 配装基础上重做囊体口沿和外壳。原来的台阶口已有高低差，本轮保留这个方向及高低值，把袋口连成削角的一圈。沿用暗皮褐和暖褐原图集。五个箭槽、原麻带和 v05 角色其余几何保持。**袋口和内衬通过本轮局部复验。整套佩戴仍未达到「完全符合」。** [独立候选板](../../REFERENCE_DRAFT_v02.png) · [Dora 对照](QUIVER_PROFILE_COMPARE.png)

## 箭囊本体

| 核对项 | 证据 |
| --- | --- |
| 连续斜口与削角 | 实际由 Blockbench 原生导出的独立 GLB 中，16 个口沿顶点符合约 8.13° 的斜面，四角保留小削角。侧视可看高低差，空囊斜俯可看连续一圈。 [旧侧面](frames/OBJECT_SIDE_OLD.png) · [新侧面](frames/OBJECT_SIDE_NEW.png) · [新空囊](frames/OPEN_NEW.png) |
| 真实内腔和囊底 | 由口部向下的三条测试射线均落到内底面，底面位于原轴 Y 0.64 BB。囊口到内底的最小垂直深度约 9.33 BB。空囊实拍无盖，保留内壁和封闭的囊底。 [高俯空囊](frames/TOP_EMPTY_NEW.png) · [空囊几何及检测点](NATIVE_PROFILE_RESULTS.json) |
| 左内壁遮带 | 初版高俯露出浅麻固定带，最终用同材质内衬盖住。固定带本身几何原样保留。对上部 68 个固定带三角面按重心坐标采样，在同时穿过两侧腔壁的 1,304 个样点中，初版判定在腔内的点有 103 个，最终为 0。 [同机位内衬对照](LINER_COMPARE.png) · [采样数据](LINER_PROBE.json) |
| 独立五箭 | 五个箭槽均保留，并与新囊壳无严格横穿。空囊试件仅移除五个箭槽节点。囊体、内壁、原固定带及二进制网格数据保持。 [满囊](frames/FULL_NEW.png) · [空囊](frames/OPEN_NEW.png) · [部件与接合对照](PROFILE.json) |

Blockbench 原生打开了独立箭囊与弓箭手装配两份源。新囊体是一个闭合的壳网格，178 个相连顶点和 352 个三角面。这里的闭合指壳体有内外壁和封底，顶端的环形口沿保留开口。独立源含囊体、原固定带及五个箭槽。 [独立 BBMODEL](3D-WPN-006_v06_EDITABLE.bbmodel) · [独立原生 GLB](3D-WPN-006_v06_NATIVE.glb) · [原生编辑器画面](BLOCKBENCH_STANDALONE.png)

## 佩戴复验

最终原生配装的七段动作各复查 481 个时点。囊壳与受测角色、v05 连续麻带、腰端布套、五箭及适用姿态的 C4 弓未检出严格横穿。该扫查排除原囊固定带节点。固定带与新旧囊壳的接合另按局部几何比较，底、中段和口部的严格横穿对为 29、21、36，对照旧版的 43、33、39。现有带和囊壳固定的正式接口仍待确认。 [精确配装相位](MOTION_NATIVE.json) · [静态接合对照](PROFILE.json)

Dora 1.10.2.17 保存 21 张原始画面，覆盖独立正、侧、背、顶、空满，以及角色的待机、步行、屈臂、转头。人物配装保留原先左肩附近的袋口和右腰方向。候选板的背面挂带更宽，袋身皮革层次与浅麻色也仍有差距。团队尚需验收正式挂点及整体外观。 [人物 v06 正面](frames/ACTOR_FRONT_NEW.png) · [背负](frames/ACTOR_REAR_NEW.png) · [屈臂](frames/CROSS_NEW.png) · [转头](frames/TURN_NEW.png) · [完整装配 BBMODEL](3D-SOL-001_v06_QUIVER_EDITABLE.bbmodel) · [完整装配原生 GLB](3D-SOL-001_v06_QUIVER_NATIVE.glb)

## 复现

在 D 盘用 `build-shell.py <仓库> <含有上轮 bow.glb 的 v03 试景目录> <输出目录>` 生成独立壳。运行 `make-editable.py <仓库> <试景目录> <v05 BBMODEL> <新壳 GLB> <输出目录>` 得到两份可编辑源，并按 `export-rigid.js` 导出二进制分件 GLB。用 `prune-nodes.py` 构造空囊和去弓试件。在隔离 Dora 的 `SmokeAssets/yongchang-v06-beveled-quiver-final` 运行 `quiver-probe.lua`，留存原始截图和日志。用 `check-v06.py` 复查配装、内腔与截屏。早期露带对照及其空囊 GLB 保存在本目录，供 `check-liner.py` 复算。
