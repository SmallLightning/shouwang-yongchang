# 第一章 R1 整改与复验

|优先级|场景与复现入口|原因|改动位置（chapter_complete 内）|验证|
|---|---|---|---|---|
|P0|从码头沿岸走到街市，回望房屋与水面|原灰模以纯色面和简单几何表示，不同表面缺少比例参照|build_quality.py、quality_landscape.py、visual_bindings.lua|原 Follow 步行，补固定广角、近景与船只工作位|
|P0|分别走入粮仓、宗祠、铁匠铺，旋转镜头|外墙、屋顶可遮住新增内饰，车间工作对象缺少形体|分件制造、QualityVillage.lua、game.lua|实际推门、越槛、淡出、存读档、走出、关门|
|P0|码头连续播放 07–12，再播放宗祠 14–17|旧代理姿态重复，王沛第17镜曾回到室外原交互点|CamCampaign.lua、QualityVillage.lua|记录演员与镜头时间轴，同点实拍，检查对视及动作连续|
|P0|第三日部署，选弓队和预备队，检查路线及箭头|部分标注投影重叠，攻击姿态和真实接触事件缺少关联|BattleField.lua、BattleTactics.lua|同一状态机实际执行调度、三波、援护与结算，低中高机位|
|P0|同一 HD 战斗脚本复测|静态建筑、屋瓦按单件提交，战斗期间仍更新村庄显示|batch_battle_world.py、QualityVillage.lua、BattleTactics.lua|固定窗口与脚本前后比较，另测第三波三档分辨率|
|P0|打开舆图、设置、行囊并继续拖动，输入长姓名|按键会跨页面切换；长姓名或文本会撑宽临时章节面板|CamCampaignRun.lua、CamChapterPanel.lua|Edge 原型事件与 Dora 状态双向核对，原生长文本/焦点试验|
|P0|将替换与声音表和运行资源一项项对照|旧表仅记录程序已挂接，未区分实际资产验收与静音|register_chapter.py、quality_manifest.py、ChapterAudioRouter.lua|哈希复算、ID 唯一性、运行日志及空音频绑定|
|P1|由首次玩家从标题开始，不提前告知主线路径|旧证据主要来自脚本，不能说明玩家是否理解|FIRST_PLAYTEST_GUIDE.md|记录首次卡点、求助、耗时、误操作，留给浮风|

代码、灰模和原生证据均保存在独立候选。结果、失败样本和审批边界见 QUALITY_REWORK_REPORT.md。
