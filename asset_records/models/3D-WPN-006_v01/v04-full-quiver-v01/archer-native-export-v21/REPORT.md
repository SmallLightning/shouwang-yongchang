# 3D-SOL-001 v21 Blockbench 原生端点与 Dora 动作复验

**两份端点 BBMODEL 均已在 Blockbench 5.2.2 打开并原生导出，从两份原生 GLB 组装的 Dora 运行件通过本轮复验。服装整体验收仍未通过。**

![Blockbench 端点与 Dora 同姿势对照](NATIVE_TO_DORA_COMPARE.png)

## 验收证据

| 检查 | 结果 |
| --- | --- |
| 原生打开和导出 | 独立 Blockbench 实例实际打开中性形状与深屈形状。两份原生 GLB 均有 122 个网格、194 个节点、7 段动作、48 条原动作通道和 5 张内嵌贴图。 |
| 贴图画布 | 初次导出出现透明 16×16 占位，Dora 同机位没有绘出角色。重新初始化材质画布后，5 张内嵌贴图解码 RGBA 与已验 v20 一致。[原生响应与复导证据](NATIVE_PROVENANCE.json) |
| 短垂带旋转 | 初版原生导出与 v20 的短垂带深屈旋转不同。Blockbench 预览读取到 ZYX 顺序。更新中性和峰值端点源中的同一组 99 个旋转键，复导后的四元数和时点与 v20 一致。其他源元素未改。 [旋转证据](ROTATION_RECONCILIATION.json) |
| 原生端点一致性 | 两端点的基础拓扑、动画轨和贴图相同。左右两片前摆的位置、法线构成两个端点间的形状差。 |
| Dora 组装 | 以中性端的原生 GLB 为底座，从峰值端点得到两片前摆的顶点和法线差，只为 DeepBend 添加两条形变权重通道。 [组装输入与 SHA](NATIVE_RUNTIME_EXPORT.json) |
| 同机位 Dora 实拍 | 与 v20 的 11 组对照逐像素相同。22 张原始 PNG 与最终宿主逐哈希一致。 [逐组截图时点和 SHA](FOLLOW_CAPTURES.json) |
| 密集几何 | 七段动作，各 481 点、159 对局部件。逐相位穿插与 v20 相同，六片衣摆未检出自相交。DeepBend 骨架矩阵一致，Walk 后摆局部矩阵分量最大数值差约 0.00000536。 [逐阶段证据](NATIVE_RUNTIME_GEOMETRY.json) |
| 独立重新导出 | 中性端逐字节一致。峰值端的内嵌图片写入缓冲顺序不同，逐图 PNG 数据、所有顶点与动画 accessor 数值一致。 [原生复导记录](NATIVE_PROVENANCE.json) |

## 文件

- [中性 BBMODEL](3D-SOL-001_v21_NEUTRAL_EDITABLE.bbmodel) · [Blockbench 中性原生 GLB](3D-SOL-001_v21_NEUTRAL_BLOCKBENCH_NATIVE.glb) · [应用原图](V21_NEUTRAL_BLOCKBENCH_PREVIEW.png)
- [峰值 BBMODEL](3D-SOL-001_v21_PEAK_EDITABLE.bbmodel) · [Blockbench 峰值原生 GLB](3D-SOL-001_v21_PEAK_BLOCKBENCH_NATIVE.glb) · [应用原图](V21_PEAK_BLOCKBENCH_PREVIEW.png)
- [Dora 动态 GLB](3D-SOL-001_v21_NATIVE_DORA.glb) · [Blockbench 双端点复导脚本](export-endpoints.ps1) · [标准 glTF 形变组装脚本](assemble-native-endpoints.py)

两份 GLB 分别为原生导出的静态形状端点，各自带同一套骨架动画。Dora GLB 包含两前摆的连续形变轨道，权重由本地组装脚本添加。完整动态 GLB 的 Blockbench 单文件原生导出及正式游戏接入仍未完成。Dora 的对照镜头统一临时隐藏弓。

深屈膝右前摆仍与右护腕相交 37 点，对短、长垂带分别有 18、12 点。深屈前摆上掀偏硬，腰带、腰结与设计稿还有差别。 [上一版的设计对照与剩余差异](../archer-skirt-lining-v20/REPORT.md)
