# 资产总索引

所有资产以唯一ID管理。文件名不得只使用“最终版”“新版本”等模糊名称。更新资产时递增版本号，旧版本保留。

| 资产ID | 名称 | 类型 | 文件路径 | 制作方式 | 状态 |
|---|---|---|---|---|---|
| AUD-001 | 码头清晨环境音 v0.2 / v0.1 | Ambience | assets/audio/ambience/AUD-001_dock_morning_ambience_v02.wav；v0.1 归档于 assets/audio/ambience/AUD-001_dock_morning_ambience_v01.wav | Python 程序化合成 | v0.2 待试听及游戏内验收；v0.1 已有初听反馈 |
| SHOT-001 | YC-000A 最小场景验证 v01 | 截图 | asset_records/screenshots/SHOT-001_YC000A_scene-validation_v01_20261125.png | Dora 原生帧捕获 | 已验收归档 |
| ENV-001 | 水乡风格验证图层 v03 / v02 / v01 | ENV | assets/yc-001a-v03/；历史图层见 ENV-001.md | 程序化渲染 | v03 已实跑，比例与镜头待确认 |
| CHAR-001 | 码头行者占位 Sprite v03 / v01 | CHAR | assets/yc-001a-v03/CHAR-001_quay-traveller_v03.png；原始角色位于 assets/yc-001a/ | 小体素程序化换色 | 三档对照已实拍 |
| SHOT-002 | YC-001A 2.5D 风格验证 v02 / v01 | 截图 | asset_records/screenshots/SHOT-002_YC001A_style-validation_v02_20261125.png；v01 保留于 asset_records/screenshots/SHOT-002_YC001A_style-validation_v01_20261125.png | Dora 原生帧捕获 | 已核对归档 |
| REF-001 | 精致小体素水乡视觉参照 | Image Reference | asset_records/images/REF-001_voxel-water-town.jpg | ChatGPT ImageGen（轻量预览图） | 已归档，供YC-001A使用 |
| SHOT-003 | YC-001A v03 视觉及比例对照 | 截图 | asset_records/screenshots/SHOT-003_YC001A_style-validation_v03_20261125.png；同镜头及三档见截图日志 | Dora 原生帧捕获 | 已核验归档 |
| SHOT-004 | YC-002A 三档实际分辨率验证 | 截图 | `asset_records/screenshots/SHOT-004_YC002A_QHD-native_v01_20261125.png`、`asset_records/screenshots/SHOT-004_YC002A_FHD-native_v01_20261125.png`、`asset_records/screenshots/SHOT-004_YC002A_HD-native_v01_20261125.png` | Dora 原生帧缓冲无损转码 | QHD / FHD / HD 实跑核验 |
| SHOT-005 | YC-002B 正式显示设置与安全切换 | 截图 | `asset_records/screenshots/SHOT-005_YC002B_QHD-countdown_v01_20261125.png`、`asset_records/screenshots/SHOT-005_YC002B_FHD-confirmed_v01_20261125.png`、`asset_records/screenshots/SHOT-005_YC002B_HD-confirmed_v01_20261125.png` | Dora SSR 1.10.2.10 原生帧缓冲无损转码 | 三档实跑核验，浮风与泠朔待复审 |
| SHOT-006 | YC-003A 1556 水乡场景骨架 Draft | 截图 | `asset_records/screenshots/SHOT-006_YC003A_chapter01-draft-HD_v01_20261125.png`、`asset_records/screenshots/SHOT-006_YC003A_chapter01-draft-FHD_v01_20261125.png`、`asset_records/screenshots/SHOT-006_YC003A_chapter01-draft-QHD_v01_20261125.png` | Dora SSR 1.10.2.10 原生帧缓冲无损转码 | 三档实跑，正式布局待评审 |
| SHOT-007 | YC-004A 1556 白盒全景（HD／FHD／QHD） | C · Dora 实机 | [HD](screenshots/SHOT-007_YC004A_1556-whitebox_HD_v01_20261125.png) · [FHD](screenshots/SHOT-007_YC004A_1556-whitebox_FHD_v01_20261125.png) · [QHD](screenshots/SHOT-007_YC004A_1556-whitebox_QHD_v01_20261125.png) | Dora 主帧缓冲 TGA 无损转 PNG | 三档实跑，待复核 |
| SHOT-008 | YC-004A 码头—街市—主桥 | C · Dora 实机 | [PNG](screenshots/SHOT-008_YC004A_dock-market-main-bridge_FHD_v01_20261125.png) · [原 TGA](screenshots/YC-004A-native/SHOT-008_YC004A_dock-market-main-bridge_FHD_v01_20261125.tga) | Dora 主帧缓冲 TGA 无损转 PNG | 本机实跑，待复核 |
| SHOT-009 | YC-004A 宗祠—铁匠铺—校场 | C · Dora 实机 | [PNG](screenshots/SHOT-009_YC004A_ancestral-smith-yard_FHD_v01_20261125.png) · [原 TGA](screenshots/YC-004A-native/SHOT-009_YC004A_ancestral-smith-yard_FHD_v01_20261125.tga) | Dora 主帧缓冲 TGA 无损转 PNG | 本机实跑，待复核 |
| SHOT-010 | YC-004A 全景＋未来规划 | C · Dora 实机 | [PNG](screenshots/SHOT-010_YC004A_future-planning_FHD_v01_20261125.png) · [原 TGA](screenshots/YC-004A-native/SHOT-010_YC004A_future-planning_FHD_v01_20261125.tga) | Dora 主帧缓冲 TGA 无损转 PNG | 本机实跑，待复核 |
| MAP-001 | 1556 水乡地图审阅图 v01 | A · 技术数据图 | `asset_records/maps/MAP-001_YC003A_1556_draft-review_v01_20261125.png` · [制作记录](maps/MAP-001.md) | Python/Pillow 读取 YC-003A Draft 后绘制 | 未冻结，待审阅 |
| IMG-001 | 1556 水乡码头清晨 v01 | B · 概念氛围图 | `asset_records/images/IMG-001_1556_waterfront-dawn-concept_v01_20261125.png` · [制作记录](images/IMG-001.md) | Codex 内置 ImageGen 原图 | 氛围候选，待审阅 |
| MAP-002 | 第一章游戏化地图布局 v1.2 | A · 技术/设计布局图 | `asset_records/maps/MAP-002_YC01_gameplay-layout_v02.svg` + `.png` · [制作记录](maps/MAP-002.md) | SVG矢量绘制 + Edge Headless渲染 | Draft，待浮风审阅；v01保留 |
| MAP-003 | 第一章区域框定与空间关系 v02 / v01 | A · 技术/设计布局图 | [v02 总图 PNG](maps/MAP-003_YC01_zoning-layout_v02.png) · [v02 空间关系 PNG](maps/MAP-003_YC01_spatial-skeleton_v02.png) · [v02 SVG、源和校验](maps/MAP-003_v02.md) · [v01 档案](maps/MAP-003.md) | Python 同源矢量绘制 + Edge Headless 渲染 | v02 技术复核通过，布局待浮风审批；粮草运输口方案 A 待确认；v01 保留 |
| ENV-002 | 1556 水乡聚落视觉白盒 v02 | Dora 程序化场景与居民占位 | [制作记录、源文件和参数](images/ENV-002.md) | Dora DrawNode、Lua、Python 3.12.10 | 技术回归通过，待视觉验收 |
| SHOT-011 | YC-004B 白盒全景 HD / FHD / QHD | C · Dora 原生截图 | [HD](screenshots/SHOT-011_YC004B_1556-visual-whitebox_HD_v02_20261126.png) · [FHD](screenshots/SHOT-011_YC004B_1556-visual-whitebox_FHD_v02_20261126.png) · [QHD](screenshots/SHOT-011_YC004B_1556-visual-whitebox_QHD_v02_20261126.png) | Dora 主帧缓冲 TGA → PNG | 像素与技术核对通过，待复核 |
| SHOT-012 | YC-004B 码头、街市和主桥 | C · Dora 原生截图 | [FHD](screenshots/SHOT-012_YC004B_dock-market-main-bridge_FHD_v02_20261126.png) | Dora 主帧缓冲 TGA → PNG | 像素与技术核对通过，待复核 |
| SHOT-013 | YC-004B 宗祠与民居院落 | C · Dora 原生截图 | [FHD](screenshots/SHOT-013_YC004B_ancestral-residential-courts_FHD_v02_20261126.png) | Dora 主帧缓冲 TGA → PNG | 像素与技术核对通过，待复核 |
| SHOT-014 | YC-004B 街市棚摊与生活细节 | C · Dora 原生截图 | [FHD](screenshots/SHOT-014_YC004B_market-stalls-and-life_FHD_v02_20261126.png) | Dora 主帧缓冲 TGA → PNG | 像素与技术核对通过，待复核 |
| SHOT-015 | YC-004B 铁匠铺、校场和粮仓 | C · Dora 原生截图 | [FHD](screenshots/SHOT-015_YC004B_smith-yard-granary_FHD_v02_20261126.png) | Dora 主帧缓冲 TGA → PNG | 像素与技术核对通过，待复核 |
| SHOT-016 | YC-004B 区域、规划和居民叠层 | C · Dora 原生截图 | [FHD](screenshots/SHOT-016_YC004B_planning-and-debug_FHD_v02_20261126.png) · [原始 TGA 与校验](../tasks/YC-004B/REPORT.md) | Dora 主帧缓冲 TGA → PNG | 像素与技术核对通过，待复核 |
| SHOT-017 | 码头出生跟随 FHD | C · Dora 原生截图 | [原图](screenshots/SHOT-017_YC004C_dock-follow_FHD_v01_20261126.png) | Dora TGA → PNG | 画面已核对，待复核 |
| SHOT-018 | 街市／主桥跟随 FHD | C · Dora 原生截图 | [原图](screenshots/SHOT-018_YC004C_market-main-bridge-follow_FHD_v01_20261126.png) | Dora TGA → PNG | 路线与帧已核对 |
| SHOT-019 | 宗祠跟随 FHD | C · Dora 原生截图 | [原图](screenshots/SHOT-019_YC004C_ancestral-hall-follow_FHD_v01_20261126.png) | Dora TGA → PNG | 画面已核对，待复核 |
| SHOT-020 | 主桥头同点三档 | C · Dora 原生截图 | [HD](screenshots/SHOT-020_YC004C_same-point-follow_HD_v01_20261126.png) · [FHD](screenshots/SHOT-020_YC004C_same-point-follow_FHD_v01_20261126.png) · [QHD](screenshots/SHOT-020_YC004C_same-point-follow_QHD_v01_20261126.png) | Dora TGA → PNG、原生像素测量 | 三档实测通过 |
| SHOT-021 | 角色与屋顶像素测量 | C · Dora 原生截图与独立测量标注 | [原图](screenshots/SHOT-021_YC004C_player-roof-measurement_FHD_v01_20261126.png) · [标注版](screenshots/SHOT-021_YC004C_player-roof-measurement_FHD_v01_20261126_annotated.png) | Dora TGA → PNG、Pillow 标注 | 原图与标注独立 |
| SHOT-022 | 总览与局部近景对照 | C · Dora 原生截图 | [码头总览](screenshots/SHOT-022_YC004C_dock-overview_FHD_v01_20261126.png) · [码头近景](screenshots/SHOT-022_YC004C_dock-detail_FHD_v01_20261126.png) · [宗祠近景](screenshots/SHOT-022_YC004C_ancestral-hall-detail_FHD_v01_20261126.png) | Dora TGA → PNG | 模式已实测，跟随对照见 017 |
| SHOT-023 | 宗祠背侧原遮挡／修订 | C · Dora 原生截图 | [原状 FHD](screenshots/SHOT-023_YC004CR1_ancestral-back-before_FHD_v01_20261126.png) · [R1 FHD](screenshots/SHOT-023_YC004CR1_ancestral-back-after_FHD_v01_20261126.png) · [HD](screenshots/SHOT-023_YC004CR1_ancestral-back-after_HD_v01_20261126.png) · [QHD](screenshots/SHOT-023_YC004CR1_ancestral-back-after_QHD_v01_20261126.png) | Dora TGA → PNG、同机位像素差 | 三档实测通过，待复核 |
| SHOT-024 | 民居背巷和窄巷 | C · Dora 原生截图 | [民居一](screenshots/SHOT-024_YC004CR1_north-house-one-back_FHD_v01_20261126.png) · [民居二](screenshots/SHOT-024_YC004CR1_north-house-two-back_FHD_v01_20261126.png) · [窄巷](screenshots/SHOT-024_YC004CR1_north-house-narrow-alley_FHD_v01_20261126.png) | Dora TGA → PNG | 已核对局部淡出和正常遮挡 |
| SHOT-025 | 乔木树冠前后 | C · Dora 原生截图 | [原状](screenshots/SHOT-025_YC004CR1_elm-canopy-before_FHD_v01_20261126.png) · [局部淡出](screenshots/SHOT-025_YC004CR1_elm-canopy-after_FHD_v01_20261126.png) | Dora TGA → PNG、树干像素核对 | 树冠切换实测通过 |
| SHOT-026 | 码头 Follow 与顶部 HUD | C · Dora 原生截图 | [原构图](screenshots/SHOT-026_YC004CR1_dock-hud-before_FHD_v01_20261126.png) · [安全构图](screenshots/SHOT-026_YC004CR1_dock-hud-safe-follow_FHD_v01_20261126.png) | Dora TGA → PNG、地标像素框 | 四栋屋顶移出 HUD |
| SHOT-027 | 码头 Detail 构图 | C · Dora 原生截图 | [原生 FHD](screenshots/SHOT-027_YC004CR1_dock-detail-crop_FHD_v01_20261126.png) | Dora TGA → PNG | 近岸平台、船与角色在画面内 |
| SHOT-028 | 主桥与宗祠正面控制样本 | C · Dora 原生截图 | [主桥基准](screenshots/SHOT-028_YC004CR1_south-bridge-control_FHD_v01_20261126.png) · [宗祠正面](screenshots/SHOT-028_YC004CR1_ancestral-front-control_FHD_v01_20261126.png) | Dora TGA → PNG | 同点像素基准及无误淡出通过 |
| SHOT-029 | 宗祠背侧局部遮挡修订 | C · Dora 原生截图 | [R1 同机位](screenshots/SHOT-029_YC004CR2_ancestral-back-r1-comparison_FHD_v01_20261126.png) · [R2 HD](screenshots/SHOT-029_YC004CR2_ancestral-back-r2_HD_v01_20261126.png) · [R2 FHD](screenshots/SHOT-029_YC004CR2_ancestral-back-r2_FHD_v01_20261126.png) · [R2 QHD](screenshots/SHOT-029_YC004CR2_ancestral-back-r2_QHD_v01_20261126.png) | Dora SSR 1.10.2 原生 TGA、同尺寸 PNG、[测量与哈希](../tasks/YC-004C-R2/REPORT.md) | 三档运行通过，待视觉验收 |
| SHOT-030 | 民居背巷与两屋窄巷 | C · Dora 原生截图 | [民居一](screenshots/SHOT-030_YC004CR2_north-house-one-cutaway_FHD_v01_20261126.png) · [民居二](screenshots/SHOT-030_YC004CR2_north-house-two-cutaway_FHD_v01_20261126.png) · [窄巷](screenshots/SHOT-030_YC004CR2_north-house-narrow-alley_FHD_v01_20261126.png) | 同点脚底与遮挡测量 | 真实角色可定位，额外提示关闭 |
| SHOT-031 | 乔木与柳树树冠 | C · Dora 原生截图 | [乔木](screenshots/SHOT-031_YC004CR2_elm-canopy_FHD_v01_20261126.png) · [柳树](screenshots/SHOT-031_YC004CR2_willow-canopy_FHD_v01_20261126.png) | 树冠分层、树干像素核对 | 局部淡出与恢复通过 |
| SHOT-032 | 码头安全 Follow 与 Detail | C · Dora 原生截图 | [Follow](screenshots/SHOT-032_YC004CR2_dock-safe-follow_FHD_v01_20261126.png) · [Detail](screenshots/SHOT-032_YC004CR2_dock-detail_FHD_v01_20261126.png) | HUD 安全带与地标像素框 | 构图回归通过 |
| SHOT-033 | 南桥头与宗祠正面 | C · Dora 原生截图 | [南桥头](screenshots/SHOT-033_YC004CR2_south-bridge-control_FHD_v01_20261126.png) · [宗祠正面](screenshots/SHOT-033_YC004CR2_ancestral-front-control_FHD_v01_20261126.png) | 无误触发控制、FHD 像素核对 | 相机与南桥头像素基准保持 |
| SHOT-034 | 旧住宅与三档比例候选 | C · Dora 原生截图 | [南桥头原位](screenshots/SHOT-034_YC005A_legacy-south-bridge_FHD_v01_20261126.png) · [低档](screenshots/SHOT-034_YC005A_scale-low_FHD_v01_20261126.png) · [中档](screenshots/SHOT-034_YC005A_scale-mid_FHD_v01_20261126.png) · [高档](screenshots/SHOT-034_YC005A_scale-high_FHD_v01_20261126.png) | 同 zoom、配对像素、完整 TGA 与 SHA-256 | 独立试验，待比例审批 |
| SHOT-035 | 四向立面、门外接近与独立屋脊轴 | C · Dora 原生截图 | [北](screenshots/SHOT-035_YC005A_facing-north_FHD_v01_20261126.png) · [东](screenshots/SHOT-035_YC005A_facing-east_FHD_v01_20261126.png) · [南](screenshots/SHOT-035_YC005A_facing-south_FHD_v01_20261126.png) · [西](screenshots/SHOT-035_YC005A_facing-west_FHD_v01_20261126.png) · [北门剖视](screenshots/SHOT-035_YC005A_approach-north_FHD_v01_20261126.png) · [东门纵脊](screenshots/SHOT-035_YC005A_east-perpendicular-ridge_FHD_v01_20261126.png) | 四门正位、原生采集，详见 [报告](../tasks/YC-005A/REPORT.md) | 12 组实跑通过 |
| SHOT-036 | 真门洞、踏步与人物尺 | C · Dora 原生截图 | [门洞近景](screenshots/SHOT-036_YC005A_door-clearance-detail_FHD_v01_20261126.png) | 原生 FHD，Detail zoom 5.40 | 候选 0.84 × 1.30H |
| SHOT-037 | 宗祠体量及场地总览 | C · Dora 原生截图 | [宗祠近景](screenshots/SHOT-037_YC005A_ancestral-hall-detail_FHD_v01_20261126.png) · [总览](screenshots/SHOT-037_YC005A_lab-overview_FHD_v01_20261126.png) | 原生 FHD，院落、地台与双重屋顶 | 3.65H 演示 |
| SHOT-038 | 同点三档显示 | C · Dora 原生截图 | [HD](screenshots/SHOT-038_YC005A_same-point-follow_HD_v01_20261126.png) · [FHD 见 034](screenshots/SHOT-034_YC005A_scale-mid_FHD_v01_20261126.png) · [QHD](screenshots/SHOT-038_YC005A_same-point-follow_QHD_v01_20261126.png) | 原生客户区、帧缓冲、相机参数 | 三档实跑通过 |
| MAP-004 | 下岸原地块与居民街区样板适配 | A · 可编辑技术平面图 | [PNG](maps/MAP-004_YC005B_south-bank-fit_v01.png) · [SVG](maps/MAP-004_YC005B_south-bank-fit_v01.svg) | [制作记录](maps/MAP-004.md) · 同尺度地块与道路 | 方案待审批 |
| SHOT-039 | 独立街区总览与主街跟随 | C · Dora 原生截图 | [总览](screenshots/SHOT-039_YC005B_block-overview_FHD_v01_20261126.png) · [主街](screenshots/SHOT-039_YC005B_street-follow_FHD_v01_20261126.png) | FHD 原生 TGA 与同尺寸 PNG | 技术验证完成 |
| SHOT-040 | 连续屋檐下的三联排 | C · Dora 原生截图 | [门口](screenshots/SHOT-040_YC005B_row-entrance_FHD_v01_20261126.png) · [室内](screenshots/SHOT-040_YC005B_row-interior_FHD_v01_20261126.png) | FHD 主街与室内真实脚底 | 三门与隔墙实跑 |
| SHOT-041 | 独栋门洞与人—屋尺度 | C · Dora 原生截图 | [Follow](screenshots/SHOT-041_YC005B_detached-follow_FHD_v01_20261126.png) · [Detail](screenshots/SHOT-041_YC005B_detached-detail_FHD_v01_20261126.png) | FHD 像素框及仪器配对帧 | 比例待审 |
| SHOT-042 | 院落与两向入口 | C · Dora 原生截图 | [院心](screenshots/SHOT-042_YC005B_court-inside_FHD_v01_20261126.png) · [东门](screenshots/SHOT-042_YC005B_court-east_FHD_v01_20261126.png) · [西门剖视](screenshots/SHOT-042_YC005B_court-west-cutaway_FHD_v01_20261126.png) | FHD 小院、主屋与侧屋 | 院门及两屋实跑 |
| SHOT-043 | 街区同点三档适配 | C · Dora 原生截图 | [HD](screenshots/SHOT-043_YC005B_same-point-follow_HD_v01_20261126.png) · [FHD 见 039](screenshots/SHOT-039_YC005B_street-follow_FHD_v01_20261126.png) · [QHD](screenshots/SHOT-043_YC005B_same-point-follow_QHD_v01_20261126.png) | HD/FHD/QHD 实际帧缓冲 | 三档通过 |
| SHOT-044 | 临水步道与水面碰撞 | C · Dora 原生截图 | [FHD 止步实拍](screenshots/SHOT-044_YC005B_bank-collision_FHD_v01_20261126.png) | 实际向水面行走，角色被挡 | 模拟岸线验证通过 |
| SHOT-045 | 建筑家族样板街总览 | C · Dora 原生截图 | [FHD 总览](screenshots/SHOT-045_YC006A_study-street-overview_FHD_v01_20261126.png) | 六类结构 · [报告](../tasks/YC-006A/REPORT.md) | 实跑通过，视觉候选待审 |
| SHOT-046 | 三档沿街联排 | C · Dora 原生截图 | [紧凑](screenshots/SHOT-046_YC006A_terrace-tier-1_FHD_v01_20261126.png) · [均衡](screenshots/SHOT-046_YC006A_terrace-tier-2_FHD_v01_20261126.png) · [宽裕](screenshots/SHOT-046_YC006A_terrace-tier-3_FHD_v01_20261126.png) | 同机位、连续檐 · [报告](../tasks/YC-006A/REPORT.md) | 实跑通过，视觉候选待审 |
| SHOT-047 | 三档普通独栋 | C · Dora 原生截图 | [紧凑](screenshots/SHOT-047_YC006A_detached-tier-1_FHD_v01_20261126.png) · [均衡](screenshots/SHOT-047_YC006A_detached-tier-2_FHD_v01_20261126.png) · [宽裕](screenshots/SHOT-047_YC006A_detached-tier-3_FHD_v01_20261126.png) | 同机位、完整真门 · [报告](../tasks/YC-006A/REPORT.md) | 实跑通过，视觉候选待审 |
| SHOT-048 | 三档小院主屋／侧屋 | C · Dora 原生截图 | [紧凑](screenshots/SHOT-048_YC006A_courtyard-tier-1_FHD_v01_20261126.png) · [均衡](screenshots/SHOT-048_YC006A_courtyard-tier-2_FHD_v01_20261126.png) · [宽裕](screenshots/SHOT-048_YC006A_courtyard-tier-3_FHD_v01_20261126.png) | 朝向和层级 · [报告](../tasks/YC-006A/REPORT.md) | 实跑通过，视觉候选待审 |
| SHOT-049 | 宗祠两档与门廊近景 | C · Dora 原生截图 | [紧凑](screenshots/SHOT-049_YC006A_ancestral-tier-1_FHD_v01_20261126.png) · [较宽](screenshots/SHOT-049_YC006A_ancestral-tier-2_FHD_v01_20261126.png) · [Detail](screenshots/SHOT-049_YC006A_ancestral-porch-detail_FHD_v01_20261126.png) | 高屋脊同机位补拍 · [报告](../tasks/YC-006A/REPORT.md) | 实跑通过，视觉候选待审 |
| SHOT-050 | 生产与辅助建筑 | C · Dora 原生截图 | [铁匠铺](screenshots/SHOT-050_YC006A_function-smith_FHD_v01_20261126.png) · [粮仓](screenshots/SHOT-050_YC006A_function-grain_FHD_v01_20261126.png) · [摊棚](screenshots/SHOT-050_YC006A_function-stall_FHD_v01_20261126.png) · [临水棚](screenshots/SHOT-050_YC006A_function-landing_FHD_v01_20261126.png) | 四种用途与真实进门 · [报告](../tasks/YC-006A/REPORT.md) | 实跑通过，视觉候选待审 |
| SHOT-051 | 四向模型与独立屋脊 | C · Dora 原生截图 | [北](screenshots/SHOT-051_YC006A_turn-north_FHD_v01_20261126.png) · [东](screenshots/SHOT-051_YC006A_turn-east_FHD_v01_20261126.png) · [南](screenshots/SHOT-051_YC006A_turn-south_FHD_v01_20261126.png) · [西](screenshots/SHOT-051_YC006A_turn-west_FHD_v01_20261126.png) · [东门纵脊](screenshots/SHOT-051_YC006A_turn-east-depth_FHD_v01_20261126.png) | 原变换和碰撞 · [报告](../tasks/YC-006A/REPORT.md) | 实跑通过，视觉候选待审 |
| SHOT-052 | 独栋屋后及室内的分件淡出 | C · Dora 原生截图 | [屋后原状](screenshots/SHOT-052_YC006A_outside-back-opaque_FHD_v01_20261126.png) · [屋后淡出](screenshots/SHOT-052_YC006A_outside-back_FHD_v01_20261126.png) · [前墙](screenshots/SHOT-052_YC006A_inside-front_FHD_v01_20261126.png) · [后部](screenshots/SHOT-052_YC006A_inside-rear_FHD_v01_20261126.png) | 单一真实角色、独立部件 · [报告](../tasks/YC-006A/REPORT.md) | 实跑通过，视觉候选待审 |
| SHOT-053 | 院落、连排、宗祠及树冠 | C · Dora 原生截图 | [东向主屋](screenshots/SHOT-053_YC006A_inside-court-east_FHD_v01_20261126.png) · [联排](screenshots/SHOT-053_YC006A_inside-row_FHD_v01_20261126.png) · [宗祠](screenshots/SHOT-053_YC006A_inside-hall_FHD_v01_20261126.png) · [树冠](screenshots/SHOT-053_YC006A_street-canopy_FHD_v01_20261126.png) | 遮挡和恢复实际验证 · [报告](../tasks/YC-006A/REPORT.md) | 实跑通过，视觉候选待审 |
| SHOT-054 | 同点三档原生帧 | C · Dora 原生截图 | [HD](screenshots/SHOT-054_YC006A_same-point-follow_HD_v01_20261126.png) · [FHD](screenshots/SHOT-054_YC006A_same-point-follow_FHD_v01_20261126.png) · [QHD](screenshots/SHOT-054_YC006A_same-point-follow_QHD_v01_20261126.png) | 客户区、帧缓冲、逻辑视图 · [报告](../tasks/YC-006A/REPORT.md) | 实跑通过，视觉候选待审 |
| MAP-005 | 一户民居功能与净空 | A · 可编辑技术平面图 | [PNG](maps/MAP-005_YC007A_household-clearance_v01.png) · [SVG](maps/MAP-005_YC007A_household-clearance_v01.svg) | [制作记录](maps/MAP-005.md) · 同一布局数据 | Proposed |
| SHOT-055 | YC-006A 与 YC-007A 民居门前对照 | C · Dora 原生截图 | [旧同机位](screenshots/SHOT-055_YC007A_prior-006A-follow_FHD_v01_20261126.png) · [新同机位](screenshots/SHOT-055_YC007A_household-follow_FHD_v01_20261126.png) · [新完整外形](screenshots/SHOT-055_YC007A_complete-exterior_FHD_v01_20261126.png) | FHD Follow 4.20，旧帧 SHA-256 一致 | 审阅待定 |
| SHOT-056 | 檐下与真实跨门 | C · Dora 原生截图 | [檐下](screenshots/SHOT-056_YC007A_under-eave_FHD_v01_20261126.png) · [跨门](screenshots/SHOT-056_YC007A_through-door_FHD_v01_20261126.png) | FHD 原生，三台阶和脚底 Z | 通行通过 |
| SHOT-057 | 室内家具和两位成人 | C · Dora 原生截图 | [Follow](screenshots/SHOT-057_YC007A_furnished-interior-follow_FHD_v01_20261126.png) · [剖视](screenshots/SHOT-057_YC007A_furnished-interior-cutaway_FHD_v01_20261126.png) | 原生测量证据、家具和转身 | 样片实跑通过 |
| SHOT-058 | 屋后遮挡和恢复 | C · Dora 原生截图 | [屋后](screenshots/SHOT-058_YC007A_back-yard_FHD_v01_20261126.png) · [离开](screenshots/SHOT-058_YC007A_recovered_FHD_v01_20261126.png) | 真角色差分与部件 alpha | 技术通过，视觉待审 |
| SHOT-059 | 同点三档快检 | C · Dora 原生截图 | [HD](screenshots/SHOT-059_YC007A_same-point-follow_HD_v01_20261126.png) · [FHD](screenshots/SHOT-059_YC007A_same-point-follow_FHD_v01_20261126.png) · [QHD](screenshots/SHOT-059_YC007A_same-point-follow_QHD_v01_20261126.png) | 客户区、视图、帧缓冲 | 三档通过 |

## 编号规则
- AUD：音频（BGM、SFX、Ambience、Voice）
- SHOT：截图与视觉验收
- MAP：独立精确地图审阅图
- IMG：静态图片
- ANIM：动画
- ENV：环境/场景资源
- CHAR：角色资源
- UI：界面资源

每个资产应在 asset_records 对应子目录保留独立制作记录，包含提示词、工具版本、参数、用途、修改历史、测试结果和文件校验值。






## YC-007A-R1 · 室内与木格窗实机审阅 · 2026-11-26

| 截图组 | 审阅用途 | 原生证据 |
| --- | --- | --- |
| SHOT-060 | FHD 同一 Follow 机位比较正面木格窗旧样与 R1 | [旧窗](../asset_records/screenshots/SHOT-060_YC007AR1_old-facade_FHD_v01_20261126.png) · [新窗](../asset_records/screenshots/SHOT-060_YC007AR1_new-facade_FHD_v01_20261126.png) |
| SHOT-061 | 门槛、室内前部适用、出屋恢复 | [门槛](../asset_records/screenshots/SHOT-061_YC007AR1_threshold_FHD_v01_20261126.png) · [室内前部](../asset_records/screenshots/SHOT-061_YC007AR1_front-room_FHD_v01_20261126.png) · [恢复](../asset_records/screenshots/SHOT-061_YC007AR1_exited_FHD_v01_20261126.png) |
| SHOT-062 | FHD 常规 Follow 显示完整家具和两侧、深处通行位置 | [堂屋](../asset_records/screenshots/SHOT-062_YC007AR1_center-room_FHD_v01_20261126.png) · [西侧](../asset_records/screenshots/SHOT-062_YC007AR1_west-room_FHD_v01_20261126.png) · [东侧](../asset_records/screenshots/SHOT-062_YC007AR1_east-room_FHD_v01_20261126.png) · [后部](../asset_records/screenshots/SHOT-062_YC007AR1_rear-room_FHD_v01_20261126.png) |
| SHOT-063 | 室外局部遮挡、后巷与实际脚底 | [屋后外侧](../asset_records/screenshots/SHOT-063_YC007AR1_back-yard_FHD_v01_20261126.png) |
| SHOT-064 | 同一室内点三档原生输出 | [HD](../asset_records/screenshots/SHOT-064_YC007AR1_same-hd_HD_v01_20261126.png) · [FHD](../asset_records/screenshots/SHOT-064_YC007AR1_same-fhd_FHD_v01_20261126.png) · [QHD](../asset_records/screenshots/SHOT-064_YC007AR1_same-qhd_QHD_v01_20261126.png) |

来源为 Dora SSR 1.10.2.10 的 YC-007A-R1 独立白盒，原生 TGA 与两张玩家量测配对帧在 [YC-007A-R1-native](screenshots/YC-007A-R1-native/)；画幅、相机和校验值见[帧清单](../tasks/YC-007A-R1/FRAME_MEASUREMENTS.json)。状态为待人工复核。


## YC-008A · 全建筑家族与十区容量 · 2026-11-26

- **MAP-006** · 1556 地图容量 A／B 静态数据图。A 原比例、B 3.75× 等比，十区量化与未来围护候选。待审。[PNG](maps/MAP-006_YC008A_capacity-comparison_v01.png) · [SVG](maps/MAP-006_YC008A_capacity-comparison_v01.svg) · [工具、资料与哈希](maps/MAP-006.md)
- **SHOT-065** · R1 独栋原生对照和家族样板街总览。[普通民居](../asset_records/screenshots/SHOT-065_YC008A_existing-house_FHD_v01_20261126.png) · [街巷总览](../asset_records/screenshots/SHOT-065_YC008A_street-overview_FHD_v01_20261126.png)
- **SHOT-066** · 联排、屋后外侧、院落主屋与侧屋。[联排](../asset_records/screenshots/SHOT-066_YC008A_terrace_FHD_v01_20261126.png) · [屋后](../asset_records/screenshots/SHOT-066_YC008A_terrace-back_FHD_v01_20261126.png) · [主屋](../asset_records/screenshots/SHOT-066_YC008A_court-main_FHD_v01_20261126.png) · [侧屋](../asset_records/screenshots/SHOT-066_YC008A_court-side_FHD_v01_20261126.png)
- **SHOT-067** · 宗祠与生产家族。[宗祠屋面](../asset_records/screenshots/SHOT-067_YC008A_hall-exterior_FHD_v01_20261126.png) · [宗祠室内](../asset_records/screenshots/SHOT-067_YC008A_hall_FHD_v01_20261126.png) · [铁匠铺](../asset_records/screenshots/SHOT-067_YC008A_smith_FHD_v01_20261126.png) · [粮仓](../asset_records/screenshots/SHOT-067_YC008A_grain_FHD_v01_20261126.png)
- **SHOT-068** · 开放作业棚。[摊棚](../asset_records/screenshots/SHOT-068_YC008A_stall_FHD_v01_20261126.png) · [临水棚](../asset_records/screenshots/SHOT-068_YC008A_landing_FHD_v01_20261126.png) · [器械棚](../asset_records/screenshots/SHOT-068_YC008A_tool_FHD_v01_20261126.png)
- **SHOT-069** · 同点三原生分辨率。[HD](../asset_records/screenshots/SHOT-069_YC008A_same-hd_HD_v01_20261126.png) · [FHD](../asset_records/screenshots/SHOT-069_YC008A_same-fhd_FHD_v01_20261126.png) · [QHD](../asset_records/screenshots/SHOT-069_YC008A_same-qhd_QHD_v01_20261126.png)

Dora 运行构建 1.10.2.10。原始 TGA 在 [YC-008A-native](screenshots/YC-008A-native/)，原图 SHA-256、相机、尺寸及脚底参数见 [帧清单](../tasks/YC-008A/FRAME_MEASUREMENTS.json)。白盒待泠朔复核。


## MAP-007 · YC-008B 全村布局提案 C · 2026-11-26

类型 A 技术数据图。全图与局部图显示 1556 开放聚落，未来围护单列审阅；保留 MAP-003 v02 几何，C 提案在 3.75 倍下组织两岸院巷与桥头街市。待泠朔复核、浮风审批。

- [全村 PNG](maps/MAP-007_YC008B_whole-village_v01.png) · [全村 SVG](maps/MAP-007_YC008B_whole-village_v01.svg)
- [街区放大 PNG](maps/MAP-007_YC008B_neighborhood-details_v01.png) · [街区放大 SVG](maps/MAP-007_YC008B_neighborhood-details_v01.svg)
- [旧新对照 PNG](maps/MAP-007_YC008B_before-after_v01.png) · [旧新对照 SVG](maps/MAP-007_YC008B_before-after_v01.svg)

[制作和校验](maps/MAP-007.md) · [候选机器数据](../tasks/YC-008B/LAYOUT_CANDIDATE.json) · [任务报告](../tasks/YC-008B/REPORT.md)


## YC-009A · 三阶段白盒 · 2026-11-26

**MAP-008** · 同底图工程三阶段与局部净空，候选待审。类型 A 技术图。[全阶段](maps/MAP-008_YC009A_three-stages_v01.png) · [占地放大](maps/MAP-008_YC009A_clearance-details_v01.png) · [制作与哈希](maps/MAP-008.md)

| 截图组 | 实机审阅用途 | 原生证据 |
| --- | --- | --- |
| SHOT-070 | 默认 1556 | [全村](../asset_records/screenshots/SHOT-070_YC009A_village-1556_FHD_v01_20261126.png) |
| SHOT-071 | 规划阶段 | [1558 施工](../asset_records/screenshots/SHOT-071_YC009A_works-1558_FHD_v01_20261126.png) · [1559 围护](../asset_records/screenshots/SHOT-071_YC009A_fort-1559_FHD_v01_20261126.png) |
| SHOT-072 | 局部碰撞与实景 | [实际墙体](../asset_records/screenshots/SHOT-072_YC009A_wall-follow_FHD_v01_20261126.png) · [运输口 A](../asset_records/screenshots/SHOT-072_YC009A_cargo-follow_FHD_v01_20261126.png) · [相邻民居屋后](../asset_records/screenshots/SHOT-072_YC009A_north-back_FHD_v01_20261126.png) |
| SHOT-073 | 开场与水乡生活 | [码头](../asset_records/screenshots/SHOT-073_YC009A_dock-follow_FHD_v01_20261126.png) · [街市](../asset_records/screenshots/SHOT-073_YC009A_market_FHD_v01_20261126.png) · [勘察区](../asset_records/screenshots/SHOT-073_YC009A_survey_FHD_v01_20261126.png) |
| SHOT-074 | 实走两桥 | [次级便桥](../asset_records/screenshots/SHOT-074_YC009A_second-bridge_FHD_v01_20261126.png) · [主石桥](../asset_records/screenshots/SHOT-074_YC009A_main-bridge_FHD_v01_20261126.png) |
| SHOT-075 | 家族室内 | [上岸](../asset_records/screenshots/SHOT-075_YC009A_north-house_FHD_v01_20261126.png) · [宗祠](../asset_records/screenshots/SHOT-075_YC009A_ancestral_FHD_v01_20261126.png) · [下岸](../asset_records/screenshots/SHOT-075_YC009A_south-house_FHD_v01_20261126.png) |
| SHOT-076 | 生产与训练 | [铁匠铺](../asset_records/screenshots/SHOT-076_YC009A_smith_FHD_v01_20261126.png) · [校场](../asset_records/screenshots/SHOT-076_YC009A_yard_FHD_v01_20261126.png) · [粮仓](../asset_records/screenshots/SHOT-076_YC009A_granary_FHD_v01_20261126.png) · [农田](../asset_records/screenshots/SHOT-076_YC009A_farm_FHD_v01_20261126.png) |
| SHOT-077 | 同点三档 | [FHD](../asset_records/screenshots/SHOT-077_YC009A_qa-fhd_FHD_v01_20261126.png) · [HD](../asset_records/screenshots/SHOT-077_YC009A_qa-hd_HD_v01_20261126.png) · [QHD](../asset_records/screenshots/SHOT-077_YC009A_qa-qhd_QHD_v01_20261126.png) |

实际 Dora SSR 1.10.2.10。原 TGA [YC-009A-native](screenshots/YC-009A-native/)；帧参数及逐文件 SHA-256 [记录](../tasks/YC-009A/FRAME_MEASUREMENTS.json)；白盒未转为正式资源。[报告](../tasks/YC-009A/REPORT.md)


## 2026-11-26 · YC-010A 代表片区与主角候选 v01

| 资产编号 | 类型及用途 | 原始资料与证据 |
|---|---|---|
| ENV-T01 | 项目内原创体素游程，1556 内弯码头—街市—主桥可探索 Sprite 分层 | [制作档案](images/ENV-T01.md) · [三维原件](../tasks/YC-010A/VOXEL_SOURCE.json.gz) |
| CHAR-T02 | 项目内原创1H角色，四向待机、行走和伸手候选 | [制作档案](images/CHAR-T02.md) · [动作和画面](../tasks/YC-010A/REPORT.md) |
| IMG-002 | ImageGen 材质参考，未用于游戏资源 | [提示词与制作档案](images/IMG-002.md) |
| SHOT-078–085 | Dora SSR 1.10.2.10 原生帧，19张浏览 PNG 与22张原 TGA | [主要实机帧](../tasks/YC-010A/REPORT.md) · [帧清单与哈希](../tasks/YC-010A/FRAME_MEASUREMENTS.json) |

全套美术仍为独立候选，待视觉审批。[资源逐项清单](../tasks/YC-010A/ASSET_INVENTORY.tsv) · [团队规范](../tasks/YC-010A/ASSET_STANDARD.md) · [交付 SHA-256](../tasks/YC-010A/SHA256SUMS.txt)


## 2026-11-26 · YC-010A-R1 技术交付

| 项目 | 内容 | 证据 |
|---|---|---|
| ENV-T01 v02 | 独立代表段，码头—街市—主石桥分层体素材质，原地图与 CHAR-T02 复用 | [制作记录](images/ENV-T01-R1.md) · [模型](../tasks/YC-010A-R1/VOXEL_SOURCE_V02.json.gz) · [逐文件清单](../tasks/YC-010A-R1/ASSET_INVENTORY.tsv) |
| SHOT-086–092 | 主机 Dora 原生同机位新旧对照、三模式、三档总览、遮挡/角色 | [原帧数据及校验](../tasks/YC-010A-R1/FRAME_EVIDENCE.json) |

[实跑报告](../tasks/YC-010A-R1/REPORT.md) · [修订规范候选](../tasks/YC-010A-R1/ART_STANDARD_R1.md)


## 2026-11-26 · YC-010A-R2 技术交付

| 资产 | 状态 | 来源与核验 |
|---|---|---|
| ENV-T01 v03 | 1556 全镇基础体素候选，保留 R1 精修段 | [环境档案](images/ENV-T01-R2.md) · [数据清单](../tasks/YC-010A-R2/ART_DATA.json) |
| CHAR-T03 v01 | 0.0125H 青年主角候选，四向待机、行走和伸手 | [角色档案](images/CHAR-T03.md) · [模型板](../tasks/YC-010A-R2/HERO_MODEL_STUDY.png) |
| SHOT-093–099 | 真实 Dora 原生三档、全镇十区、桥和人物证据 | [同机位与哈希](../tasks/YC-010A-R2/FRAME_EVIDENCE.json) |

[报告](../tasks/YC-010A-R2/REPORT.md) · [逐文件](../tasks/YC-010A-R2/ASSET_INVENTORY.tsv)
