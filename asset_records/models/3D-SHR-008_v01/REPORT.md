# 3D-SHR-008 · 鞋组件

低口布鞋、短靴、束带草鞋，左右鞋底分别实测。

r01 本地候选，整批待审。

[角色设计卡与参考分板](reference/ROLE_DESIGN_CARD.md) · [交审索引](../../../tasks/TEAM-ASSET-001/A/review-r02/REPORT.md)

| 样件 | 可编辑装配 | Blockbench 预览 | 运行导出 |
|---|---|---|---|
| 低口布鞋 | [BBMODEL](variants/low_cloth/model.bbmodel) | [四视](variants/low_cloth/STAND.png) · [斜俯](variants/low_cloth/HIGH_ANGLE.png) · [步行](variants/low_cloth/Walk.png) · [屈膝](variants/low_cloth/BendKnee.png) | — |
| 短靴 | [BBMODEL](variants/short_boot/model.bbmodel) | [四视](variants/short_boot/STAND.png) · [斜俯](variants/short_boot/HIGH_ANGLE.png) · [步行](variants/short_boot/Walk.png) · [屈膝](variants/short_boot/BendKnee.png) | — |
| 束带草鞋 | [BBMODEL](variants/straw_bound/model.bbmodel) | [四视](variants/straw_bound/STAND.png) · [斜俯](variants/straw_bound/HIGH_ANGLE.png) · [步行](variants/straw_bound/Walk.png) · [屈膝](variants/straw_bound/BendKnee.png) | — |

补充证据

- [鞋底原点测量](SOLE_MEASUREMENTS.json)
- [走步和屈膝脚底](MOTION_SAMPLES.json)

## 模块三件套

- 低口布鞋  ·  [belt](variants/low_cloth/modules/3dshr008_low_cloth_belt/1/module.json) · [body](variants/low_cloth/modules/3dshr008_low_cloth_body/1/module.json) · [hair](variants/low_cloth/modules/3dshr008_low_cloth_hair/1/module.json) · [head](variants/low_cloth/modules/3dshr008_low_cloth_head/1/module.json) · [outfit](variants/low_cloth/modules/3dshr008_low_cloth_outfit/1/module.json) · [shoes](variants/low_cloth/modules/3dshr008_low_cloth_shoes/1/module.json)
- 短靴  ·  [belt](variants/short_boot/modules/3dshr008_short_boot_belt/1/module.json) · [body](variants/short_boot/modules/3dshr008_short_boot_body/1/module.json) · [hair](variants/short_boot/modules/3dshr008_short_boot_hair/1/module.json) · [head](variants/short_boot/modules/3dshr008_short_boot_head/1/module.json) · [outfit](variants/short_boot/modules/3dshr008_short_boot_outfit/1/module.json) · [shoes](variants/short_boot/modules/3dshr008_short_boot_shoes/1/module.json)
- 束带草鞋  ·  [belt](variants/straw_bound/modules/3dshr008_straw_bound_belt/1/module.json) · [body](variants/straw_bound/modules/3dshr008_straw_bound_body/1/module.json) · [hair](variants/straw_bound/modules/3dshr008_straw_bound_hair/1/module.json) · [head](variants/straw_bound/modules/3dshr008_straw_bound_head/1/module.json) · [outfit](variants/straw_bound/modules/3dshr008_straw_bound_outfit/1/module.json) · [shoes](variants/straw_bound/modules/3dshr008_straw_bound_shoes/1/module.json)

同一版本目录并列保存 model.bbmodel、albedo.png 与 module.json。样件目录的 packing.json 记录图集和覆盖删除。

[SHA-256 清单](SHA256SUMS.txt)

## 提交与复核

[全包复核与当前验证](../../../tasks/TEAM-ASSET-001/A/review-r02/REPORT.md)。柯提交，泠朔技术复核，浮风最终验收。正式接口按各项待签记录。
