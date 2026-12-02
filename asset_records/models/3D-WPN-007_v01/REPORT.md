# 3D-WPN-007 盾牌工作稿 v01

2026-12-02 · TEAM-ASSET-001-B。以[盾牌任务卡](../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-wpn-007)与[独立盾牌候选板](REFERENCE_DRAFT_v01.png)制作。参照板已送审，等待负责人回执，见 [Issue #2](https://github.com/SmallLightning/shouwang-yongchang/issues/2#issuecomment-7335457184)。

## 工作稿

圆阶轮廓、黑灰外边、暖灰褐色竖木板及浅色分阶中央凸起。背面保留两条竖向麻色背带，带身留空，横握柄有独立几何。本版按独立盾牌候选板制作。角色候选板采用暖浅边和横向双带，待负责人统一两张板的外观口径。

| 交付文件 | 内容 |
| --- | --- |
| [Blockbench 源文件](3D-WPN-007_shield_DRAFT_v01.bbmodel) | Generic，187 个方块，面板、边框、背带和握柄四个可编辑分组 |
| [GLB 草模](3D-WPN-007_shield_DRAFT_v01.glb) | 4 个网格，4,488 顶点，2,244 三角形 |
| [调色贴图](3D-WPN-007_palette_DRAFT_v01.png) | 128×128 PNG，GLB 内嵌相同图像 |
| [Blockbench 正面、侧面和背面](previews/3D-WPN-007_PREVIEW_DRAFT_v01.png) · [背带和握柄](previews/3D-WPN-007_REAR_DRAFT_v01.png) | 同版编辑器截图 |
| [Dora 正面](previews/DORA_FRONT.png) · [背面](previews/DORA_REAR.png) · [侧面](previews/DORA_PROFILE.png) | Dora SSR 1.10.2.17 独立试景实际加载，三帧 1080×720 |

Blockbench 源文件以 +Y 向上，底边 Y=0，展示正面为 −Z。Dora 试景套用同批草模 16/33.585 缩放及 180° 转向，引擎报告宽 0.3787405、高 0.3814203、厚 0.0928986、底边 Y≈0，读取 4 个材质入口。试景记录只用于验证静态加载和外观。正式尺寸、碰撞、运行朝向、手握点以及佩挂点继续保留 TBD，刀盾兵持握联调随后使用游戏线确认值。

[独立试景脚本](previews/dora-shield.lua)与[文件和试景 SHA-256](SHA256.txt)可复核。参照图生成链见 [REFERENCE_PROMPT.md](REFERENCE_PROMPT.md)，成品授权按项目登记随审图确认。
## 独立复核

工作稿通过。复核了黑灰圆阶边、中央凸起、竖背带留空和横握柄，确认四组 GLB 的内嵌贴图与源 PNG 一致，哈希列表全部相符。正式审图可一并比较左右中腰外凸和背侧补光效果。
