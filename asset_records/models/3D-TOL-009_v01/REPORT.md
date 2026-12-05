# 3D-TOL-009 训练靶 v01

首轮 E 包候选，等待团队审图、验收及运行接入。任务 [Issue #5](https://github.com/SmallLightning/shouwang-yongchang/issues/5)，提交 [PR #16](https://github.com/SmallLightning/shouwang-yongchang/pull/16)。

[参考板原图](REFERENCE.png) · [提示词和审图状态](REFERENCE_PROMPT.md) · [编辑源](3D-TOL-009_v01.bbmodel) · [单文件 GLB](3D-TOL-009_v01.glb) · [贴图预览](PREVIEW.png) · [灰模预览](GRAY_PREVIEW.png) · [SHA-256](SHA256SUMS.txt)

## 结构与接口

带倾角的靶盘、架和独立靶心。正式靶宽、靶心接口和命中显示待游戏线。

GLB 独立回读外包络宽 × 高 × 深为 1.25 × 1.5014 × 0.7031，约合 20.0 × 24.022 × 11.25 BB 工作单位。导出包围盒底部 Y = 0.0，+Y 为上。源项目建立在编辑坐标零点，预览由北、东、南和西北高位查看。该数值为编辑工作尺寸。正式 H、运行朝向、碰撞、安装和交互锚按任务卡仍为 TBD。

## 实测与来源

Blockbench 5.2.2 Generic Model 校验无错误和警告。检查了灰模和贴图四视图。Blender 5.2.3 独立导入通过，读到 3 个分组、39 个网格、468 个三角面及内嵌 256 × 256 贴图。GLB 内嵌 PNG 与 BBMODEL 内嵌 PNG 一致。Dora 实机及正式接口验证待安排。

造型来自本包任务卡和项目原创参考，贴图及几何为本次制作，当前供私有仓库内部复核，外部再分发许可由项目负责人确认。
