# YC-BATTLE-001A · 旧版复现

2026-11-28，在退出当前试玩后重新运行原版 campaignTest。evidence/campaignTest-4330cefc 完成从码头到结尾的 14 节点，原生 038-wave-4.tga 显示第 3 天第二波正在交战，取景仍是宗祠和两位站立角色。截图左上仅有既有的 ImGui 战斗控件。截图缩略见 evidence/battle-before.jpg。

定位为 CamCampaign → g.cam.update 继续调用第三人称角色跟随；YC-012A/encounter_view.lua 将四队各三个模型放在 march.lua 的实际防区坐标，敌情只改 marker 的比例。CamChapterPanel 和 YC-012A/panel.lua 的演练分支展示数字和按钮。Story、Battle 及跨区路径仍在推进。修正应接管战时相机并把这份状态映射到真实场景。
