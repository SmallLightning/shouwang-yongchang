# 北岸两院地面与通行复验

西院晒谷硬地和檐下采用同一套干土材质，收掉两层之间的直边。东院保留原石铺纹理，在入口与篱脚周围加磨耗、土边和石座接触痕，两片菜地用湿土、垄纹法线与粗糙度区分。植株与铺面之外的空间填充仍待另做。

四向材质参照 · 来源说明 · [Dora 五个同机位前后对照](Dora-%E5%8C%97%E5%B2%B8%E4%B8%A4%E9%99%A2%E5%90%8C%E6%9C%BA%E4%BD%8D%E5%AF%B9%E7%85%A7.jpg)

## 装配与实走

三个图集区覆盖 19 个现有地面三角形。保留原图集尺寸和两个绘制图元。复读验证地形位置、法线、切线、其余三角面 UV、全部道具网格和图集区以外纹素逐项相同。合批 GLB 增加约 0.54 MiB。

棚下进出、石铺入口、篱笆两端和北岸长巷五条路线通过，修前修后足底采样和路径记录逐项一致。阶段关系 31 项通过，主堡门及码头来回通过。自动战役从序章经过 32 个节点和 18 波战斗进入尾声后的家宅，正式自动存档校验一致。

[地面和合批核验](mesh-and-atlas-check.json) · [实走记录](installed/routes.tsv) · [地图关系](../quality-r113-folk-entry/regression/relationships.tsv) · [城门与码头](../quality-r13/access-installed/checks.tsv) · 战役流程

## Dora 1.10.2.7 本机静音帧时

每个机位每版取 72 帧。

| 机位 | 旧版 P95 | 新版 P95 |
| --- | ---: | ---: |
| 东院入口 | 16.67 ms | 16.67 ms |
| 东院篱脚 | 16.67 ms | 16.67 ms |
| 东院菜地 | 16.67 ms | 16.67 ms |
| 西院棚下 | 16.67 ms | 37.95 ms |
| 北岸总览 | 16.67 ms | 16.67 ms |


西院棚下固定机位首次安装采样记录 5 个超过 33.4 ms 的帧。复测时在同一进程和同一视图内交替显示修前与修后各 384 帧，P95 为 16.67 → 16.67 ms，超过 33.4 ms 的帧为 0 → 0。记录包含真实的运行波动。

[相同进程复测](paired/west-shed-alternating.tsv) · [帧时与存档校验](VERIFICATION.json) · [制作脚本](../../../chapter_complete/full_campaign_v6/authoring/map-r02/refinish_north_courtyards.py) · [现用 GLB](../../../chapter_complete/full_campaign_v6/scene_new/layout_r02/map-batch.glb)

> 本轮索引收录正式对照和可独立审阅的数据。其余本地取样路径已略。
