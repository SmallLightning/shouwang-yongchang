# Dora 单角色实例的实时挂具试装

2026-12-05 · TEAM-ASSET-001-B。延续 [Blockbench 原生分件导出](../REPORT.md)，在隔离 Dora 1.10.2.17 使用同一个角色实例播放动作。囊体、弓和五个箭槽各自作为可见部件存在，箭囊的空满由这些对象的可见状态控制。**本地随动和独立箭槽状态通过本轮筛查。正式挂点编号、游戏接线、抽箭动画和整体外观仍待验收。**

## 实现和确切输入

从上轮原生分件 GLB 保留含跨胸带的 111 个角色绘制节点。把 HandL 下的 C4 弓、Chest 下的囊体与背囊原带，以及五个箭槽拆成七个常驻部件。GLB 原始数据、局部变换、贴图及材质原样保留。角色保留原七段动作。运行时读取角色实时的 `elapsed`，为两组部件更新各自的父节点位姿。候选位置取自上轮可编辑源的 HandL 和 Chest 层级，状态变化只改相应箭对象的可见性。 [运行模块](fixtures/live-rig.lua) · [GLB 来源及部件清单](fixtures/PARTS_PROVENANCE.json)

## 原机结果

| 核对项 | 结果 |
| --- | --- |
| 与原生整件的同姿对照 | Idle 的正面、后斜两机位，原生整件 GLB 与拆分后挂满的角色都是 0 个像素差。 [整件正面](frames/REF_FRONT.png) · [拆分正面](frames/LIVE_FRONT.png) · [整件后斜](frames/REF_REAR.png) · [拆分后斜](frames/LIVE_REAR.png) |
| 撤第 3 支、清空和恢复 | 同姿后斜移除第 3 支有 62 个像素变化。清空有 1,555 个像素变化，囊体仍可见。恢复五箭后 0 个像素差。 [五箭](frames/LIVE_REAR.png) · [四箭](frames/ONE_REAR.png) · [空囊](frames/EMPTY_REAR.png) · [恢复](frames/RESTORE_REAR.png) |
| 不停步切换 | 整段只调用一次 `play(Walk)`。拍摄请求在 0.183、0.400、0.617、0.833 秒发起，状态依次为五箭、四箭、空囊和五箭。回调时相位连续前进，期间没有暂停或重新播放。 [步行四箭](frames/WALK_ONE.png) · [步行空囊](frames/WALK_EMPTY.png) · [步行恢复](frames/WALK_RESTORE.png) |
| 整身转向并平移 | 满囊保持可见。试景在 `TurnHead` 播放中把角色根节点由 180° 连续转到 105°，并平移 0.16、0、−0.05 个试景单位。三次截图请求的根节点航向约为 162.8°、137.8°、105°。最后一张已到 105°并保持。屈臂和转头期间按既有检查口径隐藏弓。 [转向开始](frames/TURN_START.png) · [转向中段](frames/TURN_MID.png) · [最后转向](frames/TURN_END.png) · [屈臂](frames/CROSS_WORN.png) |

15 张原图回读了 90 个实际运行的挂具控制点。用原未拆分的原生 GLB 在日志请求相位独立重建相同点，覆盖实际角色根位移和转向，最大世界点距离约 0.0000000702 个试景单位。步行和转向的截图请求时间与回调时间分别保存。 [实际相位、控制点、像素对照](LIVE_RESULTS.json) · [Dora 完整日志](DORA_LIVE.txt) · [同姿、步行和转向实拍](LIVE_RIG_COMPARE.png)

独立复核检查了原始帧、同一个角色播放中的箭槽切换和运行状态边界。这个模块是已验证的本地替代挂具路径。上一轮项目使用的 Dora 动态挂接接口对该资产仍未通过探针验证。该试装也没有录入项目最终挂点编号、替代正式抽箭事件或完成腰侧和肩桥的外观批准。 [上一轮挂点探针](../DORA_ATTACHMENT_COMPARE.png)

## 复现

1. 在 D 盘运行 `split-live-rig.py <仓库> <原生分件 GLB> <试景目录>`，得到分件 GLB 与跟随轨道。也可以直接使用本次 `fixtures`。
2. 把 `fixtures` 数据放到 D 盘隔离 Dora 的 `SmokeAssets/yongchang-v03-live-bind`，运行 `live-probe.lua`。保留标准输出和原图。用 `check-live-rig.py <仓库> <试景目录> <原生分件 GLB> <记录目录>` 重做控制点与画面对照。
