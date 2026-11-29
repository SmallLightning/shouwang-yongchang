# YC-CHAPTER-001 · 顾溯川 ACT-R1 导入契约

运行文件 C:\Users\章智皓\Documents\Codex\2026-11-26\gu-suchuan-blockbench\outputs\GuSuchuan-v03-ACT-R1\GuSuchuan-ACT-R1.glb，1410956 字节。SHA-256：11764fa3ded043f3f8bc28d3becde38ca9a538f4eac866c8110c2e8af2e19183。源资产由角色组维护。

以含发冠静态总高 2.420988530 GLB 单位为 1H。若章节内 1H 对应 S 个世界单位，模型局部等比缩放 S × 0.413054415，模型原点放在地面以上 S × 0.039501042。Root 是建模零点，静态最低鞋底 Y=-0.095631570。源朝 −Z，+Y 向上；逻辑 +Z 时对视觉子节点绕 Y 转 180°。控制器父节点持有地面位置、移动朝向、碰撞和跳跃弹道；视觉变换只应用一次。

单蒙皮网格、35 joints、两个 primitive（人物、玉光），贴图内嵌。Root/Hips/Chest/Neck/Head；HandL/R、FootL/R 按角色自身左右。Jade/Tassel 是残时玉/玉穗，Ponytail/PonyTip 是马尾，RibbonL/R 与 RibbonTipL/R 是飘带，Cape/CapeHem 是披肩，SkirtL/R、Lining、Sash 是衣摆/腰饰，FingersR/ThumbR 是右手指。LidCue/JadeLightCue 为离线表现控制。无独立 WeaponGrip、掌心、鞋底和刀鞘节点，骨名不能当作运行时已验证的世界空间挂点。相机取稳定胸头区域。

播放名区分大小写。循环及保持是源语义，由章节播放器落实。事件在外部 CLIPS.json，30 Hz，F0 为起点；秒数=F/30。按片段局部时间跨越派发，循环时每周期只触发一次，变速时同步事件时钟。Start F12 与 Walk F0 同一左脚同步点，避免重复脚步。Walk 播速=水平速度(H/s)/2.45，Run 除以 3.50。控制器负责世界位移及转身。

|源 clip|逻辑 ID|秒|播放|事件帧|
|---|---|---:|---|---|
|Idle|ACT-HERO-IDLE|2.400000|loop|无|
|Walk|ACT-HERO-WALK|0.333333|loop|F0 FOOT_L_CONTACT；F5 FOOT_R_CONTACT|
|Run|ACT-HERO-RUN|0.333333|loop|F0 FOOT_L_CONTACT；F5 FOOT_R_CONTACT|
|Start|ACT-HERO-START|0.400000|once|F12 WALK_SYNC_L|
|Stop|ACT-HERO-STOP|0.500000|once|F6 BRAKE_CONTACT|
|Turn|ACT-HERO-TURN|0.733333|once|F4 TURN_BEGIN；F17 FOOT_L_CONTACT|
|Look|ACT-HERO-LOOK|1.200000|once|无|
|TalkListen|ACT-HERO-TALK-LISTEN|3.000000|loop|无|
|TalkReply|ACT-HERO-TALK-REPLY|1.433333|once|无|
|Inspect|ACT-HERO-INTERACT-INSPECT|1.200000|once|F18 HAND_TOUCH|
|Pickup|ACT-HERO-INTERACT-PICKUP|1.500000|hold|F21 HAND_TOUCH；F26 ITEM_PICKUP|
|DoorTouch|ACT-HERO-INTERACT-DOOR|1.300000|once|F17 DOOR_CONTACT|
|Wake|ACT-HERO-WAKE|3.500000|hold|F8 FINGER_TWITCH；F24 BREATH_RETURN；F39 EYES_OPEN；F56 LOOK_BOATMAN；F72 PALM_BRACE|
|Death|ACT-HERO-DEATH|2.666667|hold|F25 KNEE_SUPPORT；F43 BODY_CONTACT；F59 JADE_GRASP；F68 GAZE_JADE|
|Rewind|ACT-HERO-REWIND|2.133333|once|F24 HAND_NEAR_JADE；F29 JADE_GLOW_START；F41 REWIND_RELEASE；F55 JADE_SETTLE|
|WangThink|ACT-HERO-WANG-THINK|1.733333|once|无|
|WangReply|ACT-HERO-WANG-REPLY|1.266667|once|无|
|TurnToYard|ACT-HERO-TURN-YARD|1.266667|once|F12 FACE_YARD|
|Draw|ACT-HERO-DRAW|1.100000|hold|F15 WEAPON_DRAW|
|Attack01|ACT-HERO-ATTACK-01|1.033333|once|F9 ANTICIPATE；F14 SWING；F16 ATTACK_HIT_WINDOW_OPEN；F20 ATTACK_HIT_WINDOW_CLOSE|
|Block|ACT-HERO-BLOCK|0.900000|hold|F6 GUARD_READY|
|Dodge|ACT-HERO-DODGE|0.733333|once|F4 DODGE_START；F16 LAND|
|Roll|ACT-HERO-ROLL|1.100000|once|F9 ROLL_GROUND_CONTACT；F28 FOOT_RECOVER|
|Jump|ACT-HERO-JUMP|1.000000|once|F8 TAKEOFF；F22 LAND|
|Hit|ACT-HERO-HIT|0.566667|once|F4 HIT_REACT|
|Down|ACT-HERO-DOWN|1.233333|hold|F16 KNEE_SUPPORT；F32 BODY_CONTACT|
|GetUp|ACT-HERO-GETUP|1.700000|once|F16 PALM_BRACE；F38 FOOT_RECOVER|
|Grip|ACT-HERO-GRIP|0.900000|hold|无|

Dora SSR 1.10.2.10 独立摄影台已加载并调用全部 28 段，9 张原生定格见 previews。平地支撑漂移来自离线标定；正式章节中的坡道、船板、门把、拾取物、刀柄/刀鞘、事件音效和环境回溯待联测。攻击窗口用于时序，命中反馈以逻辑结果为准。