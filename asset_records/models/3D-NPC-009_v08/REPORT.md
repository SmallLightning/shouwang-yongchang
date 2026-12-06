# 3D-NPC-009 v08 · 成年男性母体

TEAM-ASSET-001-A，P0，Issue #1。柯（Octidote）负责，泠朔复核，浮风最终验收。当前状态为**待复核**。

v08 是本次 GitHub 交付版本，沿用已确认的 v07 外观与模块。成品 BBMODEL 与 GLB 均来自累计加入上下楼的同一最终版本，内部模型名保留 v07_StairDownR01 以对应原实测文件。

![Blockbench 成品正面、侧面、背面和斜俯预览](PREVIEW.png)

## 交付内容

- [可编辑 BBMODEL](3D-NPC-009_v08.bbmodel) · [同版 GLB](3D-NPC-009_v08.glb) · [外置图集](atlas.png) · [装配覆盖记录](packing.json) · [SHA-256](SHA256SUMS.txt)
- 六个独立槽位。npc009_body@4、npc009_head@4、npc009_hair@2、npc009_outfit@2、npc009_shoes@2、npc009_belt@2。各版本目录内均有 model.bbmodel、albedo.png、module.json。覆盖 12 个登记基础区，保留外露颈、前臂、掌及拇指。 [模块目录](modules/)
- [角色设计卡](ROLE_DESIGN_CARD.md) · [同尺度总览](REFERENCE_MAIN.png) · [头脸](REFERENCE_DETAIL_HEAD_FACE.png) · [束发](REFERENCE_DETAIL_HEAD_HAIR.png) · [布衣](REFERENCE_DETAIL_CLOTH_CAPE.png) · [配饰与鞋](REFERENCE_DETAIL_ACCESSORIES.png) · [提示词](REFERENCE_PROMPT.md) · [授权与来源](PROVENANCE.md)
- [最终源的右侧与顶肩](evidence/TOP_AND_RIGHT.png) · [局部](DETAIL.png) · [小尺度](SMALL_SCALE.png) · [抬臂](evidence/RAISE_HAND.png) · [屈膝](evidence/BEND_KNEE.png) · [走姿](evidence/WALK.png)

## 模块、动作与验收

使用 modeling-list 基线 ff9f24448f8e667666e39ee1445dc80d47713c8c 的 R1 工具逐个 lint、显式选版 build。Blockbench 5.2.2 重开本版无错误、无警告。225 个方块、各面像素、附着骨、27 骨轴及 19 个体模块基础区 UUID 均对照确认。GLB 为单网格、单 primitive、单材质，5,400 顶点、2,700 三角面和 256×128 内嵌 PNG 图集。

GLB 收录 13 段片段。中立待机、走路、单次 Talk 点头、抬臂、屈膝、深屈和转头等动作在成品源中可编辑。Dora 独立试景验证了平地前进、启停、行进右转 90°、指定四级楼梯的上行与下行。视频在每项动作完成后使用对应候选拍摄。后续版本逐项比对了既有动作、几何和图集。下楼视频所载 GLB 与本目录的文件哈希相同。

| 实机录像 | 核对点 |
| --- | --- |
| [站姿、待机、行走、点头](evidence/DORA_IDLE_WALK_TALK.png) | 接地、待机循环、Talk 单次结束 |
| [平地实际向前](evidence/FOOT_CONTACT.json) | 步幅与位移、脚跟至脚尖承重过渡 |
| [起步到停稳](evidence/start_stop_runtime.json) | 起步位移、接入直行、收脚停稳 |
| [走着右转 90° 后停稳](evidence/right_turn_runtime.json) | 弧线与朝向、四步转弯 |
| [上四级台阶](evidence/stair_up_runtime.json) | 越过前沿、平台 Y=0.36H 停稳 |
| [同梯下楼](evidence/stair_down_runtime.json) | 前掌逐级承重、地面 Y=0 停稳 |

上下楼用同一组每级高 0.09H、深 0.28H 的试景梯级。逐帧鞋与楼梯取样支持活动路径复核。运行层需按 [动作位移资料](motion/) 同步推进逻辑根节点，JSON 记录名义时间、局部位移、转向或播放倍率。统一身高为 1H 时，平地走路速度为 0.48276H/s。重跑装配只生成上游默认动作。保留本目录 BBMODEL 中已审的片段，再用 R1 导出以复现完整版本。

## 运行接口和待确认项

- 脚底原点，源 +Y 向上、正面 −Z。Dora 独立试景以等比缩放约 0.477327 将该 GLB 归一到 1H，视觉子节点绕 Y 转 180° 对齐运行 +Z。
- 归一后成品宽、高、深约为 0.34666 × 1.00000 × 0.22166H。keeper、scout 占位登记分别使用 0.48 × 1.00 × 0.19H。左右端点各差约 0.06667H，后端差约 0.03984H，均超出 0.012H 端点阈值。 [Dora 同尺度占位对照](evidence/SLOT_COMPARISON.png)
- keeper 与 scout 的专属外观、正式视觉绑定、地图站位与触发由游戏线、浮风、泠朔和柯分别确认。正式碰撞、挂点与运行路径为 TBD。先保留各自逻辑锚点，再登记经复核的视觉子节点与尺寸。 [YC-012A 冻结接口](../../../tasks/TEAM-ASSET-001/YC012A_CONTRACT_REVIEW.md#3d-npc-009)
- 未验项包括正式地图、动态识别其他楼梯尺寸、左转与不同转角、任意相位急停、碰撞与实际触发。此 PR 的范围为成年男性母体，其他角色草图与变体仍作为独立工作。
