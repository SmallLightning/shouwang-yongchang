# YC-BATTLE-001A · Antigravity 战术界面接口

正式视觉、页面结构和控件外观由 Antigravity 维护。Dora 原生窗口展示第一章的三维战场，并可单窗口完成所有操作。另开伴随页面可使用 Antigravity 现有的部队卡、防区卡、调度、开波和返回按钮直接控制同一场战斗。该页面复用原型的布阵版式，在四个阶段更新现员、士气、ETA、余令、压力或结算。本轮未将浏览器页面嵌入游戏窗口。

| 原型控件 | Dora 语义 | 生效范围 |
|---|---|---|
| data-sq，弓／枪／刀盾／预备 | squad 1–4 | 已进入战斗 |
| data-z，z_bridge／z_granary／z_dock | zone 1 主陆路／2 侧翼／3 水岸 | 已进入战斗 |
| bAssign | move 或 aid | 部署、间歇可下令；交战时援护，受原冷却限制 |
| bStart | start | 部署、间歇，双击不会开启两波 |
| data-ph | 显示 deploy／combat／dispatch／settle | 由 Dora 推进 |
| btlExit | exit | 结算后返回原章节 |
| Dora 地图标签与快捷键 | squad、zone、focus、overview | 鼠标点击标签，Tab 聚焦，R 总览 |

网页参数 `?page=battle&liveBattle=1` 开启实机模式。缩略图按 Dora 导出的真实行军折线、防区驻点和部队实时位置绘制，在途路线以虚线显示。三维地形由 Dora 窗口呈现。部署卡不再使用原型假人数；实际四队初始各六人。阶段标签跟随真实波次；留在原型沙盘试看的快进结算、重置命令和演示技能未映射到战斗状态机。

本地服务 GET /battle-state 输出场次 token、阶段、波次、剩余命令、四队现员与位置、三处压力及本场结算数据。POST /battle-command 使用同源请求，提交 token/phase/wave/action/arg。原生端再次验证场次、实际阶段和波次，交给与原生按钮相同的命令处理函数。新场次不消费旧场次命令。伴随页面本身不生成鼠标转镜输入。

原生 UI 悬停或有活动控件时阻断战场指针。打开其他 HUD 页面时释放世界拖动；再次允许地图输入前需松开按键。只有按下及松开都由世界持有且位移小于 7 个屏幕单位才作标签点选。视觉布局、参数和正式技能页仍由 Antigravity 决定。