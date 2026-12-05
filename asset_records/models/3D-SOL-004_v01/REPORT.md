# 3D-SOL-004 小队队长 · 窄肩识别条工作稿 v01

2026-12-04 · TEAM-ASSET-001-B · P2。按[制作任务](../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-sol-004)和[局部候选参考](REFERENCE_PROMPT.md)制作独立软布件。深蓝灰布面、暖褐收边、浅麻缝线随肩面下落，两侧薄边与缝线可编辑。

| 交付 | 文件 |
| --- | --- |
| 可拆肩条 | [Blockbench 源](components/shoulder_strap.bbmodel) · [内嵌贴图 GLB](components/shoulder_strap.glb) |
| 试装 | [中性衣胚源](previews/neutral_fit.bbmodel) · [正面、斜视、俯视](previews/BLOCKBENCH_NEUTRAL_FIT.png) · [抽离肩条后的小缝条](previews/BLOCKBENCH_REAR_SEAM.png) |
| 独立检查 | [Blockbench 实拍](previews/BLOCKBENCH_STRAP.png) · [Dora 实拍](previews/DORA_SHOULDER.png) · [运行记录](previews/RUNTIME.json) · [SHA-256](SHA256.txt) |

Blockbench 5.2.2 原生校验 0 错误、0 警告。Dora 1.10.2.17 载入独立肩条并截图。试装选择中性衣胚的一侧演示贴合，正式所属兵种、佩戴侧、挂点、腰封和手势随队长完整角色审定。旗帜沿[项目军旗源](../3D-BAT-003_v01/REPORT.md)。

[复跑脚本](../3D-SOL-006_v01/previews/dora-cloth-parts.lua)是两件布配件的共用静态加载测试。将两个资产目录的三个 GLB 复制到隔离 Dora 实例的 `SmokeAssets/sol-cloth-parts-v01/` 后执行。
