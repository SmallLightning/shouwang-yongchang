# 3D-WPN-005 箭外观代理工作稿 v01

2026-12-02 · TEAM-ASSET-001-B。按[任务卡](../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-wpn-005)、[独立候选板](REFERENCE_DRAFT_v01.png)和[顶部补图](REFERENCE_DETAIL_TOP_DRAFT_v01.png)制作。参照图团队审批见 [Issue #2](https://github.com/SmallLightning/shouwang-yongchang/issues/2#issuecomment-7335457184)。

棕色直杆、灰白方阶尾羽、铁灰钝头外观分别成组。尾羽有实体厚度。编辑时钝头朝 −Y、尾羽朝 +Y，中心轴沿 Y，底边 Y=0。正式运行比例、朝向、路径、碰撞及握点为 TBD。

| 交付 | 检查 |
| --- | --- |
| [Blockbench 源文件](3D-WPN-005_arrow_DRAFT_v01.bbmodel) | Generic，23 个方块，3 个分组。原生验证 0 错误、0 警告 |
| [GLB 工作稿](3D-WPN-005_arrow_DRAFT_v01.glb) | 3 个静态网格，552 顶点，276 三角形，1 张内嵌 PNG |
| [128×128 调色贴图](3D-WPN-005_palette_DRAFT_v01.png) · [Blockbench 四视图](previews/BLOCKBENCH.png) | 正面、东侧、俯顶、斜俯 |
| [Dora 独立外观](previews/DORA_ARROW.png) · [单件装囊](previews/DORA_QUIVER_FIT.png) · [装囊俯视](previews/DORA_QUIVER_TOP.png) | Dora SSR 1.10.2.17 读取草模，独立展示与装囊各有实际截图 |

装囊在 3D-WPN-006 工作稿副本中隐藏五件原占位箭尾，使用一件本版代理，试景对照缩放为 0.28。两帧可见尾羽、囊口和囊内杆身，钝头在囊内。正式手持、队列镜头下的可读性与满囊排列留到接口确定后核对。

[试景脚本](previews/dora-arrow.lua) · [文件 SHA-256](SHA256.txt) · [参照图生成链](REFERENCE_PROMPT.md)。成品授权随团队审批登记。


## 独立复核

工作稿通过。尾羽由 12 个有厚度的方块组成，GLB 有独立尾羽网格。归档哈希和实际运行副本相符，单件静态装囊两帧未见明显穿出。复跑时将本页所附脚本置入临时试景入口。

[满囊换用试景](../3D-WPN-006_v01/full-quiver-check-v01/REPORT.md)补查了五件独立候选模型。原五个占位不适合直接逐一替换，两对相邻尾羽发生体积交叠。
