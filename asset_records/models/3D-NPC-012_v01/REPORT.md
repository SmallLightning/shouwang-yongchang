# 3D-NPC-012 · 儿童母体

无包和带包各一版，短步、屈膝、挥手与两版 GLB。

r01 本地候选，整批待审。

[角色设计卡与参考分板](reference/ROLE_DESIGN_CARD.md) · [交审索引](../../../tasks/TEAM-ASSET-001/A/review-r02/REPORT.md)

| 样件 | 可编辑装配 | Blockbench 预览 | 运行导出 |
|---|---|---|---|
| 无包 | [BBMODEL](variants/bare/model.bbmodel) | [四视](variants/bare/STAND.png) · [斜俯](variants/bare/HIGH_ANGLE.png) · [另一侧与顶肩](variants/bare/TOP_AND_RIGHT.png) · [头颈近景](variants/bare/FACE.png) · [待机](variants/bare/Idle.png) · [短步](variants/bare/ShortStep.png) · [屈膝](variants/bare/BendKnee.png) · [挥手](variants/bare/Wave.png) | [GLB](variants/bare/character.glb) |
| 小包 | [BBMODEL](variants/bag/model.bbmodel) | [四视](variants/bag/STAND.png) · [斜俯](variants/bag/HIGH_ANGLE.png) · [另一侧与顶肩](variants/bag/TOP_AND_RIGHT.png) · [头颈近景](variants/bag/FACE.png) · [短步](variants/bag/ShortStep.png) · [屈膝](variants/bag/BendKnee.png) · [挥手](variants/bag/Wave.png) | [GLB](variants/bag/character.glb) |

补充证据

- [布包与手腿净空抽样](variants/bag/PROP_CONTACT_SAMPLES.json)
- [短步和屈膝脚底](MOTION_SAMPLES.json)

## 模块三件套

- 无包  ·  [belt](variants/bare/modules/3dnpc012_bare_belt/1/module.json) · [body](variants/bare/modules/3dnpc012_bare_body/1/module.json) · [hair](variants/bare/modules/3dnpc012_bare_hair/1/module.json) · [head](variants/bare/modules/3dnpc012_bare_head/1/module.json) · [outfit](variants/bare/modules/3dnpc012_bare_outfit/1/module.json) · [shoes](variants/bare/modules/3dnpc012_bare_shoes/1/module.json)
- 小包  ·  [belt](variants/bag/modules/3dnpc012_bag_belt/1/module.json) · [body](variants/bag/modules/3dnpc012_bag_body/1/module.json) · [hair](variants/bag/modules/3dnpc012_bag_hair/1/module.json) · [head](variants/bag/modules/3dnpc012_bag_head/1/module.json) · [outfit](variants/bag/modules/3dnpc012_bag_outfit/1/module.json) · [prop](variants/bag/modules/3dnpc012_bag_prop/1/module.json) · [shoes](variants/bag/modules/3dnpc012_bag_shoes/1/module.json)

同一版本目录并列保存 model.bbmodel、albedo.png 与 module.json。样件目录的 packing.json 记录图集和覆盖删除。

[Dora 试景日志](../../../tasks/TEAM-ASSET-001/A/review-r02/dora/scene/DORA_RUNTIME.json) · [Dora 实机走步定帧](../../../tasks/TEAM-ASSET-001/A/review-r02/dora/scene/SCREEN_Walk.png)

[SHA-256 清单](SHA256SUMS.txt)

## 提交与复核

[全包复核与当前验证](../../../tasks/TEAM-ASSET-001/A/review-r02/REPORT.md)。柯提交，泠朔技术复核，浮风最终验收。正式接口按各项待签记录。

四张正式参考及无包骨点灰模已有柯确认。成品配色和右腰包版等待后续审图。
