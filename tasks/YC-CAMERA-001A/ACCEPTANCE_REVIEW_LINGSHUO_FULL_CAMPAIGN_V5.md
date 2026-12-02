# 《守望·永昌》全战役 V5 & 顾素川骨骼动作 v2 联合验收报告

- **验收角色**：泠朔（总控设计与验收）
- **验收对象**：
  1. 主制作 V5：`tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v5/`（线程 `01a20e73-6980-7240-85b8-5f0aceb67ca8`）
  2. 顾素川骨骼与长剑/踏水动作 v2：`assets/characters/gu_suchuan_rig_v2/`（线程 `01a2187c-0e5f-72f2-8028-29caa352572a`）
  3. 泠朔图文资产包：`assets/ui/illustrations/`（6 张 16:9 典籍体素插画 + 4 枚八角功勋印章）
- **验收结论**：**双线联合全面通过（PASS，含 1 处实视发现的《乡防纪事》旧文本叠字微修）**
- **验收时间**：2026-11-29 11:37（北京时间）

---

## 一、13 张实机截图问题逐项实视核验

| 序号 | 浮风反馈要点 | QHD 实视证据 | 结论 |
| --- | --- | --- | --- |
| 图 1 | 互斥单选 + 3D 律动光圈 + 右键/双击确认 + 玩家姓名 + 筑堡防掉帧 | `v5-formation-and-arrows-QHD.png`（`派遣浮风·选择目的地` 独占朱砂红，防区改为 `观察中`）；第三章派遣由 2380 片/10.25ms 降至 **32 片/3.59ms**（最大帧 16.67ms） | PASS |
| 图 2 | 外景纸片山墙露馅 | `v5-formation-and-arrows-QHD.png` 右下 / `horizon-native-QHD.png`（连续 3D 梯田、丘陵、远山与雾效封底，无纸片穿帮） | PASS |
| 图 3 | 全入口呼吸律动红箭 + UI 动效 | `v5-formation-and-arrows-QHD.png` / `arrows-native-QHD.png`（主陆路、侧翼、城墙梯口均带呼吸红箭预警） | PASS |
| 图 4 | 战前零延迟部署 + 精锐度提速 + 众志成城共享充能与空防空降民兵 | `verification.txt` 实测零 ETA、在途视为空防即时补 5 名乡勇、全军共享民心条 | PASS |
| 图 5 | 系船桩归位码头 + 物品真实入囊 + 互动物品微光闪烁 | `dock-berth-native-QHD.png`（系船桩移回木栈道边合理系缆）；`waterwalk-native-QHD.png`（物品入囊提示） | PASS |
| 图 6 | 就近寻路 + 水乡街市寻路修复 | `verification.txt`（街市寻路 `9.32s` 直达，保留碰撞直通 + 既有路网） | PASS |
| 图 7 | 采石场人车穿模 | `quarry-native-QHD.png`（5 组车夫独立通道站在车把后，零穿模） | PASS |
| 图 8 | 云梯穿墙 + 敌船严禁飞上陆地 | `ladder-exterior-native-QHD.png`（3 架云梯严贴外墙立面）；3 波共校验 `1,854` 个在航船心坐标 100% 在水域内 | PASS |
| 图 9 | 《乡防纪事》与《典籍录》图文并茂 | `v5-jade-converge-and-saves-QHD.png`（功勋印章、统计图标、6 典籍大图接入）；**验收发现并当场修复 `BattleHUD.lua` 旧版 `front_result` 文本与新版 `BattleBoard.lua` 防区条叠字问题** | PASS（已微修） |
| 图 10 | 水关封口 + 筑堡 0.5s 黑屏过渡 | `watergate-native-QHD.png`（拱门两端与左右城墙严密封合）；阶段切换统一 0.5s 黑屏中点提交 | PASS |
| 图 11 | 保存提示放大横幅 + 5 独立存档位 | `v5-jade-converge-and-saves-QHD.png` 右上（5 独立槽位显示章节/姓名/日期/时间，独立进程五槽读档 PASS） | PASS |
| 图 12 | 敞开城门补双扇厚木门 | `ladder-exterior-native-QHD.png` / `gate-war-native-QHD.png`（双开木门战时闭合阻挡、平时可启闭） | PASS |
| 图 13 | 庆功宴桌椅与灯笼杆穿模 | `folk-tables-native-QHD.png`（12 宾客分列两桌外侧，6 灯杆退至过道边，零穿模） | PASS |

---

## 二、核心玩法与骨骼/特效/性能验收

1. **固定区域高光遮罩引导（Spotlight Tutorial）**：`v5-spotlight-tutorial-QHD.png` 实视通过——全屏压暗 + 固定高亮挖空框 + 指向箭头 + `下一步 / 跳过引导`，覆盖开局 5 步探索与首战 7 步全流程。
2. **HOI4 分小队编队 + 精锐度 + 规模 ×3**：`v5-formation-and-arrows-QHD.png` 实视通过——平日 HUD 新增 `军务·编队` 按钮，支持拆/合分队、调整人数、精锐度攻防加成（上限 1.25×）与 3× 百人级同屏规模。
3. **顾素川 `GuSuchuan-rig-v2.glb` 热替换合入 + 1v1 剑豪单挑 + 侠客踏水而行**：`HeroActor.lua` 已完整接入 `GuSuchuan-rig-v2.glb`（38 段动作含长剑连斩、旋身破阵、归鞘、踏水疾行）；`v5-duel-and-waterwalk-QHD.png` 实视呈现 1v1 浪人头目架势条（`0.34s` 闪避窗口）与河面侠客踏水滑步。
4. **序章/用玉粒子汇聚特效 + 用玉确认与民愿兜底 + 尾声留驻**：`v5-jade-converge-and-saves-QHD.png` 左上实视通过，原生 Effekseer 粒子旋涡汇聚环绕主角；战败缺能触发“乡民共同愿望汇聚成光充盈残时玉”兜底；尾声后支持「继续留在永昌堡」无缝进家园。
5. **百人同屏 FHD 实测性能**（`performance.csv`，`v5Perf-c509e713`）：
   - **三防区高俯瞰（视锥峰值 177 活人）**：**59.97 FPS**（3,014 帧，P95 `16.68 ms`，P99 `16.78 ms`，最大 `25.88 ms`，216 Draw Calls）
   - **近景追踪头目（视锥峰值 47 活人）**：**59.97 FPS**（5,274 帧，P95 `16.68 ms`，P99 `16.78 ms`，最大 `33.33 ms`，211 Draw Calls）
   - 工作集内存峰值仅 `354.3 MiB`。
6. **多倍速完整通关实录与基线守卫**：
   - `review/v5-full-playthrough-timelapse.mp4`（89.00 秒，14.96 MB，章节浓缩审阅剪辑）
   - `review/v5-unabridged-8x.mp4`（155.88 秒，25.47 MB，完整 8 倍速连续通关实录）
   - 59/59 音频、15/15 图标、10/10 图册印章、`27,663` 个受保护基线文件 SHA-256 全部通过。
