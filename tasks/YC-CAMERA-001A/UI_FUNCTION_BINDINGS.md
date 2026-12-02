# 第一章操作与 UI 接线

Antigravity 维护页面、控件样式和布局。本候选以原型语义连接 Dora，原型目录只读。独立运行可直接使用 Dora 窗口；浏览器联调工具在 chapter_complete/ui_link.py。

|控件或按键|语义动作|读取状态／允许条件|回调与可见反馈|
|---|---|---|---|
|开始／继续／返回标题|chapter.new / load / title|声明、合法存档、非演出|advanceIntro、restore、title；显示当前剧情页|
|命名输入／应声上岸|chapter.name|命名页|空白默认顾溯川，非空保留自定义；保存第一个探索点|
|WASD、Shift、右拖、滚轮、R|explore.move / run / orbit / zoom / reset|探索获焦，场景可行走|以相机水平基底计算输入、移动与局部遮挡|
|E/F、选项、空格|talk / choice / skip|接近目标、对话等待或演出|interact / director.finish / finishScene；镜头与输入恢复|
|H、#mSetDest|map.guide|探索有当前目标|guide；手动输入取消引路，舆图给出真实目标坐标|
|M、B、T/L、P、Esc|page.map / inventory / tasks / pause / back|探索或翻页|ChapterPages 展示位置、粮草、支线贡献、当日任务与 AP|
|设置／#setApply|camera.settings|设置页|原型配置→CamBridge→灵敏度、反转及回正；原生面板可调灵敏度和回正|
|保存／暂停确认框|chapter.save / load|允许安全检查点|原型发送确认，Dora 实际读写章节独立档|
|V、F 门前|world.window / door|就近建筑有可动部件|检查净空，改变对应部件状态，发 WOOD_WINDOW / WOOD_DOOR|
|1–4／data-sq|battle.select_squad|部署／交战／波间|选队显示人数、士气、区域和行军状态|
|Z/X/C／data-z|battle.select_zone|战场活动|切换主陆、侧翼、水岸，显示压力及己方力量|
|G／#bAssign|battle.move_squad|部署／间歇、尚有命令、目标可用|order；路径、ETA、余令更新，在途兵力暂不计入|
|Enter／#bStart|battle.start_wave|部署／间歇|进入自动交战并发出波次事件|
|J／交战中的 #bAssign|battle.aid_zone|交战、该区有压力、冷却已满|intent；压力下降，显示冷却和援护次数|
|Tab、右拖、滚轮、WASD|battle.focus / orbit / zoom / pan|战术观察获焦|移动观察点；部队与世界继续推进|
|结算确认／#btlExit|battle.exit_to_exploration|已结算|恢复探索及回报节点；原生结算可用残时玉回到本场布阵前|
|F10|chapter.quit|试玩窗口|释放场景、相机、音频句柄；下次可继续最近检查点|

实测浏览器十一项章节反馈与战场四队三波交互见 evidence 中的 ui-checks.json、web-checks.json。地图/行囊打开时 Dora 停收移动和转镜输入。原型原有卡片在章节联调模式下显示真实交存粮草、肩上粮担、残时玉及每日主支线任务。未接入的典籍、角色详情和其他页面仍是原型。

<!-- R1_RESULT -->
## R1 验收

select_squad / select_zone / move_squad / start_wave / aid_zone / focus / exit 以原生状态确认，结果见 [battleFilm](chapter_complete/evidence/battleFilm-280dd03a/web-checks.json)。行军状态显示剩余秒数与到位计力条件；原地图范围拾取独立于文字避让。输入框、页面与镜头分开处理。

交 Antigravity 复核：高机位重叠的标签、部署面板与右键拖动时的视觉关系、长对白阅读节奏。参考原图 battle-FHD-high.png 与合屏 battle-ui-silent.mp4；不更改原型布局。
<!-- /R1_RESULT -->
