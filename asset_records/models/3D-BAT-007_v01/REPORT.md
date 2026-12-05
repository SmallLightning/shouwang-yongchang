# 3D-BAT-007 遗留装备复用与落地试摆

2026-12-03 · TEAM-ASSET-001-B · P2 工作稿证据。按[遗留装备任务卡](../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-bat-007)，从 [PR #14](https://github.com/SmallLightning/shouwang-yongchang/pull/14)的当前模型工作稿复用。装备源版本均为 v01 候选，获批版本留待审图。

| 试摆件 | 使用方式 | 试景底面中心 X、Y、Z |
| --- | --- | --- |
| [士兵刀](../3D-WPN-002_v01/REPORT.md) | 实际 GLB 的 `saber_blade` 和 `saber_grip`，独立显示 | `(-0.76, 0, 0)` |
| [刀鞘](../3D-WPN-002_v01/REPORT.md) | 同源 `saber_scabbard` 单独显示，重算试景底面中心 | `(-0.28, 0, 0)` |
| [箭外观代理](../3D-WPN-005_v01/REPORT.md) | 复用独立 GLB 及材质 | `(0.20, 0, 0)` |
| [盾牌](../3D-WPN-007_v01/REPORT.md) | 复用独立 GLB 及材质，正面朝上试摆 | `(0.68, 0, 0)` |

四件统一采用与 B 包既有 Dora 试景相同的模型缩放 16/33.585，绕源 X 轴转 90°，再按变换后的网格包围盒取底面中心，放到中性地面 Y=0。表中坐标只用于本次试摆。Dora SSR 1.10.2.17 返回四个包围盒底面 Y 均为 0；俯视和斜俯可辨刀、鞘、箭、盾的原轮廓，低侧视用于观察靠地关系。刀与鞘的临时输入只更换场景可见根节点，源模型、贴图和几何保持原版。

[俯视实拍](TOP.png) · [斜俯实拍](OBLIQUE.png) · [接地侧视](CONTACT.png) · [Dora 试景入口](preview.lua) · [输入版本、包围盒及 SHA-256](PLACEMENT_DRAFT_v01.json)。

正式源批准、场景坐标、碰撞、拾取或交互仍由项目组确认。此处接地证据限于静态包围盒与三张截图。损坏外观另由 [3D-ENG-006 任务卡](../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-eng-006)登记。

