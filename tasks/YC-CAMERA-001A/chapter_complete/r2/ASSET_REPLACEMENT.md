# R2 资产与演出替换

|逻辑对象|当前文件或实例|接口与检查|
|---|---|---|
|顾溯川|motion/GuSuchuan-ACT-R2.glb、motion/CLIPS.json|两件成对使用。SHA-256 见交付清单。沿用 1H、脚底锚、局部比例 0.413054415、Y 修正 +0.039501042、模型转向 180°。控制器负责位移。|
|昏迷、苏醒、战败|ComaBreath、Wake、Death|前两个码头镜头共用 ComaBreath 实例，下一次循环边界开始 Wake。主角站稳由 Wake F139 信号验证。死亡后的停顿来自 Death 末姿。原生 Clip 时钟驱动行为信号。|
|头、玉、双手、双脚机位|AnchorTrails.lua|import_actor.py 校验模型哈希后由源动画重烘焙。更换模型要重做关节轨迹，并检查玉佩是否仍在取景范围内。|
|河埠席垫|R2Mat.lua|仅用于开场岸上休息，贴近原码头石地，席面高度 0.041H。视觉脚底在席边缓降，逻辑坐标和水岸碰撞沿用 R1。|
|未来记忆中的破门、路面、屋檐|motion/future-gate-set.glb、CamStage.lua|build_memory_set.py 重建静态批次。活动门扇与回溯碎片保持独立节点，只在未来布景显示。|
|挑担、收筐、立枪、传信、撤离|RoadLife.lua、WORLD_EVENT_MANIFEST.csv|九个地点均有稳定 ID。活动演员复用 R1 布景角色的分件代理。主线不依赖它们的完成状态。|
|船缆、脚步、眼睑、撑掌、站稳、路边物件|ChapterIntegration.lua、ClipEvents.lua|仍使用已有静音事件路由。可替换声音不影响过场时钟、存档与镜头。|

角色组已通过现有建模聊天交回 ACT-R2。章节内保留配套交接文档与地板测量。模型组的数据来自平板摄影台，章节复验以本目录原生帧和事件日志为准。R1 入口继续读取原 ACT-R1。
