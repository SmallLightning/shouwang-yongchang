# 《守望·永昌》全战役 V4（Effekseer 原生 3D 特效与最终 UI 精修）验收报告

- **验收角色**：泠朔（总控设计与验收）
- **验收对象**：`tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v4/`
- **交付线程**：主制作 Codex 线程 `01a20e73-6980-7240-85b8-5f0aceb67ca8`
- **验收结论**：**全面通过（PASS，作为晨间最终参赛候选版本收口）**
- **验收时间**：2026-11-29 03:10（北京时间）

---

## 一、实视审图核查（QHD 原图逐张复核）

1. **6 组 Effekseer 原生 3D 特效总览**（`review/v4-effekseer-vfx-plate-QHD.png`）
   - 全部 6 组特效（破阵重击刀光、玉光闪步/回溯环、众志成城号角金红气浪、火油罐爆燃与黑烟、浪人头目破架金白爆星、小馆珍品出锅金星热气）均与明代温州水乡低多边形体素美术统一，色彩明快且边界利落，无贴图破面、无黑边矩形、无过度过曝遮挡角色。
   - 经 `pixel_diff.csv` 逐项验证，6 组特效在 QHD 分辨率下均产生 `38,000 – 83,000` 级实打实的画面像素变化，确认为实机触发渲染而非静态假图。
2. **第四章守城高潮实机帧**（`review/v4-siege-climax-QHD.png`）
   - 城门前火油爆燃、云梯搭城墙、城上守军与城下混战同屏清晰；左下角 `众志成城 [Q] 100%` 充能满格朱红金辉状态醒目，HUD 各模块零重叠、零串层、零不明黑框。
3. **宣纸竖排《家风手札》精修帧**（`review/v4-paper-centered-QHD.png`）
   - V3 中略偏的 `收好信笺` 按钮已精准居中（QHD 实测偏差 `-2.0px`），宣纸留白、竖排版式与朱砂印章质感完整统一。

---

## 二、引擎兼容与性能指标复核

- **Effekseer 兼容方案**（见 `EFFEKSEER_VFX_REPORT.md`）：
  - 保留可编辑的 Effekseer 1.80.8 `.efkefc` / `.efkproj` 源文件，通过 Effekseer 1.70e `-cui` 导出 Dora SSR 1.10.2.10 原生支持的 SKFE 1710 `.efk`；
  - 由 `EffekManager.lua` 将各槽位 `EffekNode` 渲染至独立 `256×256` 透明 `RenderTarget` 后再合成到 `Surface3D`，彻底规避了 Dora `EffekNode` 后处理吞掉 ImGui / DrawNode 面板的引擎坑点。
- **FHD 高压满载压测**（`performance.csv`，第四章第 3 波全程：含号角齐射、火油爆燃、头目破架、29 次重击连招）：
  - **低视角**：**59.97 FPS**（4,943 帧，P99 `16.78 ms`，最大帧耗 `26.99 ms`，`164` Draw Calls）
  - **高俯瞰视角**：**59.98 FPS**（4,932 帧，P99 `16.81 ms`，最大帧耗 `17.21 ms`，`141` Draw Calls）

---

## 三、全量回归与基线只读守卫

- **主线与自由家园回归**：全 32 个剧情/流程节点、18 个守城波次、跨进程读档续玩、8 种直达入口模式（`campaign` / `homestead` / `chapter1`–`chapter4` / `epilogue` / `battle`）全部通过。
- **资产与音画核验**：59 条 48kHz/16-bit 音频与 15 枚体素 UI/道具/兵种图标全部正常加载；`review/v4-master-showcase.mp4`（42.88 秒 PID-loopback WASAPI 音画实录）解码校验通过。
- **只读基线完好**：`26,394` 个受保护基线文件（含 `YC-012A`、`MAP-003/MAP-007`、`yc-ui-research`、`yc-dora-ui-test`、R1–R8、V1–V3）SHA-256 全部一致，零越界修改。

---

## 四、终审结论

`full_campaign_v4` 已无视觉、排版、交互、性能或回归瑕疵，达到参赛级收口水准。正式批准收口，终止通宵定时巡检，移交浮风晨间试玩验收。
