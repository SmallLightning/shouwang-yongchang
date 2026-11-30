# 3D-SHR-006 · 上衣组件

交领、挽袖、短褂，三件可独立编辑并随完整搭配测试。

r01 本地候选，整批待审。

[角色设计卡与参考分板](reference/ROLE_DESIGN_CARD.md) · [交审索引](../../../tasks/TEAM-ASSET-001/A/review-r02/REPORT.md)

| 样件 | 可编辑装配 | Blockbench 预览 | 运行导出 |
|---|---|---|---|
| 交领 | [BBMODEL](variants/cross_collar/model.bbmodel) | [四视](variants/cross_collar/STAND.png) · [斜俯](variants/cross_collar/HIGH_ANGLE.png) · [屈肘](variants/cross_collar/ElbowFit.png) · [步行](variants/cross_collar/Walk.png) | — |
| 挽袖 | [BBMODEL](variants/rolled_sleeve/model.bbmodel) | [四视](variants/rolled_sleeve/STAND.png) · [斜俯](variants/rolled_sleeve/HIGH_ANGLE.png) · [屈肘](variants/rolled_sleeve/ElbowFit.png) · [步行](variants/rolled_sleeve/Walk.png) | — |
| 短褂 | [BBMODEL](variants/short_overjacket/model.bbmodel) | [四视](variants/short_overjacket/STAND.png) · [斜俯](variants/short_overjacket/HIGH_ANGLE.png) · [屈肘](variants/short_overjacket/ElbowFit.png) · [步行](variants/short_overjacket/Walk.png) | — |

## 模块三件套

- 交领  ·  [outfit 独立源](variants/cross_collar/components/3dshr006_cross_collar_upper/1/module.json) · [belt](variants/cross_collar/modules/3dshr006_cross_collar_belt/1/module.json) · [body](variants/cross_collar/modules/3dshr006_cross_collar_body/1/module.json) · [hair](variants/cross_collar/modules/3dshr006_cross_collar_hair/1/module.json) · [head](variants/cross_collar/modules/3dshr006_cross_collar_head/1/module.json) · [outfit](variants/cross_collar/modules/3dshr006_cross_collar_outfit/1/module.json) · [shoes](variants/cross_collar/modules/3dshr006_cross_collar_shoes/1/module.json)
- 挽袖  ·  [outfit 独立源](variants/rolled_sleeve/components/3dshr006_rolled_sleeve_upper/1/module.json) · [belt](variants/rolled_sleeve/modules/3dshr006_rolled_sleeve_belt/1/module.json) · [body](variants/rolled_sleeve/modules/3dshr006_rolled_sleeve_body/1/module.json) · [hair](variants/rolled_sleeve/modules/3dshr006_rolled_sleeve_hair/1/module.json) · [head](variants/rolled_sleeve/modules/3dshr006_rolled_sleeve_head/1/module.json) · [outfit](variants/rolled_sleeve/modules/3dshr006_rolled_sleeve_outfit/1/module.json) · [shoes](variants/rolled_sleeve/modules/3dshr006_rolled_sleeve_shoes/1/module.json)
- 短褂  ·  [outfit 独立源](variants/short_overjacket/components/3dshr006_short_overjacket_upper/1/module.json) · [belt](variants/short_overjacket/modules/3dshr006_short_overjacket_belt/1/module.json) · [body](variants/short_overjacket/modules/3dshr006_short_overjacket_body/1/module.json) · [hair](variants/short_overjacket/modules/3dshr006_short_overjacket_hair/1/module.json) · [head](variants/short_overjacket/modules/3dshr006_short_overjacket_head/1/module.json) · [outfit](variants/short_overjacket/modules/3dshr006_short_overjacket_outfit/1/module.json) · [shoes](variants/short_overjacket/modules/3dshr006_short_overjacket_shoes/1/module.json)

同一版本目录并列保存 model.bbmodel、albedo.png 与 module.json。样件目录的 packing.json 记录图集和覆盖删除。

独立部件目录用于编辑和复用。完整角色通过样件的 outfit 装配。同一套搭配使用一个 outfit 槽。

[SHA-256 清单](SHA256SUMS.txt)

## 提交与复核

[全包复核与当前验证](../../../tasks/TEAM-ASSET-001/A/review-r02/REPORT.md)。柯提交，泠朔技术复核，浮风最终验收。正式接口按各项待签记录。
