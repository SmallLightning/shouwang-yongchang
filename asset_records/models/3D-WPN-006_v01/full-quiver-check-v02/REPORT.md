# 3D-WPN-005／006 · 五箭满囊试装 v02

2026-12-04 · TEAM-ASSET-001-B · 本地工作稿。沿用[箭囊任务](../../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-wpn-006)、[原箭模型](../../3D-WPN-005_v01/REPORT.md)及[原满囊试景](../full-quiver-check-v01/REPORT.md)。原方案在第 2／4 与第 3／5 槽间分别有 9、18 对方块发生体积相交。

保留五支箭、比例 0.28、原高低关系、囊体与背带。四个槽仅在源坐标 X/Z 平面微调，单槽最大平移 0.10 个 Blockbench 源单位。以 0.025 单位为格距，在最小可行搜索半径内选择总平方位移最小的解。几何回读中，五支箭之间、箭与囊体之间均无方块体积相交。最小间隙分别为 0.0378 和 0.0992 个源单位。

| 交付 | 文件 |
| --- | --- |
| 编辑与导出 | [五个独立槽的 Blockbench 源](quiver-full-spaced.bbmodel) · [打包装配 GLB](quiver-full-spaced.glb) · [编辑器俯视、斜视和侧视](BLOCKBENCH_FULL.png) |
| 试景 | [Dora 同机位前后对照](DORA_SPACING_COMPARISON.png) · [空囊](EMPTY_TOP.png) · [原五尾占位](ORIGINAL_TOP.png) · [新版俯视](SPACED_TOP.png) · [新版侧视](SPACED_SIDE.png) |
| 数据与复跑 | [布置和几何检查](FIT.json) · [运行记录](RUNTIME.json) · [引擎日志](engine.txt) · [坐标搜索脚本](find-quiver-spacing.py) · [Dora 脚本](quiver-spacing.lua) · [SHA-256](SHA256.txt) |

Blockbench 5.2.2 原生校验为 0 错误、0 警告。Dora 1.10.2.17 在同一机位分别加载五个独立节点和[打包 GLB](PACKED_TOP.png)，两张俯视图逐像素一致。工作稿覆盖静态满囊。正式箭槽、抽箭、弯臂、转身和编队视距仍待采用获批源验证。

复跑时在隔离 Dora 实例的 `SmokeAssets/quiver-full-v02/` 放入 [slots.lua](slots.lua)、本页打包装配并命名为 `quiver-packed.glb`、[旧试景空囊派生件](../full-quiver-check-v01/quiver-empty.glb)。再把原[箭](../../3D-WPN-005_v01/3D-WPN-005_arrow_DRAFT_v01.glb)和原[箭囊](../3D-WPN-006_quiver_DRAFT_v01.glb)分别命名为 `arrow.glb`、`quiver-original.glb`。最后运行试景 Lua。
