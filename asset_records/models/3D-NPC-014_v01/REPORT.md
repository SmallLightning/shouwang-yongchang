# 3D-NPC-014 · 换装样件

农户、商贩、议事长衣、铁匠四套与各自 GLB。

r01 本地候选，整批待审。

[角色设计卡与参考分板](reference/ROLE_DESIGN_CARD.md) · [交审索引](../../../tasks/TEAM-ASSET-001/A/review-r02/REPORT.md)

| 样件 | 可编辑装配 | Blockbench 预览 | 运行导出 |
|---|---|---|---|
| 农户 | [BBMODEL](variants/field/model.bbmodel) | [四视](variants/field/STAND.png) · [斜俯](variants/field/HIGH_ANGLE.png) · [步行](variants/field/Walk.png) · [屈膝](variants/field/BendKnee.png) | [GLB](variants/field/character.glb) |
| 商贩 | [BBMODEL](variants/merchant/model.bbmodel) | [四视](variants/merchant/STAND.png) · [斜俯](variants/merchant/HIGH_ANGLE.png) · [步行](variants/merchant/Walk.png) · [屈膝](variants/merchant/BendKnee.png) | [GLB](variants/merchant/character.glb) |
| 议事长衣 | [BBMODEL](variants/council/model.bbmodel) | [四视](variants/council/STAND.png) · [斜俯](variants/council/HIGH_ANGLE.png) · [步行](variants/council/Walk.png) · [屈膝](variants/council/BendKnee.png) | [GLB](variants/council/character.glb) |
| 铁匠 | [BBMODEL](variants/smith/model.bbmodel) | [四视](variants/smith/STAND.png) · [斜俯](variants/smith/HIGH_ANGLE.png) · [步行](variants/smith/Walk.png) · [屈膝](variants/smith/BendKnee.png) | [GLB](variants/smith/character.glb) |

补充证据

- [四套搭配脚底](MOTION_SAMPLES.json)

## 模块三件套

- 农户  ·  [belt](variants/field/modules/3dnpc014_field_belt/1/module.json) · [body](variants/field/modules/3dnpc014_field_body/1/module.json) · [hair](variants/field/modules/3dnpc014_field_hair/1/module.json) · [head](variants/field/modules/3dnpc014_field_head/1/module.json) · [outfit](variants/field/modules/3dnpc014_field_outfit/1/module.json) · [shoes](variants/field/modules/3dnpc014_field_shoes/1/module.json)
- 商贩  ·  [belt](variants/merchant/modules/3dnpc014_merchant_belt/1/module.json) · [body](variants/merchant/modules/3dnpc014_merchant_body/1/module.json) · [hair](variants/merchant/modules/3dnpc014_merchant_hair/1/module.json) · [head](variants/merchant/modules/3dnpc014_merchant_head/1/module.json) · [outfit](variants/merchant/modules/3dnpc014_merchant_outfit/1/module.json) · [prop](variants/merchant/modules/3dnpc014_merchant_prop/1/module.json) · [shoes](variants/merchant/modules/3dnpc014_merchant_shoes/1/module.json)
- 议事长衣  ·  [belt](variants/council/modules/3dnpc014_council_belt/1/module.json) · [body](variants/council/modules/3dnpc014_council_body/1/module.json) · [hair](variants/council/modules/3dnpc014_council_hair/1/module.json) · [hairband](variants/council/modules/3dnpc014_council_hairband/1/module.json) · [head](variants/council/modules/3dnpc014_council_head/1/module.json) · [outfit](variants/council/modules/3dnpc014_council_outfit/1/module.json) · [prop](variants/council/modules/3dnpc014_council_prop/1/module.json) · [shoes](variants/council/modules/3dnpc014_council_shoes/1/module.json)
- 铁匠  ·  [belt](variants/smith/modules/3dnpc014_smith_belt/1/module.json) · [body](variants/smith/modules/3dnpc014_smith_body/1/module.json) · [hair](variants/smith/modules/3dnpc014_smith_hair/1/module.json) · [head](variants/smith/modules/3dnpc014_smith_head/1/module.json) · [outfit](variants/smith/modules/3dnpc014_smith_outfit/1/module.json) · [shoes](variants/smith/modules/3dnpc014_smith_shoes/1/module.json)

同一版本目录并列保存 model.bbmodel、albedo.png 与 module.json。样件目录的 packing.json 记录图集和覆盖删除。

[Dora 试景日志](../../../tasks/TEAM-ASSET-001/A/review-r02/dora/scene/DORA_RUNTIME.json) · [Dora 实机视频](../../../tasks/TEAM-ASSET-001/A/review-r02/dora/DORA_DEMO.mp4)

[SHA-256 清单](SHA256SUMS.txt)

## 提交与复核

[全包复核与当前验证](../../../tasks/TEAM-ASSET-001/A/review-r02/REPORT.md)。柯提交，泠朔技术复核，浮风最终验收。正式接口按各项待签记录。
