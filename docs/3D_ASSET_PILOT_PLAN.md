# 《守望·永昌》3D 资产逐类选样与实机试验 v0.1

2026-11-27 · 选样与制作卡草案。材质、尺寸和地图摆放待浮风审图确认。

## 组员收到什么

每项给组员一张参照板和一张制作卡。参照板包括主视、侧视、日常高位斜俯视和必要的拆件图。制作卡写清楚用途、尺寸与标尺、部件构成、材质、允许调整的细节、是否活动、原点或挂点，以及交付和实机验收要求。画面表现有改进空间时，组员先交改过的灰模供复核，再做贴图。

参照图优先说明形体和装配。尺寸用制作卡标注的值校对。组员可以完善刻痕、磨损和配色过渡。会影响比例、交互或地图布局的改动，由浮风与泠朔复核。角色沿用已确认的概念图；建筑和文化资产的参照与地图、史料记录一起审阅。

## 首件制作卡 · 码头木箱 3D-FUR-005

**用途。** 1556 水乡码头装卸点的摆放道具。试行尺寸建议宽 0.45H × 高 0.30H × 深 0.35H。1H 为角色身高参照，实际 Blockbench 与 Dora 的导出换算由首件实测。尺寸先在角色旁比对，再写入任务卡。

**结构。** 主体由厚度可见的箱板、略收进边缘的角木和贴地短底枕组成。箱盖单独分组，盖沿压在箱口上。静态版按盖合状态摆放。试验开盖时可另存独立盖件，让它向上提离，或在专用试件中由接入人做转轴定位。表面接缝用浅深变化与细小错层表现。

**精致小体素画法。** 顶面保留干净轮廓，边角可有少量细小阶梯和方向明确的磨损。角木收窄，层次集中在箱口、板厚和脚部。木纹沿板走，短长与稀密有变化；保留大面积稳定的温棕底色。码头潮气可在下沿做少量压暗。斜俯视先读到箱盖、侧壁和落地体积，近景再读到板缝、木纤维和小缺角。

**参照板审图记录。** 浮风确认木箱 v02 的立体小体素风格。把箱盖厚度、角部方阶和底枕作为建模参照。尺寸以制作卡和 Dora 实测为准。完整斜俯视图及其他试件预览见下文。

**交付。** 提供同版本的 BBMODEL、GLB、正面/侧面/斜俯视预览和报告。原点在底面中心。Dora 里核对贴地、比例、朝向、贴图和日常镜头的轮廓。材质与遮挡通过后才作为组员样板。详细流程见[组员 3D 建模与交付流程](3D_MODELING_WORKFLOW.md)。

## 资产清单逐类选一个

每行对应[资产总目录](3D_ASSET_CATALOG.md)的一个类别。选择用于试验和拆解工作量。动画、特效与 UI 类交相应素材和运行验证。

| 类别 | 代表样件 | 结构重点与运动方式 |
| --- | --- | --- |
| 人物 | 3D-CHR-001 顾溯川完整角色 | 复用现有角色；头身、衣料、发带与配饰；蒙皮骨骼 |
| 重要及普通 NPC | 3D-NPC-005 老船家 | 体型、帽服和袖口先审剪影；日常手势用居民骨架候选 |
| 友军 | 3D-SOL-003 刀盾兵 | 先验士兵轮廓和队列辨识；人物蒙皮，装备通过手部挂点跟随 |
| 敌军 | 3D-ENM-001 基础敌方近战兵 | 人物蒙皮；同远景机位检查能否辨认阵营轮廓 |
| 住宅 | 3D-RES-001 普通独栋民居 | 静态地基、墙、屋顶和门窗分件；屋顶独立显隐，门轴按交互接入 |
| 街市 | 3D-COM-002 摊棚 | 棚顶、撑柱、摊台分件；静态模块；近看检查棚下与背面 |
| 宗祠 | 3D-HAL-001 王氏宗祠 | 台基、厅身和瓦顶分件；静态；形制与文字随史料和设计复核 |
| 生产设施 | 3D-PRD-003 农具棚 | 棚架、储物位分件；静态；核对柱脚和通道空间 |
| 军事设施 | 3D-MIL-002 临时哨棚 | 棚体、柱与平台可拆；静态；先做独立比例样件 |
| 城防 | 3D-FRT-001 城墙模块 | 先做一节直墙灰模；静态拼接；后续筑堡阶段单独审尺寸 |
| 地形 | 3D-TER-004 高低地形 | 用一段小坡测试连续地面；静态网格加独立碰撞 |
| 水系 | 3D-WAT-003 石砌河岸 | 岸段、转角、水位线；静态网格；检查两段拼接 |
| 植被 | 3D-VEG-007 芦苇 | 单簇茎、叶、穗；先验静态，风动可试材质或茎根转动 |
| 道路与桥梁 | 3D-ROD-005 石阶 | 台阶与平台分件；静态外观；通行由独立碰撞验证 |
| 家具 | 3D-FUR-005 木箱 | 箱体、盖、底枕；静态优先，开盖可单独驱动盖件 |
| 工具 | 3D-TOL-005 铁锤 | 锤头与木柄为同一刚体；给握持参照点，可跟随手骨挂点 |
| 武器装备 | 3D-WPN-007 盾牌 | 盾面、边缘和背面握点；刚体挂载；随手臂移动 |
| 交通运输 | 3D-TRN-001 小型木船 | 船体与桨分件；船整体移动，桨按支点转动 |
| 生活道具 | 3D-DAY-003 竹筐 | 筐口、筐身与提手；静态；编织纹理与真实开口分别检查 |
| 文化道具 | 3D-CUL-001 宗祠牌匾 | 牌体、框缘和文字留位；静态；题字以审核稿为准 |
| 战场道具 | 3D-BAT-001 防线木栅 | 一段直段试件；静态拼接，碰撞独立配置 |
| 战斗效果 | 3D-FXC-002 命中格挡 | 短促火花及触发位置；粒子测试 |
| 环境效果 | 3D-FXE-001 水波涟漪 | 波纹形状、淡入淡出与触水位置；材质或粒子测试 |
| 时空效果 | 3D-FXT-001 残时玉激活 | 青玉微光的范围和衰减；材质时序，与佩饰模型配套 |
| 人物动画 | 3D-ANH-002 行走 | 复用角色骨骼；原地循环，验步态、接地和移动速度配合 |
| 战斗动画 | 3D-ANC-005 闪避 | 复用角色骨骼；验起势、回稳和动作位移与游戏控制的配合 |
| 互动动画 | 3D-ANI-002 开关门 | 只测单扇门和一侧门轴；门扇为刚体，碰撞状态随开关切换 |
| 民俗演出 | 3D-ANF-001 拼字龙灯 | 先做三节灰模测连接；根据节段跟随效果选节点链或角色骨架方案 |
| 第一人称辅助 | 3D-FPS-002 第一人称武器挂点 | 测手部挂点坐标和朝向；随手部运动，近看检查穿插 |
| 指挥辅助 | 3D-RTS-001 小队兵种标记 | 小尺寸 UI 图标；测试指挥远景可读性 |

## 第一轮实测五条路径

安排在一张独立 Dora 测试场景。每个样件只验证关键行为，统一记下 Dora 版本、文件版本、操作和实际现象。逐类选样表供后续派工使用。

| 路径 | 样件 | 一条实机验收 |
| --- | --- | --- |
| 静态模型 | 木箱 | `Model3D` 加载 GLB，木箱贴地，日常镜头和近景都能辨认材质与轮廓 |
| 刚体部件动画 | 单扇门 | 门扇围绕门轴开合，门框固定，开关前后分别核对角色通行 |
| 刚体挂点 | 铁锤 | 铁锤随手腕移动，握柄落入掌心，侧视检查空隙和穿插 |
| 蒙皮骨骼 | 现有顾溯川 GLB | 播放 `Walk` 与 `Grip`，检查踝、膝、腕和配饰跟随，记录滑步或穿插 |
| 材质或粒子 | 水波涟漪 | 水面局部涟漪随触发出现并消退，检查大小、时长与远景可见性 |

glTF 2.0 的节点动画可直接驱动节点的位移、旋转或缩放。现有 YC-011A 测试文件中的 `wood.glb` 无蒙皮、无动作，`figure.glb` 无蒙皮、带四段动作。顾溯川的 `GuSuchuan-actions.glb` 有 33 个关节和五段动作。这次核对了文件结构。上表的五条样件路线分别以实际 Dora 播放、挂载或渲染结果为准。[glTF 2.0 动画规范](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#animations) · [Dora 模型与动画教程](https://dora-ssr.net/docs/tutorial/Three%20D%20Game%20Development/add-models-and-animation/)

## 试件参照图与生成记录

四份均由内置 imagegen 制作。门和铁锤各以同一物件的早期草图作为编辑目标，以浮风确认的木箱图作为风格参照。水波涟漪以文字生成四阶段预览。

| 图片 | 审图状态 | SHA-256 |
| --- | --- | --- |
| [木箱](../asset_records/images/3D-FUR-005_REF_v02_20261127.png) | 浮风确认风格，用作小件参照 | `f4ba76f4b3eabbee4a880f83feb1fb353cc5041261b4fd8e930bdf91e1fc4904` |
| [单扇门](../asset_records/images/3D-ANI-002_REF_DRAFT_v01_20261127.png) | 候选。斜俯视、正面闭合与左轴开启 | `40cddaa6b756158808683b88b3d028ad4d7a2c44fbfc82bceb3f0e5fe124fbd2` |
| [铁锤](../asset_records/images/3D-TOL-005_REF_DRAFT_v01_20261127.png) | 候选。锤头、柄端和持握区 | `1d772a348bd4307fb75c5c3d1312af2c0cc07942e92358ffab674befaf6fb302` |
| [水波涟漪](../asset_records/images/3D-FXE-001_REF_DRAFT_v01_20261127.png) | 候选。四阶段效果时序 | `2e449d498d2b7bdad0f9c335725f0e1a7919fe58c8944087c9f2700d13deee5b` |

<details>
<summary>木箱生成提示词</summary>

```text
Create a single visual style test of ONE closed cargo crate for an original 1556 Jiangnan canal-village game, 守望·永昌. One object, one fixed high oblique three-quarter camera, looking down about 35–40 degrees, clearly seeing the lid, broad front and right side. Background plain matte pale warm gray with a soft contact shadow. The entire crate centered with generous breathing room. No panels, text, arrows, people or scenery.

The crate is a beautiful, visibly THREE-DIMENSIONAL SMALL-VOXEL model made of actual square-edged cuboid geometry. The small voxel stairs must be visible even in a thumbnail. Imagine a grid approximately 24 units wide, 16 high and 19 deep. Use larger connected cuboids for main wooden plank masses and well-judged small one- and two-voxel offsets for the silhouette and exposed joinery. Make the tops and sides of individual step volumes visible in the lighting. No bevel smoothing, rounded edges, smooth continuous wood grain, brushed PBR, photographic wood noise, or texture that tries to fake depth on a flat surface. No Minecraft-style uniform coarse pixel checker pattern or thick full-height girdle / cartoon corner frame.

Object design: a squat hand-built plain crate, warm mid-brown chestnut wood, flat lift-off lid with three boards, discernible one-to-two-voxel visible lid thickness over a darker stepped lip. Narrow corner battens from fitted cuboids, each front and side roughly three stacked horizontal wall planks. The far corner of the lid has a deliberate one-voxel chipped notch, the nearest corner of the stepped rim and the plank ends show recognizable square geometric steps. Two slimmer little skids reach the floor, forming distinct dark air gaps under the box. Broad faces chiefly use warm chestnut and muted ochre. Use only a few block-shaped patches of pigment to suggest wood along the direction of the plank, with clean quiet negative space on the main faces. Dark umber gaps, subtle lighter top faces and shaded side faces, warm directional studio illumination, restrained ambient occlusion. Overall art is the stylized small physical 3D pixel-block aesthetic of a carefully crafted voxel game object with tactility and depth. Precise form, graphic color separation, strong silhouette. No metal fittings or modern hardware.
```

</details>

<details>
<summary>单扇门生成提示词</summary>

```text
Edit the first image, the door modeling reference. Preserve a single modest vernacular timber door in an isolated 1556 Jiangnan historical game construction study, with one wooden leaf, two upright posts, slim lintel and a low bluish gray stone threshold. Keep the clearly left-hand vertical pivot and a small dark squared shape ring pull near the right edge. Preserve the same closed/off-axis open geometries at different camera positions and states in three clearly separated panels, with a large closed high-oblique game-camera view, closed front view and open high-oblique view around 70 degrees. All three views must show the same exact door, opening dimensions, latch side, plank count and shutter frame. Completely rebuild visual style to be readable voxel geometry like the approved crate. Four overlapping vertical warm chestnut plank masses with just a few stepped cuboid end offsets and slightly lighter face patches. Lintel and door edges layered in shallow squared steps. Threshold made of three or four low squared ash-gray stone blocks with a tiny chipped corner. Fine voxel detail must be deliberate: show the square thickness of the leaf at the opening and a simple compact pivot column immediately along the hinge side, no glossy cylindrical modern hinge hardware. Use the second image, the approved voxel wooden crate, as a strict STYLE reference only. No crate in the output. Match its readable visible 3D small-block geometry, square silhouettes and stair-step edges that survive being shrunk to gameplay scale, broad calm color blocks and restrained textures, and quiet warm gray studio light. Actual cubic faces, angular occlusion between layers, distinct light on top versus side of each step. The resulting object is made visually from fitted rectangular voxel volumes, each notch or chamfer resolves into one or two explicit cubic steps, no smooth bevels, no tubes with continuous round edges, no noise or smooth wood grain, no tiny near-photoreal surface patina. Brightness and form readable at a 35-degree fixed elevated camera. Same stylization as an original polished fine-grain voxel indie game, not uniform noisy block-kit texture. No text, arrows, branding, people or background props.
```

</details>

<details>
<summary>铁锤生成提示词</summary>

```text
Edit the first image, the reference for a short-handled historical village blacksmith hammer, for a 1556 Jiangnan indie game; preserve its plain compact head and modest short handle, no other tools or scenes. Redesign its material and form as many readable cubic steps in the art style of the provided crate. One large diagonal three-quarter view, with matching front profile and head-end geometry to the right in smaller secondary panels; identical hammer in each view. The iron head is a relatively squat straight graphite steel block with short stepped corners. In a three-quarter view, the edge may have two tiny square cuts each showing a different illuminated face. The matte metal has broad coal gray faces and just a few lighter square edge wear marks. The wood grip is a slightly tapered stack of square cuboids with a clear two-step squared end cap, warm two-tone amber-brown, one or two small square markings along the grain direction. The distinct square facets and cube steps should read even when zoomed out, never smooth into a turned or rounded shaft. Studio render of a stylized 3D game asset, not fine grained photographic wood or metal. Use the second image, the approved voxel wooden crate, as a strict STYLE reference only. No crate in the output. Match its readable visible 3D small-block geometry, square silhouettes and stair-step edges that survive being shrunk to gameplay scale, broad calm color blocks and restrained textures, and quiet warm gray studio light. Actual cubic faces, angular occlusion between layers, distinct light on top versus side of each step. The resulting object is made visually from fitted rectangular voxel volumes, each notch or chamfer resolves into one or two explicit cubic steps, no smooth bevels, no tubes with continuous round edges, no noise or smooth wood grain, no tiny near-photoreal surface patina. Brightness and form readable at a 35-degree fixed elevated camera. Same stylization as an original polished fine-grain voxel indie game, not uniform noisy block-kit texture. No text, arrows, branding, people or background props.
```

</details>

<details>
<summary>水波涟漪生成提示词</summary>

```text
Create one reference board for a very small, short water ripple in a stylized 1556 Jiangnan canal-village small-voxel game 守望·永昌. A four-stage storyboard, row-major 2×2, consistent 35-degree elevated three-quarter camera, water hue, size, distant neutral light and ripple center held fixed in each panel. The entire frame of each panel is just quiet opaque muted blue-jade canal surface with simplified larger flat shades, no banks, characters, blocks standing above the water, or scenery. Top-left one small central blocky dot disturbs water and an incomplete tiny halo begins. Top-right the same halo expands in square-edged, pixellated shallow angular pieces, distinctly readable at game size, with a thin pale jade front edge. Bottom-left other than a larger soft ring breaking into several small precisely spaced rectangular dashes, keep the surface calm. Bottom-right ring dispersed, only two very subtle square-edged residual dashes on the water. In each active stage, imply water depth with a pair of a thin bright top band and adjacent darker one-cell side face in the near portion, physically shallow cubic color steps, restrained. Material/particle animation guide, no giant block ring sculptures or photoreal caustics. The style uses small visible volumetric voxel forms and a compact palette of bold-but-quiet matte color faces, no continuous curves, glossy film, white glow, high frequency Minecraft-like checker texture, diagrams, captions, or logos. Four neatly separated clean panels with a fine neutral gutter.
```

</details>
