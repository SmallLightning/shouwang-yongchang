# 《守望·永昌》音频素材来源与授权清单（YC-AUDIO-001A）

## v0.3 本机 ACE-Step 生成记录（2026-12-05）

V6 当前母带使用本机便携版 ACE-Step 1.5 Turbo、配套 VAE 和 Qwen3-Embedding-0.6B。便携运行包附带 MIT 许可，模型发布清单标为 MIT。配乐使用项目场景的文字提示。使用参考音频的音效以项目既有素材为输入，由模型重新生成素材，再按事件原时长切片。各母带的原件哈希、模型输出哈希、设置和种子见 [ACE_STEP_V03.json](ACE_STEP_V03.json)。

以下为旧版音频来源记录。

> 版本：v0.1  
> 日期：2026-11-28（北京时间）  
> 适用范围：`tasks/YC-AUDIO-001A/` 内全部 53 个 WAV 音频文件（13 首音乐母版/变体 + 40 条独立音效）。

---

## 1. 总体版权与授权声明

1. **零第三方未经授权素材**：本轮交付的全部 53 个 WAV 文件均未使用任何来源不明的网络音频、未授权采样包、影视原声或第三方商业音色库。
2. **100% 本地原创程序化物理/频谱合成**：所有音频均由本机运行的原创 Python 3.12.10 + NumPy 脚本确定性生成，完全开源、可复现，无任何云端 AI 平台版权争议或订阅条款限制。
3. **商业游戏可用性**：项目团队（《守望·永昌》）对本批次全部原创脚本及生成的 WAV 母版拥有**完整自主使用与商业发行权利**，可用于后续测试、演示、公开发布及二次混音加工。
4. **未仿制任何既有作品**：所有旋律动机（水乡主题、守望主题、残时玉主题、王氏主题初稿、战场主题初稿）均为针对本作 1556 年温州水乡与「守望」主题的原创创作。

---

## 2. 制作工具、环境与复现源清单

| 项目 | 详情 |
|---|---|
| 操作系统 | Windows (AMD64) |
| 运行环境 | Python 3.12.10 + NumPy（本地离线运行，无网络依赖） |
| 核心合成引擎 | `tasks/YC-AUDIO-001A/scripts/dsp_core.py` |
| 音乐生成脚本 | `tasks/YC-AUDIO-001A/scripts/generate_music.py` |
| P0 音效生成脚本 | `tasks/YC-AUDIO-001A/scripts/generate_sfx_p0.py` |
| P1 音效生成脚本 | `tasks/YC-AUDIO-001A/scripts/generate_sfx_p1.py` |
| 自动校验脚本 | `tasks/YC-AUDIO-001A/scripts/verify_audio_assets.py` |
| 确定性随机种子 | 音乐 `2026112801`–`2026112805`；P0 SFX `2026112811`–`2026112813`；P1 SFX `2026112821`–`2026112822` |
| 授权状态 | **Original Project Asset / Commercial-Safe（项目原创，可商用）** |

---

## 3. 特殊素材说明与后续替换建议

| 资产 | 当前状态 | 建议后续增强路径 |
|---|---|---|
| `AMB_BIRDS_NATURAL.wav` | 原创程序化远景鸟鸣试验版（默认禁用） | 建议后续从 Freesound（严格筛选 **CC0 1.0 Public Domain**）或团队实地野外录制采集温州江南自然鸟鸣，并保留来源 URL、作者与 CC0 证明后再替换。 |
| 音乐三核心主题（`WATER_TOWN`、`WATCH`、`JADE`） | 原创物理建模合成试听母版 v0.1 | 当前可直接用于试听、原型节奏验收与 Dora 占位接入；若未来预算允许，可基于本轮确立的旋律动机与和声进行真实古琴/洞箫实录或商业授权音源重制母版，保留相同 Event ID 升级至 v1.0。 |
| 通用物体与校场音效 | 原创物理/模态合成母版 v0.1 | 可直接用于原型与早期实机测试；后续可根据正式动画事件帧微调时长或叠加 Foley 实录层。 |

---

## 4. v0.2 ACE-Step 1.5 生成模型与授权补充（2026-11-28）

| 项目 | 详情 |
|---|---|
| 适用范围 | `music/MUS_THEME_WATER_TOWN*.wav`、`music/MUS_THEME_WATCH*.wav`、`music/MUS_THEME_JADE*.wav`（共 11 条 v0.2 核心音乐资产） |
| 生成平台与引擎 | 本机 `ACE-Step Studio 3.8.5` / `acestep.cpp 9eb75e8`（`http://127.0.0.1:8089` 本地离线推理） |
| 使用模型 | `acestep-5Hz-lm-1.7B-Q8_0.gguf` + `acestep-v15-turbo-Q8_0.gguf` + `vae-BF16.gguf` |
| 模型开源协议 | **Apache License 2.0**（ACE-Step 官方开源权重允许商业游戏使用与二次加工） |
| 复现与追溯 | 完整提示词、负向提示词、BPM、调式与随机种子均记录于 `scripts/generate_music_acestep_v02.py`。历史运行记录和旧版原轨可从 Git 追溯。原轨见 [v0.2 提交中的原始生成文件](https://github.com/SmallLightning/shouwang-yongchang/tree/4613206793af11f41c8e2fc766f15b6a845bb9ea/tasks/YC-AUDIO-001A/music/raw_acestep_v02) |
