# 《守望·永昌》V6 真人精修 & 无跳变 60 FPS 合批终审验收报告（V6-polish Final）

- **验收角色**：泠朔（总控设计与验收）
- **验收对象**：`tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/`（含现代动作键鼠/技能精修 + 1:1 常驻静态合批收口，线程 `01a20e73-6980-7240-85b8-5f0aceb67ca8`）
- **验收结论**：**全面通过（PASS，零瑕疵终版收口）**
- **验收时间**：2026-11-29 18:00（北京时间）

---

## 一、全部 7 项真人精修 + 性能收口实视核验

1. **【图 1】防区快捷键与引导统一为 `Z / X / C`** — **PASS**
   - `review/v6p-intel-icons-and-zxc-QHD.png` 右上实视通过：`Z / X / C` 分别观察第 1/2/3 防区，与高光引导同步。
2. **【图 2】敌情浮卡与提示框全面配体素图标** — **PASS**
   - `review/v6p-intel-icons-and-zxc-QHD.png` 左上 & `review/v6p-mouse-skills-hud-QHD.png` 实视通过：步卒盾徽、弓手弓徽、云梯徽章与推荐兵种图标直接与象牙白前景字同层渲染，清晰利落无黑框遮挡。
3. **【图 3】`运料河岸` 等全阶段驻军零穿墙** — **PASS**
   - `review/v6p-no-clip-wall-and-torch-QHD.png` 实视通过：施工初期 360 位、半高墙期 360 位、落成期 432 位全数避开墙体/水面/障碍，运料河岸 30 人方阵齐整立于空地零穿墙。
4. **【图 4】城墙火把与梯口红箭紧贴墙冠无悬空** — **PASS**
   - `review/v6p-no-clip-wall-and-torch-QHD.png` 右上/左下实视通过：火把支杆与预警红箭严贴当期实测墙冠表面，无任何悬空穿帮。
5. **【图 5】高台/城墙边缘按 `Space` 顺畅跳下** — **PASS**
   - `review/v6p-ledge-jump-down-QHD.png` 实视通过：主角从 2.25H 城墙边缘按 `Space` 顺畅抛物线跃落草地，第三章探索从河岸跑跳入河直接衔接踏水涟漪。
6. **【现代 3D 动作键鼠体系 + `Alt` 呼出鼠标 + 写入引导】** — **PASS**
   - `review/v6p-mouse-skills-hud-QHD.png` & `review/v6p-intel-icons-and-zxc-QHD.png` 实视通过：跟拍视角默认鼠标自由转镜头、按住 `Alt` 呼出鼠标点 UI、鼠标左键挥剑/鼠标右键格挡弹反，底部 HUD 全图标化（`icon_lmb.png` / `icon_rmb.png`）并接入高光引导。
7. **【主角 2 大剑术武学技能】** — **PASS**
   - `review/v6p-mouse-skills-hud-QHD.png` 实视通过：`[E]` 惊鸿破浪斩（5.00H 直线突进斩阵，6s 冷却）与 `[R]` 回风落雁诀（360° 3.8H 环形剑气旋风，削减 Boss 架势，10s 冷却），带图标/冷却遮罩/倒计时与 Effekseer 特效。
8. **【1:1 常驻静态合批 — 零地形跳变 + 201 活人高低机位双锁 60 FPS】** — **PASS**
   - `review/v6p-overview-seamless-60fps-QHD.png` 实视通过：4 个常驻静态合批网格替代 66 个散装场景节点，跨越 `56H / 49H` 缩放阈值**地形像素差 = 0**；
   - FHD 第四章第三波（**201 活人峰值**）：
     - **三营集中高位总览**（`seamless_overview`）：从 `24.63 FPS` 跃升至 **59.65 FPS**（P95 `16.671 ms`，P99 `16.899 ms`）
     - **三营集中近景**（`seamless_near`）：**59.87 FPS**（P95 `16.676 ms`，P99 `16.944 ms`，122.2 Draw Calls）

---

## 二、独立发布包与基线保护

- 独立绿色分发包（`902` 文件，ZIP SHA-256 `e01f214d...ed28`）已在纯隔离解压环境通过全部 9 项回归（`entrySmoke / journey / reload / v6Rules / v5Second / v6Polish / v6Static / v5Dense / v6Wide`）；
- `29,546` 个受保护历史基线文件 SHA-256 全部 PASS。
