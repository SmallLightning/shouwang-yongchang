# B 包 Dora 独立加载取证

2026-12-02 · Dora SSR 1.10.2.17 · Windows OpenGL。以下均为本机试景实际读取的 B 包候选 GLB。模型通过 Dora 的 Model3D 加载，保留试景数据、机位、动作调用和截图以供复核。

| 资产 | 实际输入 GLB | 试景高度 | 静止脚底／囊底 Y | 引擎材质数 | 验证动作 |
| --- | --- | ---: | ---: | ---: | --- |
| 3D-SOL-001 弓箭手 | [工作稿](../../../../asset_records/models/3D-SOL-001_v01/3D-SOL-001_gray_DRAFT_v01.glb) | 1.0346880 | 0.0000000 | 1 | Idle、Walk |
| 3D-SOL-002 长枪兵 | [工作稿](../../../../asset_records/models/3D-SOL-002_v01/assembly/character.glb) | 1.0331993 | 0.0000000 | 1 | Idle、Walk |
| 3D-SOL-003 刀盾兵 | [工作稿](../../../../asset_records/models/3D-SOL-003_v01/assembly/character.glb) | 1.0570194 | -0.0000000 | 1 | Idle、Walk、StanceDraft |
| 3D-ENM-001 基础敌方近战兵 | [工作稿](../../../../asset_records/models/3D-ENM-001_v01/assembly/character.glb) | 1.0287329 | 0.0000000 | 1 | Idle、Walk、StanceDraft |
| 3D-WPN-006 箭囊 | [工作稿](../../../../asset_records/models/3D-WPN-006_v01/3D-WPN-006_quiver_DRAFT_v01.glb) | 0.3477743 | -0.0000000 | 3 | 刚体 |

试景缩放为 16/33.585，统一转向 180°。这些数值用于同机位比较，项目正式运行比例、朝向、挂点和碰撞以游戏线确认值为准。步行截图用于对照动作取样，正式移动、接地、连续姿态和地图镜头分别验收。刀盾兵和长枪兵在本场景为空手。箭囊为独立陈列。

## 实机截图

- [正面队列](FRONT.png)与[背侧队列](REAR.png)。对照四个角色的剪影、服装和弓箭手背部占位件。
- [步行动作](WALK.png)。四个角色均以 Walk 播放，返回正值 1.0 秒。
- [刀盾兵与敌兵诊断站姿](STANCE.png)。两件均播放 StanceDraft。
- [独立箭囊近景](QUIVER.png)。核对囊体、背带及可见箭尾。

[运行证据 JSON](RUNTIME.json)逐项记录 GLB 与截图 SHA-256、引擎返回和取样时间。[试景入口](init.lua)为实际运行版本。

## 试景环境

从官方 1.10.2 OpenGL 发行包建立独立运行副本。副本的 Script/init.lua 使用本页所附脚本，SmokeAssets 下放对应版本的六个 GLB（含地面）和 captures 目录。应用使用独立打包 ID，运行数据目录通过目录联接实际解析到 D 盘。试验前后核对旧 Dora 档案的五个数据库、配置和日志文件，内容均相同。

## 独立复核

已逐项比对实际运行副本、日志与归档。六个输入 GLB（含地面）、试景脚本和五张截图的 SHA-256 全部相符，日志证实模型加载和所列动作取样。另见同发行版的[独立盾牌静态试景](../../../../asset_records/models/3D-WPN-007_v01/REPORT.md)。

## 其余独立装备

[装备实机记录](EQUIPMENT_RUNTIME.json)收录士兵刀、长枪、弓、头盔护具、军旗与队旗的五帧实际加载结果，对应[实际脚本](equipment.lua)。箭代理另有[单件静态装囊试景](../../../../asset_records/models/3D-WPN-005_v01/REPORT.md)。以上使用工作稿比例和试景机位。

[四角色 Walk 接地复验](walk-contact-v01/REPORT.md)按整段动作检查左右足底，记录了平地试景中的穿地与双脚离地相位。

[YC-012A 原编队与相机试装](yc012a-encounter-v01/REPORT.md)用现有地图层对照原占位、直接调用 0.7 倍和等高 0.70H 三种画面。三队等高试装的静态网格未检出横穿，远景仍需用获批持具和标识复验。
