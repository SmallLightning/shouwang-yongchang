# 弓箭手 v03 可编辑 Blockbench 工程

2026-12-05 · TEAM-ASSET-001-B。把 [v03 的本地试装](../REPORT.md) 还原为同版可编辑工程。保留 R1 的 Generic 格式、v04 的原项目尺度，以及原 63 个分组和七段动作。角色高 34.75 Blockbench 单位，连同持弓和满囊的静止装配范围为 16.582 × 34.750 × 21.399 单位。 [可编辑工程](3D-SOL-001_v03_EDITABLE.bbmodel) · [比例与组件计划](PLAN.json)

## 可编辑内容

- 角色有原来的 107 个方块，交领两块仍能独立修改。跨胸前带、后带和两段肩桥为四个独立方块，共计 111 个方块。
- 五箭箭囊包含囊身、原背带及五个可独立选择的箭槽。它和跨胸带挂在 Chest 下。C4 弓的弓身、握把、弓弦挂在 HandL 下。有十个可编辑装备网格，保留原面、UV 及图片来源。
- 五张 PNG 贴图已内嵌，也单独保存在同目录的 `textures` 中。在空目录只复制单个 BBMODEL 再打开，五张内嵌贴图均加载成功。 [单文件回读](BLOCKBENCH_STANDALONE.json) [素材与尺度](PARITY.json) · [逐支选择记录](BLOCKBENCH_SELECTION.json)

## 原机复验

| 项目 | 原机结果 |
| --- | --- |
| 打开与贴图 | 在隔离的 Windows Blockbench 5.2.2 中原生打开。五张贴图均有解码尺寸，正面能辨认跨胸带和左肩后箭羽。 [正面原图](BLOCKBENCH_FRONT.png) |
| 独立部件 | 五个箭槽在软件里逐一单选，肩桥也能单选并读取编织麻带贴图。 [后斜选箭原图](BLOCKBENCH_REAR_SLOT.png) · [选择回读](BLOCKBENCH_SELECTION.json) |
| 编辑保存 | 通过 Blockbench 自身保存接口生成测试副本，重开后编辑一段肩桥并撤销，尺寸精确回到编辑前。原交付文件保持原样。 [编辑与撤销](BLOCKBENCH_EDIT_CHECK.json) |
| 姿态 | 原生时间线查看 `Walk` 0.5 秒和 `CrossArms` 0.23333375 秒。步行显示 C4 弓，屈臂预览隐藏弓，沿用 Dora 的佩戴检查口径。 [步行](BLOCKBENCH_WALK.png) · [屈臂](BLOCKBENCH_CROSSARMS.png) |
| 与 v03 对齐 | 对软件实际渲染的顶点和 UV 回读。在静止、步行、屈臂及另存重开静止四组姿态中，抽核交领两块、麻带四件、五箭装配及对应姿态使用的 C4 弓。坐标分量最大偏差约 0.000001426 Blockbench 单位，UV 一致。 [逐件对照](NATIVE_PARITY.json) · [原机顶点回读](NATIVE_CAPTURE.json.gz) |

项目的方块结构校验通过。专用验证脚本另核对十个装备网格的四边面、材质、UV 及所属组。独立复核确认了四个麻带方块及区分不同动作的核对范围。

**可编辑源已经验证。整套佩戴外观仍未通过。** 肩桥贴合、腰带的实际固定和项目正式挂点仍待完成。工程中的装备容器用于本地编辑和试装。 [v03 外观验收](../REPORT.md)

此工程的原生二进制导出已补做 Dora 状态和挂点探针。分件版能切换五箭、四箭和空囊。动态挂接探针仍未到预期位置。 [原生导出和状态复验](../native-export-v01/REPORT.md)

## 复现

在 D 盘准备 v03 隔离试景后，运行 `build-editable.py <仓库> <v03 试景目录> <新的工程目录>`。在 Blockbench 5.2.2 打开生成的 BBMODEL。用 `read-native-geometry.js` 回读静止、步行、屈臂和另存重开四组视图，并将对应快照保存在 D 盘。运行 `check-native-parity.py <仓库> <v03 试景目录> <原机回读目录> <本记录目录>`，用原生实际顶点复核同版 GLB。
