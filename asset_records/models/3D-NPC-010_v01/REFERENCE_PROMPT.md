# 3D-NPC-010 · 正式参考分板 r01 · 实际出图记录

工具为当前对话内置 OpenAI ImageGen。四张交付均保存生成原始 PNG，状态为待审。依据 modeling-list 固定基线 ff9f24448f8e667666e39ee1445dc80d47713c8c 的人物档案、制作卡及已确认的 SHR-004 测量口径。

总览以已确认的商贩分板作为小体素颗粒、哑光布料和布光参考。其余三张使用本角色总览锁定身份和衣装。服装板经过局部迭代，让屈肘截面明显，并使腰带闭合与穿着版一致。

[人物档案与分板要求](https://github.com/SmallLightning/shouwang-yongchang/blob/ff9f24448f8e667666e39ee1445dc80d47713c8c/docs/character_design/residents.md#3d-npc-010) · [制作卡](https://github.com/SmallLightning/shouwang-yongchang/blob/ff9f24448f8e667666e39ee1445dc80d47713c8c/tasks/TEAM-ASSET-001/A/PRODUCTION.md#3d-npc-010)

## 同尺度总览 · REFERENCE_MAIN.png

生成原始 ID exec-f039f4c9-6f22-4a3a-b1fd-6067325b9e6f.png。PNG 1536 × 1024。SHA-256 a6396d07f5eb403a24ea9ac57c834119f300181eb6c46dde31a4a646efb8d13d。

输入图及校验

- REFERENCE_MAIN.png  · SHA-256 9f38123527dce09d13fed14e0ed3d8264f467160dfd342f3f53ab4a9c86f572e

```text
Use case: stylized-concept. Asset type: the master landscape production reference sheet for 3D-NPC-010, an original generic adult woman game asset from a fictional 1556 Ming Zhejiang riverside settlement. Input image 1: existing approved male merchant style reference ONLY for voxel edge size, matte cloth and lighting; create a completely new woman, never copy that face, clothing, headwrap or accessories. Main character: calm, practical adult in her early thirties, warm natural tan skin, understated expression, oval face with softly squared lower jaw, separated brows, readable small stepped nose, no applied makeup. Distinct smooth centered part with swept-back dark brown hair and a compact low nape bun, held by a single short undecorated warm brown wooden pin across the bun. Hair stays close to the neck at the back, no loose tendrils. Adult anatomy: moderately stylized head about one quarter of total height, shoulder width natural slightly narrower than the hip silhouette, normal torso and mid-length legs with clear knee position, balanced neutral stance with both shoes parallel and flat. Arms hang slightly separated from the torso so wrists, knees, waist and neck can be read. Same primary everyday outfit in every full view: overlapping oatmeal gray linen collar and cream cuff edges, desaturated gray-green #667B76 crossed short jacket reaching just below upper hips with modest sleeve taper, one thin plain cloth belt, a slim front wrap panel ending at high thigh over wide but clean dark gray #474849 straight trousers with ankle clearance, low dark cloth slip-on shoes and slim muted brown soles. Linen #D5C8B7. Keep the collar on the same crossing side in every view. Ordinary market and domestic resident with no occupation badge, no pouch, no apron strings, no hat, no handheld object.
Layout: five equally scaled full-length models on one shared straight sole baseline across the upper half, in exact order orthographic FRONT, one pure SIDE profile clearly looking left, opposite pure SIDE profile looking right, orthographic BACK, and neutral three-quarter front. In the lower half place a distinct overhead three-quarter head-and-shoulders inset, a full body at high viewing angle with slight perspective, an enlarged three-quarter face and hair inset, and one small mild stepping pose. Make the three solid color swatches small and blank in a clear corner. Strong panel separation with whitespace and no visible rulers or grid. Soft uniform warm-neutral background and diffuse upper-left studio light. True crisp little cuboid steps on jaw, sleeves, bun and hems, low saturation, segmented forms, and restrained authored pixel texture. Look like coherent matte stylized 3D voxel game reference from every camera; avoid huge blocks, rounded plastic, realistic pores, glamour, heavy checks, typography, arrows, watermarks, or ruler numbers. Large unclipped landscape image.
```

## 头脸与束发 · REFERENCE_DETAIL_HEAD_HAIR.png

生成原始 ID exec-0f6062fc-3477-43ca-912c-15545350980b.png。PNG 1536 × 1024。SHA-256 fe9b06c13127ae81318ff64c0be3dec88a0a1840d1b7e40eca0985d6d0d9b27f。

输入图及校验

- REFERENCE_MAIN.png  · SHA-256 a6396d07f5eb403a24ea9ac57c834119f300181eb6c46dde31a4a646efb8d13d

```text
Use case: identity-preserve. A NEW separate head, hair and neck production detail board, using attachment 1 as the exact adult woman identity and style source. Preserve the new original adult woman in the attached master sheet: oval face and gently squared jaw, separated straight natural brows, small stepped nose, age early thirties, consistent natural tan skin, dark brown center-part hair swept into the same low compact bun with one plain warm-brown wooden pin. Keep gray-green #667B76 cross-collar short jacket, oatmeal #D5C8B7 lining and charcoal #474849 trousers wherever dressed. Match soft upper-left lighting and plain warm-neutral studio field. Matte actual small 3D stepped voxel forms, clear separations and restrained directional pixel art. Wide landscape production layout with generous gutters, no clipped study fragments except deliberate shoulder crops, no letters, labels, numbers, brand marks or decorative borders. Upper half: four equally scaled head-and-shoulders close-ups aligned, strict front, pure left-facing profile, pure right-facing profile, and true back. Clearly read natural brow spacing, stepped cheek and ear, center part, sideburn contour, low bun at nape, pin passing through bun and its clearance from neck. Lower half: (1) overhead three-quarter bust clearly showing the middle part, (2) same back head and low bun without the wooden pin, surface intact, (3) isolated view of swept front hair cap and separate compact low bun with distinct edges, with one simple straight wooden pin laid adjacent, (4) two small matched unclothed head-only or collar-up front vignettes of alternate jaw shapes on the same adult identity, first same oval master and second only a subtly squarer jaw, no makeup. The top row and the big three-quarter must all use the master oval candidate. Keep head proportions and ear placement constant in both profiles. No other hairstyle, no headwrap, no jewelry or ornaments. Respect symmetry of study scale, and preserve the tiny geometric step structure from the reference.
```

## 服装拆分与活动 · REFERENCE_DETAIL_CLOTH_CAPE.png

生成原始 ID exec-bab82c90-e8bd-403c-bfb5-4a3824cfb075.png。PNG 1536 × 1024。SHA-256 29ea3b5cb060d76265beeef72f589e0a41e25910111d4c3a969cb63333a974ce。

输入图及校验

- exec-fbe20983-c43e-4f6b-8af5-ea59f29edd19.png  · SHA-256 b1f29d6e348244fe2f955262eaaf12241983cfa9fe240c5a6eef26dc771f19cd
- REFERENCE_MAIN.png  · SHA-256 a6396d07f5eb403a24ea9ac57c834119f300181eb6c46dde31a4a646efb8d13d

### 初稿输入图的提示词

```text
Use case: identity-preserve. A NEW standalone clothing layer and movement production board for the exact woman in attachment 1. Preserve the new original adult woman in the attached master sheet: oval face and gently squared jaw, separated straight natural brows, small stepped nose, age early thirties, consistent natural tan skin, dark brown center-part hair swept into the same low compact bun with one plain warm-brown wooden pin. Keep gray-green #667B76 cross-collar short jacket, oatmeal #D5C8B7 lining and charcoal #474849 trousers wherever dressed. Match soft upper-left lighting and plain warm-neutral studio field. Matte actual small 3D stepped voxel forms, clear separations and restrained directional pixel art. Wide landscape production layout with generous gutters, no clipped study fragments except deliberate shoulder crops, no letters, labels, numbers, brand marks or decorative borders. Upper row: neutral front, one pure lateral profile and back of her unchanged PRIMARY everyday trouser outfit, all same height and shoe line, arms slightly clear; alongside show detached open gray-green crossed short jacket with no inner linen, separately the oatmeal wrap underlayer with pale cuffs, and the thin plain dark brown cloth tie belt. Keep the ivory visible throat collar and cuff coming from the INNER layer. Lower row: one same woman in clear right-angle bent-elbow reach shown from three-quarter or profile with both feet visibly grounded; one side profile advancing a leg with same primary straight trousers, short pale front wrap panel in motion, and clear knee-to-cloth separation; one separate FULL-BODY alternative of the same woman in a plain charcoal ankle-clearing calf-length wrap skirt instead of the trousers, identical top, pin, belt and shoes. If a second skirt detail is included show only a small same-skirt side cross-step panel with the skirt outer contour and shoe and leg visible beyond the front edge; no exposed legs through fabric. Distinguish the alternate long hem clearly from the main short front waist panel with trousers; no separate new character, no embroidery, no elaborate apron, no modern sewing details. Emphasize the same collar direction, back waist closure and independent front-overlap fabric.
```

### 交付版局部修订提示词

```text
Use case: precise-object-edit. Image 1 is the clothing sheet to edit. Image 2 is the visual identity master, for reference. Keep the whole landscape board layout, background color, lighting, pixel scale, same adult woman, color palette, crossover direction, sleeves, footwear and all unrelated panels from image 1. Edit only TWO tiny regions: (1) the lower-left full-body woman in trousers. Make her near-side pose unmistakably elbow-bent: bring that elbow down and close to her lower ribs, upper arm nearly vertical and slightly forward, elbow clearly bent about ninety degrees, the forearm reaching forward almost horizontally with a relaxed open hand. View this elbow mostly in clean profile so the crook, jacket sleeve thickness and linen cuff ring can be seen. Other arm relaxed, both shoes fully planted, model still in the same lower-left panel with the same body height, relaxed practical expression. Preserve normal 3D human wrist and thumb. (2) the tiny detached plain brown belt in the upper-right corner. Match the actual narrow belt shown worn on the master: compact flat overlapping fabric closure with its ends tucked into the band, no long hanging tails. Only one plain dark-brown band, same thickness, preserve the enclosed loop. Keep the jacket and inner layer exploded drawings and the other three lower scenes (straight trousers stride, long wrap-skirt neutral and long wrap-skirt stride) faithfully untouched. No text, annotation, logos or new panels. Same wide matte voxel production sheet.
```

## 配饰与鞋靴 · REFERENCE_DETAIL_ACCESSORIES.png

生成原始 ID exec-6c936a23-7164-4ee1-867c-b455178cebfc.png。PNG 1536 × 1024。SHA-256 632a048d7620c4a2207da07ab2d4341845ca3de0889794be56421d3020378a66。

输入图及校验

- REFERENCE_MAIN.png  · SHA-256 a6396d07f5eb403a24ea9ac57c834119f300181eb6c46dde31a4a646efb8d13d

```text
Use case: identity-preserve. Create a NEW standalone accessories and footwear reference sheet, using attachment 1 as exact design. Preserve the new original adult woman in the attached master sheet: oval face and gently squared jaw, separated straight natural brows, small stepped nose, age early thirties, consistent natural tan skin, dark brown center-part hair swept into the same low compact bun with one plain warm-brown wooden pin. Keep gray-green #667B76 cross-collar short jacket, oatmeal #D5C8B7 lining and charcoal #474849 trousers wherever dressed. Match soft upper-left lighting and plain warm-neutral studio field. Matte actual small 3D stepped voxel forms, clear separations and restrained directional pixel art. Wide landscape production layout with generous gutters, no clipped study fragments except deliberate shoulder crops, no letters, labels, numbers, brand marks or decorative borders. Organize into three clean functional rows, with same scale within each item family. Top row: four close views the low dark-brown bun from the back, from a rear 3/4 angle with its plain single brown wooden pin installed, one parallel detached same undecorated rectangular-ended wooden pin with a clear insertion tip, and same bun with pin removed and implied slide-through gap visible from the rear. The pin is short and simple, no fork, no dangly ornament. Middle row: the same thin plain dark cloth waist belt shown wrapped in front, plain back, small overlap join and a separate study of the short fold of oatmeal front cloth by the waist. At the far right optionally show a dressed small side profile of the calf-length skirt candidate standing with a small visual gap between its hem and shoe, no geometric penetration. Bottom row: the exact low charcoal sewn-cloth slip-on shoes from the master, clearly isolated single shoe in front, rear, side, top opening, and upward-outsole views, plus one natural pair with the parallel stance. Soft instep opening, slim muted brown layered flat sole, no heel, buckle, laces, ribbons, or decorative gold. Pin tips, cloth fastening and sole edges all remain plainly distinguishable. No additional accessories or props.
```
