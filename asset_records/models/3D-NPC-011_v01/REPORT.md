# 3D-NPC-011 老人母体 · R1 装配与 Dora 验收 v01

TEAM-ASSET-001-A · P1 · Issue #1 · **待复核**。柯（Octidote）负责，泠朔复核，浮风最终验收。仓库 v01 对应获批不持杖 r01。

![Dora 同尺度站姿](PREVIEW.png)

第一章 P1。由同一聊天批准的四张 r01 分板、男女不持杖灰模和正式像素贴图装配而成。两套分件及拟合骨架独立保留。

[Dora 站姿与慢走实机演示](evidence\dora-elder-r01/DORA_DEMO.mp4) · [同尺度站姿](PREVIEW.png) · [向前慢走](evidence\dora-elder-r01/frames/PREVIEW_WALK_LATE.png)

| 候选 | 可编辑装配源 | 运行候选 | 装配与骨轴 |
| --- | --- | --- | --- |
| 老人男 | [BBMODEL](variants/elder_man/3D-NPC-011M_v01.bbmodel) | [GLB](variants/elder_man/3D-NPC-011M_v01.glb) | [装配记录](variants/elder_man/assembly_qa.json) · [拟合差异](variants/elder_man/rig_delta.json) |
| 老人女 | [BBMODEL](variants/elder_woman/3D-NPC-011F_v01.bbmodel) | [GLB](variants/elder_woman/3D-NPC-011F_v01.glb) | [装配记录](variants/elder_woman/assembly_qa.json) · [拟合差异](variants/elder_woman/rig_delta.json) |

## R1 装配

每套六个槽位，包含 model.bbmodel、albedo.png 和 module.json。男版使用 yc-core-fit-011m-r01 和 yc-npc-011m-r01，女版使用 yc-core-fit-011f-r01 和 yc-npc-011f-r01。各自沿用获批枢轴、R1 的 27 个标准骨名、父级和局部轴。两套工作副本只改装配工具的骨架与体型 ID 配对断言。

| 槽位 | 男版 | 女版 |
| --- | --- | --- |
| 身体 | [body](modules/npc011m_body/1/module.json) | [body](modules/npc011f_body/1/module.json) |
| 头脸 | [head](modules/npc011m_head/1/module.json) | [head](modules/npc011f_head/1/module.json) |
| 束发 | [hair](modules/npc011m_hair/1/module.json) | [hair](modules/npc011f_hair/1/module.json) |
| 衣装 | [outfit](modules/npc011m_outfit/1/module.json) | [outfit](modules/npc011f_outfit/1/module.json) |
| 布鞋 | [shoes](modules/npc011m_shoes/1/module.json) | [shoes](modules/npc011f_shoes/1/module.json) |
| 腰带 | [belt](modules/npc011m_belt/1/module.json) | [belt](modules/npc011f_belt/1/module.json) |

12 个模块 lint 通过，两套显式选版 build 通过。各装配图集 256 × 512。男版 518 个方块与 3,108 个面，女版 508 个方块与 3,048 个面。所有面与获批像素贴图逐像素一致，真实部件的几何和挂骨关系逐项一致。每套只移除 13 个有对应真实部件遮盖的内部覆盖样块，保留颈、手、鞋口可见脚踝及骨盆底层。模块互换须按各自体型重新验覆盖。[男版覆盖清单](variants/elder_man/packing.json) · [女版覆盖清单](variants/elder_woman/packing.json)

两套 Blockbench 5.2.2 校验均为 0 错误、0 警告。男版灰须、低短束和女版低髻仍可独立编辑。装配后的衣摆跟随与灰模一致，慢走姿势保留原先内部搭接。极限屈膝、坐姿和持杖属于后续候选。[男版站姿](variants/elder_man/previews/STAND.png) · [男版慢走](variants/elder_man/previews/WALK.png) · [女版站姿](variants/elder_woman/previews/STAND.png) · [女版慢走](variants/elder_woman/previews/WALK.png)

## GLB 与独立试景

两份 GLB 均为 27 关节、单网格、单 primitive、单材质。离线从只有 GLB 的目录读回，核对逆绑定和近邻采样，内嵌 PNG 与装配图集逐像素一致。Walk 保留获批 SlowWalk 关键帧，调整名称和装配骨架 UUID。新增轻微呼吸 Idle 与对话点头 Talk。本次 Dora 播放通过三项，录像取站姿待机和向前慢走。

| 口径 | 老人男 | 老人女 |
| --- | ---: | ---: |
| 穿着站姿 W×H×D（BB） | 11.400 × 31.450 × 7.190 | 11.180 × 28.350 × 7.190 |
| Dora 试景高度 | 0.938246 H | 0.845764 H |
| Dora 站姿最低鞋底 | 0 H（精度内） | 0 H（精度内） |
| 慢走周期 | 1.68 秒 | 1.80 秒 |
| GLB 慢走支撑鞋底最大绝对偏差（BB） | 0.000159 | 0.000146 |
| 试景前进速度 | 0.06844 H/s | 0.05613 H/s |
| 录像末帧实际前进位移 | 0.48818 H | 0.40041 H |

Dora 1.10.2.7 对两份模型统一使用 16 / 33.520 的缩放，按 SHR-004 成人穿着标尺呈现 3.10 BB 的身高差。两人同一地面 Y=0，源朝向 −Z，展示节点绕 Y 转 180° 到 +Z。站姿镜头正对两人，慢走镜头轻微透视。场景给循环动画配以 +Z 位移，速度按各自支撑段踝的行程换算。正式导航、运行时足底锁定、碰撞、挂点和正式路径为 TBD。两份 GLB 的脚底轨迹为离线蒙皮采样，实际向前位移来自 Dora 日志。

录像 10.5 秒，1280 × 720，24 fps。Dora 抓取 252 帧，成片使用 251 张不同实机帧，叠加两段说明。试景模型、录像和独立交付的 GLB 哈希已核对。[实机记录](evidence\dora-elder-r01/DORA_RUNTIME.json) · [引擎日志](evidence\dora-elder-r01/DORA_ENGINE.txt) · [独立试景入口](evidence\dora-elder-r01/scene/init.lua) · [男版 GLB 检查](variants/elder_man/GLB_QA.json) · [女版 GLB 检查](variants/elder_woman/GLB_QA.json)

## 来源与复装

随附两套拟合模板和复装说明，基线为 ff9f24448f8e667666e39ee1445dc80d47713c8c。分别运行各副本 tools/lint.py 与 tools/build.py，模块版本顺序见 assembly_qa.json。装配后保留交付 BBMODEL 的动作再导出。台面来自同项目独立试景，刻线为本轮展示用。获批参照原件、角色设计卡与逐图提示词随附。本目录用于团队审阅。

[源图及提示词](REFERENCE_PROMPT.md) · [审图记录](APPROVAL.md) · [SHR-004 同口径测量](SHR004_MEASUREMENTS.json) · [全包校验](SHA256SUMS.txt)

[独立模块目录](modules/README.md) · [拟合与复装](r1_fit/README.md) · [Dora 试景说明](evidence\dora-elder-r01/REPORT.md) · [来源与授权](PROVENANCE.md)
