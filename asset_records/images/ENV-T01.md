# ENV-T01 · 1556 码头、街市和主桥精致小体素候选 v01

| 字段 | 记录 |
|---|---|
| 用途 | YC-010A 独立 Dora 预览，内弯码头—水乡街市—主石桥，保留 MAP-007 C 数据与通行 |
| 来源 | 项目内原创程序化体素几何，位置和尺寸来自 MAP-007 C，家具规范来自 YC-008A。无第三方纹理、采购素材或照片参与导出 |
| 实际工具 | Windows 11 build 26200，CPython 3.12.10、NumPy 2.5.4、Pillow 13.0.0、Shapely 2.2.0；Dora SSR 1.10.2.10 |
| 产制参数 | 固定种子 2026112610，体素格长0.019–0.066H，4.5纹素/世界单位，2×采样，再用Lanczos降至导出尺寸；分层 RGBA PNG、透明背景 |
| 完整程序化制作输入 | [导出脚本](../../tasks/YC-010A/make_art.py) · [建筑/器物模型](../../tasks/YC-010A/art_models.py) · [投影与材质](../../tasks/YC-010A/voxel_render.py) · [任务要求](../../tasks/YC-010A/PROMPT.md) |
| 原始资产 | [格网三维游程源](../../tasks/YC-010A/VOXEL_SOURCE.json.gz)、[位置/边界/分层](../../tasks/YC-010A/ART_EXPORT.json)、[游戏导出](../../assets/yc-010a/) |
| 引擎处理 | Sprite 以原占地和部件层挂载，局部水面底色修整、克制动态纹理、树冠淡出；底色/物理和未完成街段复用白盒 |
| 原件与逐文件哈希 | [尺寸与哈希](../../tasks/YC-010A/ASSET_INVENTORY.tsv) · [交付校验](../../tasks/YC-010A/SHA256SUMS.txt) |
| 使用状态 | 仅独立预览，部件布局及场景质量待复核。来源为项目原创，第三方素材授权不适用，正式发布许可由项目负责人确认 |

REF-001、IMG-001 指导整体风格和水乡材质。另生成的 [IMG-002](IMG-002.md) 是独立材质参考。运行卡片由程序化几何导出。

[实机报告](../../tasks/YC-010A/REPORT.md) · [团队标准候选](../../tasks/YC-010A/ASSET_STANDARD.md)

