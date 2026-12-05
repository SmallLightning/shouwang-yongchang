# 3D-WPN-005／006 · 满囊换用现有箭模型试景

2026-12-03，Dora SSR 1.10.2.17 Windows OpenGL，项目候选模型。沿用 [3D-WPN-005 的单件装囊试景](../../3D-WPN-005_v01/REPORT.md) 的比例，将五个原有视觉占位依次换成 3D-WPN-005 同版 GLB。候选位置来自 3D-WPN-006 方块源中五个 `tail visual peg` 的中心与原高低关系。比例、位置和旋转都属于数字资源试景。

[B 包任务卡](../../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-wpn-006)要求空满对照及视图检查。同版箭囊先渲染原五尾占位，再在派生副本隐藏占位网格，保留囊体及背带。分别拍空、五件、三件的高位对照。三件对照只是保留原第 1、2、3 位置，方便辨认五件时的遮挡。

| 检查 | 结果 |
| --- | --- |
| 数字模型交叠 | 五件同放时，第 2 与 4 位以及第 3 与 5 位有方块体积重叠。第 2／4 为 9 对方块，第 3／5 为 18 对。 |
| 囊体留空 | 现有五件与独立囊体的 35 个方块无体积重叠。数值检查覆盖囊体，背带与实际佩戴动作另验。 |
| 同机位外观 | 原占位可分辨五个短尾。五件完整模型的尾羽轮廓更密，有相邻遮叠。三件对照的尾羽间距较清楚。 |

当前候选的五尾占位可用于原满囊示意。若正式版需要五件独立模型同囊，应先确认获批源与展示口径，再修订尾部替换方案。正式挂点、抽取动作和编队视距按游戏线复验。

- [空囊](EMPTY_TOP.png) · [原占位俯视](ORIGINAL_TOP.png) · [五件俯视](FIVE_TOP.png) · [三件对照](THREE_TOP.png)
- [原占位斜侧](ORIGINAL_SIDE.png) · [五件斜侧](FIVE_SIDE.png)
- [方块检查](FIT.json) · [运行记录和校验值](RUNTIME.json) · [试景脚本](quiver-full.lua) · [派生与检查脚本](quiver-full.py) · [运行日志](engine.txt)

复跑使用 [B 包的独立试景副本](../../../../tasks/TEAM-ASSET-001/B/dora-preview-v01/REPORT.md#试景环境)，在 `SmokeAssets/quiver-full-v01` 放置 [空囊派生 GLB](quiver-empty.glb)、[试景布置](slots.lua) 和两份原始 GLB。将 [箭模型](../../3D-WPN-005_v01/3D-WPN-005_arrow_DRAFT_v01.glb) 命名为 `arrow.glb`，将 [原箭囊](../3D-WPN-006_quiver_DRAFT_v01.glb) 命名为 `quiver-original.glb`，再以本页 Lua 启动。数值脚本接收仓库目录和一个已有的空输出目录。

[五件间距修整的后续试景 v02](../full-quiver-check-v02/REPORT.md)保留本页原布置作对照。
