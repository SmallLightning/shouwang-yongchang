# 第一章验收矩阵 · 2026-11-28

|功能|本轮状态|证据|边界／下一责任方|
|---|---|---|---|
|章首、命名、三日主线、结尾|原生脚本通过|[chapter.log](chapter_complete/evidence/campaignTest-e38a7bff/chapter.log)|真人耗时、剧情节奏待浮风|
|0 AP、重复奖励、战局回溯|原生脚本通过|[chapter.log](chapter_complete/evidence/branchTest-258035c3/chapter.log)|仅章一状态机|
|进程重启读档|实测通过|[chapter.log](chapter_complete/evidence/continueTest-06553cf6/chapter.log)|波间不保存战斗实时姿态|
|十区、两桥、出生点、连续行走|三档实测|[walk.csv](chapter_complete/evidence/auditFHD-d823e650/walk.csv)|其余任意离路路径未穷举|
|门洞/可动窗/入室与近墙|六处建筑通过门槛与屋顶测试|[interiors.csv](chapter_complete/evidence/interiors-b8e78da8/interiors.csv)|窗仅对有活动构件且够得着的点操作|
|环绕、角色朝向解耦、射线缩距|原生样例实测|[chapter.log](chapter_complete/evidence/villageTest-5f56bd21/chapter.log)|真人长期手感未验|
|电影接管、姿态恢复、选项、跳过|章节脚本和接口实测|[chapter.log](chapter_complete/evidence/chapterFilm-a4a8c211/chapter.log)|文案与美术待审|
|顾溯川真实回溯/苏醒事件|实际动画时钟实测|[intro.csv](chapter_complete/evidence/introLive-bf260106/intro.csv)|无独立刀鞘和掌心挂点|
|三防区、四队、部署、交战、援护、战报|原生和浏览器实测|[web-checks.json](chapter_complete/evidence/battleFilm-6c74cc84/web-checks.json)|个体敌人、攻防与阵亡未建模|
|UI 页面与焦点、章节数据|Edge→Dora 实测|[ui-checks.json](chapter_complete/evidence/chapterUITest-49c58a95/ui-checks.json)|部分外部列表为设计示例|
|三档帧时|HD/FHD/QHD 固定点实测|[perf.csv](chapter_complete/evidence/auditQHD-bb0895ef/perf.csv)|无单项 CPU/GPU 耗时|
|音乐/音效点位|静音事件接入及预留|[chapter.log](chapter_complete/evidence/introLive-bf260106/chapter.log)|音频组交付后试听|
|正式资产/真人体验|待审核|[result.log](chapter_complete/evidence/chapterFilm-a4a8c211/result.log)|素材审批、整章人工通关、15–20 分钟尚待验收|

游戏组负责实现与回归；浮风负责首次手动通关，泠朔复核策划，角色组交付人物，Antigravity 负责 UI 与音频。

<!-- R1_RESULT -->
| R1 项目 | 技术证据 | 验收边界 |
|---|---|---|
| 三日与重启 | [campaignTest](chapter_complete/evidence/campaignTest-4757e607/chapter.log) / [continueTest](chapter_complete/evidence/continueTest-5a937dae/chapter.log) | 真人首通待验 |
| 地图与六处室内 | [auditFHD](chapter_complete/evidence/auditFHD-500b5021/walk.csv) / [interiors](chapter_complete/evidence/interiors-fad7cec3/interiors.csv) | 其余15栋未逐栋进出 |
| 战斗及 UI | [battleFilm](chapter_complete/evidence/battleFilm-280dd03a/web-checks.json) | 实际接战为代理 |
| 注册与音频 | 382 资产 / 155 cue | 正式美术、音效待审 |
| 第三波实测 | delivery_r1/performance.csv | 当前设备与实测编制 |
<!-- /R1_RESULT -->
