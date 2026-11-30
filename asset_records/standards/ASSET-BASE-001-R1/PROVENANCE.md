# 母版来源与验证

来源为团队 `ASSET-BASE-001-R1` 技术候选。用于《守望·永昌》私有协作审阅。项目版权与对外再分发条款由负责人确认，第三方依赖按各自的源许可使用。当前包不授予额外的素材或代码许可。所含木箱风格参照与顾溯川概念各有单独项目记录。

## 依赖来源

分发包仅提供工具脚本与依赖版本，安装时按 Python 包各自的许可。验证环境的分发元数据记录 NumPy 2.5.4 为 BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0；Pillow 13.0.0 为 MIT-CMU。Blockbench 与 MCP 插件来源见组员指南。

## 复用范围

- 原报告记录独立贴图与自动图集回读，真实区域覆盖与保留，27 骨核心、36 骨扩展、单蒙皮网格、单 primitive 和单材质验证。编辑模板、全部 18 个示例模块版本，以及 A/Hero 两组原始产物来自原 R1。
- 原 R1 在 Dora SSR 1.10.2.10 的独立场景加载 A/B/C/Hero 与旧顾溯川并实测动作。尺寸对照为裸身 33.585 BB = 2.0990625 GLB，+Y 为上，−Z 为源模型正面。该结果只覆盖报告里的样件、角色体型与测试场景。
- 原专项报告为 `ATLAS_PACKING_REPORT.md`、`BODY_COVERAGE_REPORT.md`、`SKELETON_COMPATIBILITY_REPORT.md` 和 `DORA_VALIDATION_REPORT.md`。R1 忽略旧持握的绝对位置差后仍有腕、手指轨迹偏差，不能直接承诺旧动作适配。原包留存，未升级正式顾溯川。
- 现有候选采用离线动画和 GLB 蒙皮。Dora 公开运行接口的内部关节改写、IK、运行时混合及新体型共用绑定仍按单项验证。

## 本次验证

- 原清单文件的 SHA-256 为 `b0db4649167b640acff885bccb750cfc999998b61790aa7a812260e5f297878d`。77 个选取文件先与原 R1 SHA-256 一致后才复制。
- 分发版只改写 `tools/library.py`、`tools/build.py` 和 `tools/export.py` 的便携部分。移除旧主机目录和建包时隐式读取旧顾溯川；导出支持本机 URL 与单个装配名。
- 在全新的工作目录使用分发文件验证：18 个模块版本通过 lint，A/B/C/Hero 四套装配通过，四张重建 atlas 与原 R1 字节一致。对原 R1 对照 glTF 档验证 GLB 打包，四套读回的关节数分别为 27/27/27/36，均为一个网格、一个 primitive、一张内嵌纹理和一个材质。当前便携包未重新启动 Blockbench 或 Dora 实机。
- 来源跟踪见 [R1_SOURCE_SHA256SUMS.txt](R1_SOURCE_SHA256SUMS.txt)，本目录分发版见 [SHA256SUMS.txt](SHA256SUMS.txt)。同名工具在两份校验表有不同摘要时，对应上面的便携修改。
