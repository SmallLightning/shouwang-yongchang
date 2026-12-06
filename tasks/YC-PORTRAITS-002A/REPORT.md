# YC-PORTRAITS-002A · A-pack 新增对话立绘

2026-12-06，在 `fix/v6-playtest` 试玩副本内为八位新增角色制作半身立绘。执行范围采用浮风最后确认的八人清单。

## 交付与核验

使用 Codex 内置 ImageGen，每位角色分别使用 `dialogue_apack` 的对应建模截图和[顾溯川立绘](../../tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/ui_assets/portrait_gu.png)。以模型截图核对外观，以顾溯川立绘匹配体素颗粒、暖光和渲染质感。保留生成的透明通道，按内容等比缩放并装入 1200 px 高的透明画布，各图宽度随角色轮廓。

| 角色 | 3D 参照 | 对话立绘 | 尺寸 | SHA-256 |
| --- | --- | --- | --- | --- |
| 王叔果 | [shuguo.png](../../tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/ui_assets/dialogue_apack/shuguo.png) | [portrait_wang_shuguo.png](../../assets/ui/portraits/portrait_wang_shuguo.png) | 689 × 1200 | `E18608FF9062EE942E46CFAF3048B605E85AD7AA6CD390AF42CA3F7305D5E5BC` |
| 老船家 | [boatman.png](../../tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/ui_assets/dialogue_apack/boatman.png) | [portrait_boatman.png](../../assets/ui/portraits/portrait_boatman.png) | 884 × 1200 | `C760E71DEF6278223024CA3B09950C95AAF5F289876D8E0DCA11F9801690DCAA` |
| 宁村来客 | [visitor.png](../../tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/ui_assets/dialogue_apack/visitor.png) | [portrait_visitor.png](../../assets/ui/portraits/portrait_visitor.png) | 671 × 1200 | `DA05A37C40C5ACE8A6270524E1E562742C3BE546A14DACDDA7DCB0493FD01251` |
| 铁匠 | [smith.png](../../tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/ui_assets/dialogue_apack/smith.png) | [portrait_smith.png](../../assets/ui/portraits/portrait_smith.png) | 735 × 1200 | `6F95ED2F42B2878F781CD8B102D46FFEB212DFF7B9267153971F5BF9DB8A9248` |
| 商贩 | [vendor.png](../../tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/ui_assets/dialogue_apack/vendor.png) | [portrait_vendor.png](../../assets/ui/portraits/portrait_vendor.png) | 666 × 1200 | `D314E5A7DC890E8A1128BC91B24EEA25D9A11D133E35279C58900CD47333C35C` |
| 农户 | [farmer.png](../../tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/ui_assets/dialogue_apack/farmer.png) | [portrait_farmer.png](../../assets/ui/portraits/portrait_farmer.png) | 689 × 1200 | `A7D9FF533E9E4E88F1EC582968C835DA7FA31C7044EAABE80354E4883DBA6138` |
| 仓管／乡亲 | [resident.png](../../tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/ui_assets/dialogue_apack/resident.png) | [portrait_resident.png](../../assets/ui/portraits/portrait_resident.png) | 671 × 1200 | `72909D68A7B53DB4BC8F3B0C4104C22B7FA1D7D01CC5183857937415F5385637` |
| 乡兵 | [instructor.png](../../tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/ui_assets/dialogue_apack/instructor.png) | [portrait_instructor.png](../../assets/ui/portraits/portrait_instructor.png) | 828 × 1200 | `E1792DF32A16E0925A0B62398E055435BC55C716748276B8C4A87F0BB8A30C45` |

[模型与立绘对照拼图](../../assets/ui/portraits/portraits_apack_sheet.png)为 1600 × 962 PNG。SHA-256 为 `E5E3A4D8FC3724E1604B868B25E31E50AD2B2677A45D0D392BFE000F38641E21`。

- 逐张打开拼图，检查发冠和头带、胡须、交领、主色、腰带和手持道具。可辨特征包括王叔果的灰紫袍和腰间浅色挂件、老船家的完整斗笠和木桨、宁村来客的斜带和腰包、铁匠的棕围裙、乡兵的青灰方帽和单斜布带。
- 检查八张 PNG 可正常解码，RGBA 同时含全透明和全不透明像素，四角全透明。拼图上检查了发冠、斗笠、肩线和腰部的剪影边缘。
- 静态核对 `DialogueActors.lua` 中八条映射及加载优先级，代码会优先查找 `assets/ui/portraits/` 下的精绘文件。实机对话画面留待试玩复核。

## 原有立绘 SHA-256

以下三张立绘与开工时逐字节一致。三张早期候选留在 ImageGen 默认生成目录。

| 文件 | SHA-256 |
| --- | --- |
| `portrait_wang_pei.png` | `F2CE233A7B14662EBEB75D428445247B68F60DEEE975367D359CF66D2DC3FF8C` |
| `portrait_wang_de.png` | `25358D5DD7B2E654DA472B767CF3D31EBCC4383EC7B2E3A6A01F4EA6D5BB38F8` |
| `portrait_wang_shugao.png` | `3AE65A869AFC258F539FA338D87BD713AE67340D2160776340604A83E37F673F` |

## ImageGen 提示词与原始输出

以下模板代入表中角色名和外观约束，即为逐张使用的提示词。模型图为 Image 1，顾溯川立绘为 Image 2。每次均要求生成真实透明底。

```text
Use case: stylized-concept. Deliver ONE isolated waist-up NPC dialogue portrait for the Ming Dynasty Wenzhou miniature-voxel game 守望·永昌, character {{角色名}}. Image 1 is the newest in-engine 3D character screenshot and is the authority for face, age, headwear, hair, facial hair, every visible garment/layer/color and prop. Image 2 is the game's established Gu Suchuan portrait: match ONLY its fine hand-assembled small-voxel material, faceted light, eye scale and low-saturation rendering. Use the model in image 1 as the only character, and disregard background/stage in both images. Preserve these specific visible design anchors: {{角色外观约束}}

Portrait crop: framed head to just below waist so the belt is visible; 3/4 nearly front, facing very slightly toward screen-right, gentle neutral breathing-room expression maintaining character traits. Keep arms relaxed within silhouette. Center character on a vertical canvas with entire hair/hat and shoulders comfortably inside side and top edges. Straight quiet lower crop at waist, intentional transparent margins around silhouette. Keep face, hair and cloth formed from refined small 3D stepped block surfaces, with clearly discrete cuboid tiles on hair, seam edges and layered cloth folds. Warm broad upper-left light, faint cool shaded side, no backlight halo. Same craft sophistication as image 2, slightly chibi stylized proportions like image 1, readable in a dialogue panel. Very small naturally visible voxel steps, no noisy floating pixels, no outline, no smooth 2D painting, no vinyl or photoreal features, no generic historical costume additions. Transparent PNG with genuine alpha; everything beyond the silhouette is empty and fully transparent, no colored plate, fake checkerboard, shadow, floor, text, frame, decorative fragments, logos, or labels.
```

| 角色名 | 外观约束 | 原始 ImageGen 输出 |
| --- | --- | --- |
| 王叔果 | Slate lavender-gray scholar's robe, bold diagonal ivory Y-shaped collar over deep gray neck insert, flat dark teal sash at waist and small pale cream rectangular hanging tags at image right. Low flat black-gray squared cap with a small raised top silhouette. Keep facial hair absent as in screenshot; calm slightly pursed mouth and composed straight brows. No handheld prop. | `exec-91c90c35-f926-46f0-a409-bcc29f5994f9.png` |
| 老船家 | Warm elderly smiling face with pale silver-gray eyebrows, white horizontal moustache and small short squared white goatee. Big shallow conical woven golden straw hat, tilted like reference, shown edge to edge. Taupe-brown short working jacket with rolled sleeves over ivory shirt, muted blue-gray narrow sash. One long brown wooden paddle held in the visible hand at image left, distinguishable flattened broad wooden blade near lower-left (can meet the lower crop edge, shaft visible along left); reference grip and rough wood are key. | `exec-7c6b1c48-6abd-421e-9711-2736324bbfc3.png` |
| 宁村来客 | Dark chestnut low stacked square hair bun and blue-gray thin horizontal cloth headband, no hat brim. Firm black brows and clean-shaven face. Gray-brown plebeian jacket with narrow ivory crossed collar, subdued blue-gray diagonal shoulder strap from image left to right, matching flat waist tie and small blue-gray pouch at image-right hip. No handheld objects. | `exec-401641e1-22ee-43ee-a4a7-e9095afb417c.png` |
| 铁匠 | Strong brows and stern clean-shaven face, low dark stacked square hair knot with narrow light gray cloth headband. Dark charcoal rolled-sleeve shirt, narrow cream crossed neckband, bare forearms, muted warm brown blunt rectangular bib apron hanging from two brown shoulder straps. Keep apron readable. Open relaxed hands, empty, as in screenshot. No added hammer or armor. | `exec-45006c02-fffc-406d-9928-d03dbc065f62.png` |
| 商贩 | Short dark brown stacked square hair knot over a clear muted blue headband, subtle dark pencil moustache and warm asymmetric expression with lifted brows. Mid-muted slate blue rolled-sleeve tunic, cream narrow crossed collar and light beige fabric tied over the center waist with a dark belt. Small brown belt pouch at image right. No handheld object. | `exec-a928cd86-53c1-4eda-a236-1a05711df86d.png` |
| 农户 | Dark brown stacked square hair bun and subdued warm ochre cloth headband, with short fine brown stubble on jaw and above lip. Olive sage rolled-sleeve farm jacket, ivory asymmetrical cross collar, pale cream waist tie knotted at image right and exposed forearms. Keep understated earthy palette. No hat, shovel, sickle, vegetables, or other invented prop. | `exec-cf83c3c4-57de-4ca1-9c8a-f7b85f0151c1.png` |
| 仓管／乡亲 | Younger clean-shaven person, brown short angular stepped crop with side-swept squared fringe, no hat or headband, attentive expression. Pale dusty slate-blue plain long-sleeved work tunic, thin cream one-way diagonal strip across chest, simple brown belt with loose short tail at front. Hands empty, no leather armor or jewelry. | `exec-89d02782-6e1b-404c-92d6-c5812763d1c9.png` |
| 乡兵 | Use the sparse screenshot as the sole design authority: youth-or-adult male's clean shaven plain square face, brown short squared sides, flat rectangular desaturated gray-teal cap on top of head with no brim, dark short brows. Plain gray sage teal structured top with square shoulder silhouette and only ONE ivory diagonal strap from upper image-left to lower image-right across the chest. Brown narrow belt at bottom. Give eyes the same small refined voxel construction as the style reference while preserving dark horizontal neutral brows. No helmet, additional armor, spear, blade or other equipment. | `exec-b33277e9-8cea-4d30-8d8e-66f3733547fc.png` |
