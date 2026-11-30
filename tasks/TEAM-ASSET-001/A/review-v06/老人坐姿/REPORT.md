# 男女老人不持杖坐姿

两人使用同一规格的 7.0 BB 无靠背试景凳。SitDown 为 1.20 秒，SitIdle 为 1.60 秒，SitUp 为 1.25 秒。坐稳后双手在大腿附近，地面沿用 Y=0。

| 样件 | 可编辑源 | 实机导出 | Blockbench |
|---|---|---|---|
| 老人男 | [BBMODEL](../../../../../asset_records/models/3D-NPC-011_v03/variants/elder_man/model.bbmodel) | [GLB](../../../../../asset_records/models/3D-NPC-011_v03/variants/elder_man/character.glb) | [正侧坐稳](../../../../../asset_records/models/3D-NPC-011_v03/variants/elder_man/Blockbench_%E5%9D%90%E7%A8%B3.png) · [下坐](../../../../../asset_records/models/3D-NPC-011_v03/variants/elder_man/Blockbench_%E4%B8%8B%E5%9D%90.png) |
| 老人女 | [BBMODEL](../../../../../asset_records/models/3D-NPC-011_v03/variants/elder_woman/model.bbmodel) | [GLB](../../../../../asset_records/models/3D-NPC-011_v03/variants/elder_woman/character.glb) | [正侧坐稳](../../../../../asset_records/models/3D-NPC-011_v03/variants/elder_woman/Blockbench_%E5%9D%90%E7%A8%B3.png) · [下坐](../../../../../asset_records/models/3D-NPC-011_v03/variants/elder_woman/Blockbench_%E4%B8%8B%E5%9D%90.png) |

在实导 GLB 的 1,446 个时间样本中，左右鞋底最大高度偏差约 0.000109 BB，最大水平偏移约 0.000088 BB。座面支撑几何的最大相交约 0.0025 BB，位于裤腿与座面的接触处。正侧检查覆盖后摆、裤腿、手、凳面和双脚。

两版保留 27 根核心骨和既有动作缓冲，增加一根坐姿后摆辅骨。后摆在既有动作中仍随髋部，原 Walk 的鞋底采样一致。辅骨和凳子作为独立试景候选，正式装配兼容待技术复核。

[双人实拍](../实机对照/02_老人坐姿.mp4) · [坐稳定帧](../实机对照/02_老人坐姿.png) · [鞋底采样](实导GLB双脚采样.csv) · [座面和动作校验](坐姿校验.json) · [Blockbench 与 GLB 校验](BLOCKBENCH_QA.json)
