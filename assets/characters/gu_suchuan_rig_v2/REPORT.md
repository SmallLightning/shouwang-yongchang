# YC-RIG-001A · 顾溯川长剑与踏水候选

ACT-R2 人物外观、35 个 skin joints、逆绑定与 29 段原动画沿用原件。新增九段离线姿态。小写人体关节名通过 manifest.aliases 映射；两个 socket 是实际命名的 glTF 子节点，装备随父骨变换。剑刃朝握点局部 −Z。铜护手、分阶青钢剑尖和暗红剑穗共用顶点色材质。附件以刚性网格导出。剑穗为固定几何。

战斗片段显示右手剑，水上探索使用腰侧收剑。归鞘第 19 帧开始对准，第 36 帧切到鞘口剑柄。首次加载默认收剑。剑、剑鞘已随角色打包。外置样板用于装备制作与离线替换，运行时重复挂载会出现两把剑。Dora 1.10.2.10 实测预制动画和刚性子网格可播放；外置任意武器的实时 socket 世界变换仍待验证。

## full_campaign_v5 接入

CamCampaign.lua 创建 CamHost 与 game，协调 h.s.hero 的位置、heading 与 floorY；当前文件另有隐藏 registry.items.player.node 的逻辑。由 V5 接入负责人在实际显示的 hero 视觉模型创建处替换 GLB，沿用宿主的地图坐标与相机跟踪。manifest.lua 字段（JSON 中的 lua 字符串）给出独立加载示例。请勿在已应用标尺的父节点重复缩放。切换试装前保存当前模型路径与片段名，失败时退回 ACT-R2。战斗状态选用 slash_1/2/3、heavy_break、dodge_jade；返回探索前播放 sheath_sword，再接原 Idle 或 water_walk。游戏侧控制位移、伤害和水面高度，按 F0 起算的 30 Hz 时间轴派发提示及左右点水事件。动画不会驱动地图移动。正式 V5 入口本轮未改。

## 验证

真实 Dora 摄影台载入主包识别 38 段，新九段全部返回有效时长，样板长剑独立加载成功。preview_actions_sheet.png 为同一版本的 Dora 帧；validation 中保留归鞘末段与其余姿势的原始帧。Blockbench Generic 样板通过 validate_model。平地/水面控制器速度、正式水花、敌人接触、战斗镜头和多角色帧率仍需 V5 场景联测。当前效能统计仅代表本机单人摄影台。

solo fps 59.99 p95ms 16.684 draws 5.00 tris 4816 size 680x650 cap 60

GLB SHA-256：3eaca1a8f2c5ed39c5439eaaedff42948d0c7cf1aefad73e57b11de56d06da57
