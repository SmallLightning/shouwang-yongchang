# 第四章民俗回忆 · 备用龙灯与竹木托架

宴席后侧的旧仪仗陈设改为一节开口备用龙灯，置于两座竹木脚架的弧形承座上。布筒、竹箍、端部横撑、绑绳、承座和四个脚座分别可编辑。用暗红布面、枯金纹样和木纹区分材料。

沿用原道具 ID、资源路径、原点、朝向、比例和民俗回忆阶段。模型局部尺寸为 0.402 × 0.648 × 1.275 H，三个轴均在旧模型范围内。原位置的脚座实测接地，与演员动态碰撞半径的最小净距为 0.701 H。宾客站位数据逐字节一致。

## 建模交付

| 项目 | 结果 |
| --- | --- |
| 白模 | Blockbench 5.2.2 原生复开，56 个可编辑部件 |
| 高低模 | Blender 5.2.2 LTS，357,152 个高模多边形，1,664 个运行三角面 |
| UV | 768 × 768 图集，空间占用 36.09%，检出重叠 0 |
| 法线 | 160,704 个图集岛内像素全部命中，高低模源内嵌正式材质 |
| 运行 GLB | 一个绘制批次，2,572,356 → 858,792 字节，三角面 2,240 → 1,664 |

[四向参考与提示词](references/REFERENCE_PROMPT.md) · [参考 PNG](references/lantern-rack.png) · [Blockbench 四向实拍](Blockbench-%E5%A4%87%E7%94%A8%E9%BE%99%E7%81%AF%E5%9B%9B%E5%90%91%E7%99%BD%E6%A8%A1.jpg) · [白模源](work/festival-lantern-rack/white.bbmodel) · [高低模 Blender 源](work/festival-lantern-rack/festival-lantern-rack.blend) · [运行 GLB](../../../chapter_complete/full_campaign_v6/scene_new/73-festival-frame-color.glb)

## Dora 验收

Dora 1.10.2.7 私有桌面静音。450 帧巡游和列阵、239 帧宴席均完整播放，角色阻挡样本为 0。宴席实机帧时 P95 前后均为 16.667 ms，绘制调用中位数均为 68，三角面减少 576。巡游采样中两版各有 2 帧超过 33.4 ms，帧时数据仅代表本机本次试景。31 项场景关系通过。

[Dora 同机位对照](Dora-%E5%A4%87%E7%94%A8%E9%BE%99%E7%81%AF%E4%B8%8E%E6%89%98%E6%9E%B6%E5%90%8C%E6%9C%BA%E4%BD%8D.jpg) · [尺寸、净距与帧时](verification.json) · [场景关系](../quality-r141-wall-work-platforms/regression/relationships.tsv) · 文件校验


完整战役的 32 个剧情节点、18 波战斗和片尾后的家宅均通过，正式存档校验一致。自动战役

> 本轮索引收录正式对照和可独立审阅的数据。其余本地取样路径已略。
