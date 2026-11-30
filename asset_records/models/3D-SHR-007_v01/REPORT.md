# 3D-SHR-007 · 下装组件

直裤、挽腿裤、短前围片、长开衩围片。

r01 本地候选，整批待审。

[角色设计卡与参考分板](reference/ROLE_DESIGN_CARD.md) · [交审索引](../../../tasks/TEAM-ASSET-001/A/review-r02/REPORT.md)

| 样件 | 可编辑装配 | Blockbench 预览 | 运行导出 |
|---|---|---|---|
| 直裤 | [BBMODEL](variants/straight_trousers/model.bbmodel) | [四视](variants/straight_trousers/STAND.png) · [斜俯](variants/straight_trousers/HIGH_ANGLE.png) · [步行](variants/straight_trousers/Walk.png) · [屈膝](variants/straight_trousers/BendKnee.png) | — |
| 挽腿裤 | [BBMODEL](variants/rolled_trousers/model.bbmodel) | [四视](variants/rolled_trousers/STAND.png) · [斜俯](variants/rolled_trousers/HIGH_ANGLE.png) · [步行](variants/rolled_trousers/Walk.png) · [屈膝](variants/rolled_trousers/BendKnee.png) | — |
| 短前围片 | [BBMODEL](variants/short_front/model.bbmodel) | [四视](variants/short_front/STAND.png) · [斜俯](variants/short_front/HIGH_ANGLE.png) · [步行](variants/short_front/Walk.png) · [屈膝](variants/short_front/BendKnee.png) | — |
| 长开衩围片 | [BBMODEL](variants/long_split/model.bbmodel) | [四视](variants/long_split/STAND.png) · [斜俯](variants/long_split/HIGH_ANGLE.png) · [步行](variants/long_split/Walk.png) · [屈膝](variants/long_split/BendKnee.png) | — |

补充证据

- [跨步和屈膝抽样](MOTION_SAMPLES.json)

## 模块三件套

- 直裤  ·  [outfit 独立源](variants/straight_trousers/components/3dshr007_straight_trousers_lower/1/module.json) · [belt](variants/straight_trousers/modules/3dshr007_straight_trousers_belt/1/module.json) · [body](variants/straight_trousers/modules/3dshr007_straight_trousers_body/1/module.json) · [hair](variants/straight_trousers/modules/3dshr007_straight_trousers_hair/1/module.json) · [head](variants/straight_trousers/modules/3dshr007_straight_trousers_head/1/module.json) · [outfit](variants/straight_trousers/modules/3dshr007_straight_trousers_outfit/1/module.json) · [shoes](variants/straight_trousers/modules/3dshr007_straight_trousers_shoes/1/module.json)
- 挽腿裤  ·  [outfit 独立源](variants/rolled_trousers/components/3dshr007_rolled_trousers_lower/1/module.json) · [belt](variants/rolled_trousers/modules/3dshr007_rolled_trousers_belt/1/module.json) · [body](variants/rolled_trousers/modules/3dshr007_rolled_trousers_body/1/module.json) · [hair](variants/rolled_trousers/modules/3dshr007_rolled_trousers_hair/1/module.json) · [head](variants/rolled_trousers/modules/3dshr007_rolled_trousers_head/1/module.json) · [outfit](variants/rolled_trousers/modules/3dshr007_rolled_trousers_outfit/1/module.json) · [shoes](variants/rolled_trousers/modules/3dshr007_rolled_trousers_shoes/1/module.json)
- 短前围片  ·  [outfit 独立源](variants/short_front/components/3dshr007_short_front_lower/1/module.json) · [belt](variants/short_front/modules/3dshr007_short_front_belt/1/module.json) · [body](variants/short_front/modules/3dshr007_short_front_body/1/module.json) · [hair](variants/short_front/modules/3dshr007_short_front_hair/1/module.json) · [head](variants/short_front/modules/3dshr007_short_front_head/1/module.json) · [outfit](variants/short_front/modules/3dshr007_short_front_outfit/1/module.json) · [shoes](variants/short_front/modules/3dshr007_short_front_shoes/1/module.json)
- 长开衩围片  ·  [outfit 独立源](variants/long_split/components/3dshr007_long_split_lower/1/module.json) · [belt](variants/long_split/modules/3dshr007_long_split_belt/1/module.json) · [body](variants/long_split/modules/3dshr007_long_split_body/1/module.json) · [hair](variants/long_split/modules/3dshr007_long_split_hair/1/module.json) · [head](variants/long_split/modules/3dshr007_long_split_head/1/module.json) · [outfit](variants/long_split/modules/3dshr007_long_split_outfit/1/module.json) · [shoes](variants/long_split/modules/3dshr007_long_split_shoes/1/module.json)

同一版本目录并列保存 model.bbmodel、albedo.png 与 module.json。样件目录的 packing.json 记录图集和覆盖删除。

独立部件目录用于编辑和复用。完整角色通过样件的 outfit 装配。同一套搭配使用一个 outfit 槽。

[SHA-256 清单](SHA256SUMS.txt)

## 提交与复核

[全包复核与当前验证](../../../tasks/TEAM-ASSET-001/A/review-r02/REPORT.md)。柯提交，泠朔技术复核，浮风最终验收。正式接口按各项待签记录。
