# 施工期贴墙木架 · 本地验收

施工一期和二期的墙体包共带两组重复的旧木架几何。二期砌墙抬高后，木架的踏板和立柱被墙面切断。两期现用独立落地作业架，沿墙内侧摆放，最小净距 0.283 H。新木架宽 2.10 H、深 0.96 H、高 0.854 H，含两组斜腿、四块石垫、六块踏板和横撑，与墙顶通行面和地面绕行口独立。

## 制作来源

四向参考由图像生成工具绘制，结合实测墙线调整踏板和支撑。Blockbench 5.2.2 白模含 35 个可编辑构件。Blender 源含 194,688 面高模和 740 三角面低模。UV 有效占用 35.82%，核验无重叠，法线命中全部 71,452 个岛内像素。运行模型和独立碰撞采用同一摆放表。

- [四向参考](references/wall-work-platform.png) · [参考提示词](references/REFERENCE_PROMPT.md)
- [Blockbench 四向白模](Blockbench-%E6%9C%A8%E6%9E%B6%E7%99%BD%E6%A8%A1%E5%9B%9B%E5%90%91.jpg) · [BBMODEL](work/wall-work-platform/white.bbmodel) · [Blender 源](work/wall-work-platform/wall-work-platform.blend)
- [UV](work/wall-work-platform/UV.png) · [烘焙数据](work/wall-work-platform/bake.json) · [运行 GLB](../../../chapter_complete/full_campaign_v6/scene_new/props_r04/wall-work-platform.glb)

## Dora 静音验收

- 安装版一期 9 处、二期 12 处通过角色碰撞、相机射线和侧向绕行检查。两期的墙顶可走，成堡后撤除临时木架。地图人物坐标沿用当前配置。
- 固定机位前后各取 128 帧，三个阶段的 P95 均为 16.67 ms。施工一期中位绘制次数从 18 到 19，三角面由 103,721 降到 102,429。二期绘制次数均为 22，三角面由 109,497 降到 105,953。成堡阶段绘制次数和面数一致。
- 既有场景关系 31 项通过。本地独立存档跑完序章到尾声，共 32 个剧情节点、18 波战斗，并回到结局后的家宅。

[实机同机位对照](Dora-%E6%96%BD%E5%B7%A5%E6%9C%A8%E6%9E%B6%E5%90%8C%E6%9C%BA%E4%BD%8D%E5%89%8D%E5%90%8E.jpg) · [碰撞](installed/checks.tsv) · [通行](installed/walks.tsv) · [帧时](VERIFICATION.json) · [场景关系](regression/relationships.tsv) · 完整战役 · [两期旧几何](stage-geometry.json)


> 本轮索引收录正式对照和可独立审阅的数据。其余本地取样路径已略。
