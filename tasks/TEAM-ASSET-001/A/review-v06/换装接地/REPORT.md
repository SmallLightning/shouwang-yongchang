# NPC-014 四套换装接地

| 样件 | 修前支撑鞋底 Y 范围 BB | 修后支撑鞋底 Y 范围 BB | 本地验收文件 |
|---|---:|---:|---|
| 农户 | +0.02210 至 +0.06701 | -0.00006 至 +0.00156 | [BBMODEL](../../../../../asset_records/models/3D-NPC-014_v02/variants/field/model.bbmodel) · [GLB](../../../../../asset_records/models/3D-NPC-014_v02/variants/field/character.glb) · [Blockbench](../../../../../asset_records/models/3D-NPC-014_v02/variants/field/Blockbench.png) |
| 商贩 | +0.00687 至 +0.07659 | -0.00021 至 +0.00197 | [BBMODEL](../../../../../asset_records/models/3D-NPC-014_v02/variants/merchant/model.bbmodel) · [GLB](../../../../../asset_records/models/3D-NPC-014_v02/variants/merchant/character.glb) · [Blockbench](../../../../../asset_records/models/3D-NPC-014_v02/variants/merchant/Blockbench.png) |
| 铁匠 | +0.01452 至 +0.08927 | -0.00054 至 +0.00124 | [BBMODEL](../../../../../asset_records/models/3D-NPC-014_v02/variants/smith/model.bbmodel) · [GLB](../../../../../asset_records/models/3D-NPC-014_v02/variants/smith/character.glb) · [Blockbench](../../../../../asset_records/models/3D-NPC-014_v02/variants/smith/Blockbench.png) |
| 议事长衣（对照） | -0.00806 至 +0.00919 | -0.00806 至 +0.00919 | [BBMODEL](../../../../../asset_records/models/3D-NPC-014_v02/variants/council/model.bbmodel) · [GLB](../../../../../asset_records/models/3D-NPC-014_v02/variants/council/character.glb) · [Blockbench](../../../../../asset_records/models/3D-NPC-014_v02/variants/council/Blockbench.png) |

历史报告的 +0.045 BB 是原 BBMODEL 的示例采样值。按交付 GLB 密集采样后，三份修前记录的范围更宽。校正加在 Walk 的 Root Y，步频、水平推进、两脚相对抬脚高度和原屈膝轨道均保留。Dora 试景中四套按同一速度前进，停下后播放原 BendKnee。

[走步和屈膝实拍](../实机对照/03_换装接地.mp4) · [走步抽帧](../实机对照/03_换装接地.png) · [鞋底采样](鞋底逐帧.csv) · [接地校验](接地校验.json)
