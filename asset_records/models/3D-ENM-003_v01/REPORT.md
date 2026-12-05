# 3D-ENM-003 精英敌人 · 建模工作稿 v01

2026-12-04 · TEAM-ASSET-001-B · P3。按[制作任务卡](../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-enm-003)、[角色档案](../../../docs/character_design/military.md#3d-enm-003)和[薄肩布及斜腰绳候选 v02](REFERENCE_DETAIL_CLOTH_DRAFT_v02.png)制作。本页记录本地制作和技术验证，团队审图与正式验收仍待回执。

## 造型和部件

- 成年精英采用更宽的肩梁、可见发顶的窄发巾、灰内领、深赭短衣和深腿布。与近战兵复用 R1 骨架，肩梁宽分别为 8.165、7.100 个 Blockbench 源单位，比[远程兵](../3D-ENM-002_v01/REPORT.md)的 6.816 宽约 20%。数值用于工作稿对照。
- 源项目以 −Z 为正面，+Y 为上，+X 为角色右侧。右肩短覆布由两个深赭薄折和一道折边组成，使用独立根节点与无蒙皮 GLB。左腰为斜腰绳高侧，左前短结是 Hips 下的独立可编辑组。袖口贴合，角色保持空手。
- [头脸](modules/enm003_head/1/module.json)、[发巾](modules/enm003_headband/1/module.json)、[衣装](modules/enm003_outfit/1/module.json)和[鞋](modules/enm003_shoes/1/module.json)均提供独立编辑源、贴图和模块契约。

## 验证与文件

| 检查 | 文件及结果 |
| --- | --- |
| Blockbench 5.2.2 | [角色源](assembly/model.bbmodel) 105 个方块，原生校验 0 错误／0 警告。四模块通过 R1 lint。 |
| 装配和导出 | [本体 GLB](assembly/character.glb) 27 骨、2,520 顶点、7 个已有 R1 动作和 1 个停顿候选，使用 [256×1024 图集](assembly/atlas.png)。[装配表](assembly/packing.json)与[哈希](SHA256.txt)随包。 |
| 肩布 | [独立编辑源](shoulder/right_shoulder_cloth.bbmodel) · [静态 GLB](shoulder/right_shoulder_cloth.glb) · [静态试装源](previews/shoulder_fit_rest.bbmodel)。静态试装保留两根节点。 |
| Blockbench 视图 | [正面、斜视、背面、俯视](previews/BLOCKBENCH_SHOULDER_FIT.png) · [双侧](previews/BLOCKBENCH_SIDES.png) · [远程兵同机位](previews/BLOCKBENCH_ENM002_COMPARISON.png) · [步行](previews/BLOCKBENCH_WALK.png) · [停顿](previews/BLOCKBENCH_STOP_COMPARISON.png) |
| Dora 1.10.2.17 | [待机正面](previews/DORA_FRONT.png) · [背面](previews/DORA_REAR.png) · [步行](previews/DORA_WALK.png) · [停顿对照](previews/DORA_STOP_COMPARISON.png) · [肩布静态试装](previews/DORA_FIT.png)。本体静态脚底 Y=0。[实测记录](previews/RUNTIME.json) · [复跑脚本](previews/dora-enm003.lua) |

独立复核确认肩布侧别、腰绳坡向、27 骨兼容与三兵种肩宽差异。按复核意见加深上折并加宽下折沿边，正背视角的第二折仍较克制。肩布运动间隙与正式挂点尚待审定。正式尺寸、碰撞和装备接入留待游戏线批准。

[全身及肩布外观预审](appearance-review-v01/REPORT.md)用候选参照与原 Blockbench、Dora 截图逐项对照。当前外观预审未通过，宽肩低稳轮廓、两层肩布和腰绳形态仍有明显差距。

## 停顿动作

新增 0.86 秒单次动作 Walk_Stop_DRAFT。首帧接原 Walk 的 0.50 秒姿态，收步后回到原 Idle 首帧站姿。导出回读确认已有 7 个动作、模型顶点、蒙皮权重和贴图沿用原版。收步阶段有轻微髋部下移补偿，脚底按导出 GLB 离散采样，最低约为 −0.00077 个源 GLB 单位，停稳时两脚底 Y=0。

Dora 录制收步、站稳与单次播放结束。停稳帧与播放结束帧逐像素一致。该动作是原地工作稿，实际移动减速和动作切换触发由游戏线确定。[动作与脚底回读](previews/STOP_VALIDATION.json) · [单次播放结束](previews/DORA_STOP_END.png) · [运行日志](previews/dora-enm003-stop.engine.txt)。

Dora 复跑使用隔离的测试实例。将本体 GLB、肩布 GLB 和 [ground.glb](previews/ground.glb) 放到资产目录的 `SmokeAssets/enm003-stop-v01/`，用复跑脚本作为实例入口。动作帧展示本体，最后一帧才在场景里加入静态肩布。
