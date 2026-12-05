# 3D-TOL-004 铁砧 v01

E 包 zzzkf 的第一章铁匠铺静态道具候选，待团队复核。[任务 Issue #5](https://github.com/SmallLightning/shouwang-yongchang/issues/5) · [草稿 PR #16](https://github.com/SmallLightning/shouwang-yongchang/pull/16)

[参考板原图](REFERENCE.png) · [生成与审批记录](REFERENCE_PROMPT.md) · [可编辑 BBMODEL](3D-TOL-004_v01.bbmodel) · [单文件 GLB](3D-TOL-004_v01.glb) · [四视图](PREVIEW.png) · [灰模四视图](GRAY_PREVIEW.png) · [SHA-256](SHA256SUMS.txt)

## 结构与尺寸

- 结构为静态独立砧体和木台。四角木腿、围板及承托板分件，砧脚底面与木台承托面贴合。砧身上缘用实体方阶收束，锤击面为一块平面。宽面为预览正面。
- 工作尺寸为宽 24 × 高 20 × 深 16 Blockbench 单位，底面中心原点 (0, 0, 0)，+Y 向上，预览正面朝 −Z。GLB 回读外包络为宽 1.50 × 高 1.25 × 深 1.00，底面高度为 0。该比例用于本次美术预览。
- 正式宽高深（H）、运行缩放与朝向、工位碰撞和锤击锚点为 TBD。台面几何中心在 Blockbench 坐标 (0, 20, 0)，作为对线参照。与 `3D-TOL-005` 的接触姿态、与 C 包固定工位的布置及 Dora 接入由游戏线和复核人确认。

## 工具与验证

- Blockbench 5.2.2 通用模型，MCP 1.1.0。19 个可编辑方块，2 个命名分组，单张 256 × 256 调色板贴图，最近邻采样。GLB 为 19 个 mesh、19 个 primitive、228 个三角面，静态模型无蒙皮和动画。
- Blockbench 实际查看正、侧、背和高位斜俯，校验 0 错误、0 警告。GLB 由同版 Blockbench glTF 导出封装。回读确认内嵌 PNG 与 BBMODEL 内嵌 PNG 逐字节相同。
- Blender 5.2.3 独立导入通过，确认两组节点、几何包围盒、地面接触、UV 及内嵌贴图。Dora 实机、正式工位碰撞及锤击联动待验证。

## 来源与授权

造型来自本包任务卡和项目原创生成参考板，使用团队木箱图作为小体素风格参照。模型几何和贴图由本次工作生成。原始图和实际发送提示词随件保存。当前用途为本项目私有仓库内部复核，外部再分发许可由项目负责人确认。
