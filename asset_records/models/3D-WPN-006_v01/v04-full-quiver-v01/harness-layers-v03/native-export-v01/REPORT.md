# 弓箭手 v03 原生 GLB 与 Dora 状态验证

2026-12-05 · TEAM-ASSET-001-B。这一轮从已验证的 [可编辑工程](../editable-source-v01/REPORT.md) 走完 Blockbench 5.2.2 原生导出和 Dora 1.10.2.17 隔离播放。分件版验证了五箭、移除第 3 支、空囊和恢复。**正式运行时挂接和整套佩戴外观仍未通过。**

## 两种原生导出

| 路线 | 原生文件与实拍 |
| --- | --- |
| 分件 GLB | 187 个节点、121 个网格，保留五个可独立寻址的箭槽和三件 C4 弓组件。Dora 载入全部 7 段动作。本次状态试装采用这份直接导出。 [原生分件 GLB](fixtures/native-parts.glb) |
| 蒙皮 GLB | 67 个节点，使用 66 个关节将几何合并成一个网格，五个箭槽的独立节点消失。Dora 能加载和播放，待机实拍的腰带面和垂带出现可见差异。该版本只保留为导出对照。 [原生蒙皮 GLB](fixtures/native-armature.glb) |

两个 GLB 内嵌的五张贴图与 v03 分件试装图集的 RGBA 可见像素一致，保留最近邻采样和七段动作。离线计算检查了两个文件实际被索引引用的顶点，静止及三组同姿的坐标或 UV 任一分量的数值偏差均小于 0.000000157。Dora 蒙皮版的腰带画面差异因此仍需从运行时路径单独定位。首次诊断图片的屈臂分件图曾因选错运行材质序号而留下弓，该图只作诊断。 [贴图和节点核对](NATIVE_EXPORTS.json) · [原生文件离线对比](ARMATURE_BIND_COMPARE.json) · [首次实拍诊断](EXPORT_DORA_COMPARE.png)

## 五箭、四箭、空囊和去弓

状态试件从分件版剪掉对应名称的节点和连接，其余几何、材质及动画 buffer 均未修改。Dora 只在同一暂停动作相位切换模型实例。恢复前后机位、动作时间和角色位置一致。 [精确删减清单](STATE_VARIANTS.json) · [15 张状态原图与结果](DORA_STATE_RESULTS.json)

| 同姿切换 | 原图差异 |
| --- | ---: |
| 待机后斜 · 五箭至移除第 3 支留四箭 | 61 个像素 |
| 待机后斜 · 五箭至空囊 | 1,555 个像素 |
| 待机高俯 · 五箭至空囊 | 1,963 个像素 |
| 待机后斜及高俯 · 恢复满囊 | 各 0 个像素 |
| 步行 · 移除第 3 支／全部移除 | 159／1,005 个像素 |
| 屈臂去弓 · 满囊至空囊 | 224 个像素 |

高俯可看出空囊袋口和内部。去弓屈臂的原图仍保留全囊和四段跨胸带。本轮执行的是预制状态互换，正式抽箭的动画事件、逐节点切换和游戏状态接线仍待完成。 [实拍对照图](DORA_STATES_COMPARE.png) · [正确去弓原图](frames/states/WORN_CROSS.png)

## 动作穿插和挂点

用原生分件 GLB 的实际层级、动画曲线及四类三角几何重新检查：待机、步行、抬臂、屈臂、转头、屈膝、深屈七段各 481 个时点，均未检出配装严格表面横穿。持弓组合限待机、步行，并保留左手握位。有限采样覆盖的是这些姿态和受测部件。 [原生运动数据](DIRECT_MOTION.json)

正式动态挂点仍不通过。这套试景对 Chest 和 HandL 调用 Dora 的挂接接口返回成功。实际画面中，紫色 Chest 探针在三段动作里都停在图像 Y≈584 的脚边；按导出动画算出的参考点在 Y≈278–291。引擎挂接的青色 HandL 探针未在同视角显露，而离线位置对照在三姿态中都可见。第一场探针坐标也逐次原样返回局部输入，不能作为世界位置通过的证据。已分别用基线、实际挂接画面和离线对照图保留这个结果。 [挂点探针原图对照](DORA_ATTACHMENT_COMPARE.png) · [色块位置数据](DORA_ATTACHMENT_RESULTS.json) · [静态挂接原图](frames/attachments/Idle_ATTACHED.png)

独立复核检测了原生文件与宿主输入的哈希、箭槽删减、五张贴图及满囊恢复。肩桥与衣领间的细缝、腰带固定方式及正式游戏挂点继续列在验收缺项中。 [v03 佩戴对照](../REPORT.md)

后续用同一角色实例的七个常驻部件验证了实时显隐和配装随动。连续步行中无需重新播放即可切换五箭、四箭、空囊和恢复。 [实时运行替代和复验](live-bind-v01/REPORT.md)

## 复现

D 盘 Blockbench 打开 `3D-SOL-001_v03_EDITABLE.bbmodel`，分别按 `export-parts-binary.js` 和 `export-armature.js` 的参数调用原生 glTF 编码器。将二进制分别保存为 `native-parts.glb` 和 `native-armature.glb`。运行 `audit-native-exports.py <仓库> <v03 分件试景目录> <两份原生导出目录>` 和 `make-native-states.py <仓库> <原生分件 GLB> <状态输出目录>`。

在 D 盘隔离 Dora 放入上述 GLB 和 [v03 的原分件试景文件](../REPORT.md)，分别在 `SmokeAssets/blockbench-v03-runtime`、`SmokeAssets/blockbench-v03-states` 运行 `native-probe.lua`、`state-probe.lua`。挂点另用 `make-markers.py <仓库> <native-worn.glb> <挂点试景目录>` 生成颜色探针及参考轨道，在 `SmokeAssets/blockbench-v03-attach-b` 运行 `attachment-probe.lua`。
