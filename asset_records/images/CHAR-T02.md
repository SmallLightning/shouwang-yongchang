# CHAR-T02 · 1556 外来者主角候选 v01

年轻成年外来者，朴素青布短衣、旧麻布护腿、深木色发髻与束带，作为当前故事阶段的候选。青黛与暖石、浅灰墙形成明度区别。建模与服饰解释为游戏美术提案，待审阅浙南时代细节和 HD 四向可读性。

| 字段 | 记录 |
|---|---|
| 来源 | 项目内原创程序化体素。CHAR-001 用作体积、既有相机与脚底约定参考。未使用第三方素材或图像模型绘制人物 |
| 软件环境 | Windows 11 build 26200，CPython 3.12.10、NumPy 2.5.4、Pillow 13.0.0；Dora SSR 1.10.2.10 |
| 源与参数 | [同体积人物模型](../../tasks/YC-010A/art_models.py) 的 `person()`，0.025H体素，旋转共用骨段与服饰，1H逻辑站姿、0.27H碰撞半径 |
| 资产格式 | 四张768×501 RGBA，南/西/北/东，各 18 格，格128×167，固定脚底(64,122)；独立66×38透明软影 |
| 动作 | 待机4帧@6 fps、行走8帧@16 fps、伸手6帧@10 fps。方向为逻辑平面，行走按实际移动距离换算 |
| 后处理 | 深度面渲染，2×采样以Lanczos降至5.8纹素/世界单位；程序分格，透明背景，软影使用Pillow GaussianBlur 4.6px |
| 原件 | [各帧体素几何](../../tasks/YC-010A/VOXEL_SOURCE.json.gz) · [导出矩形](../../tasks/YC-010A/ART_EXPORT.json) · [素材](../../assets/yc-010a/) |
| 完整制作输入 | [生成程序](../../tasks/YC-010A/make_art.py) · [投影与材质](../../tasks/YC-010A/voxel_render.py) · [候选规范](../../tasks/YC-010A/ASSET_STANDARD.md) |
| 哈希 | [逐文件清单](../../tasks/YC-010A/ASSET_INVENTORY.tsv) · [全包清单](../../tasks/YC-010A/SHA256SUMS.txt) |
| 使用状态 | 与环境同场完成技术验收样本，候选未定稿，项目发布许可待负责人确认 |

[四向与交互原始帧测量和链接](../../tasks/YC-010A/FRAME_MEASUREMENTS.json) · [技术报告](../../tasks/YC-010A/REPORT.md)

