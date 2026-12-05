# 3D-SOL-001 弓箭手 v12 短袄侧开弧

2026-12-05 · TEAM-ASSET-001-B。将 v11 的六块直摆改为前后有曲率的摆片和上侧连接。两条浅麻垂带重做前向弧度，恢复在新前摆上的正面可读性。**侧开弧出现，深屈膝的几何和整套外观未通过。** [v11 基线](../archer-cuff-fold-v11/REPORT.md) · [衣装候选稿](../../../3D-SOL-001_v01/REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png) · [B 包验收](../../../../../tasks/TEAM-ASSET-001/B/ACCEPTANCE.md)

## 设计稿与实拍

| 核对项 | 结果与证据 |
| --- | --- |
| 侧摆开弧 | 静止模型同侧前后外缘的前后方向间隔从顶端约 0.28 BB 渐开到底沿约 2.89 BB，顶端另有短连接片。左侧跨步实拍能看到前后摆片分开及中间的裤面。候选图的开衩更像清楚的深 V，v12 的短袄两侧外撑较多，近看仍有硬折。 [设计稿与正侧对照](SKIRT_REFERENCE_COMPARE.png) · [开弧点位](SKIRT_SLIT_PROFILE.json) |
| 腰带与垂带 | 初试的弧摆遮住垂带。最终两条垂带贴住原腰结起点，上段沿弧摆向前放样，待机正面两条长短带均可见。屈膝时仍有遮挡和部分几何相交，深屈时只剩靠腰的浅色段。 [初试垂带遮挡](INITIAL_TAIL_OCCLUSION.png) · [最终正面待机](frames/STAND_FRONT_NEW.png) · [屈膝对照](SKIRT_MOTION_COMPARE.png) |
| 站姿与步态 | 在 v11 的站姿，六个摆片与对应大腿网格分别为 481/481 个相交时点。v12 六对均为 0。步行时，右前摆对同侧大腿从 481 降至 3，其他上述五对降至 0。步行新增右后摆与原后腰套折片相交 56 个时点。 [几何扫查](SKIRT_GEOMETRY.json) |
| 屈膝与深屈 | 普通屈膝右前摆对大腿从 481 降至 37，新增与前腰套折片相交 13 点。深屈时，左右前摆对同侧大腿分别还有 45 与 249 点，右前摆又与原连续斜背带相交 141 点、与前腰套折片相交 181 点。两条垂带也仍与右大腿相交。该动作需要继续让前摆跟随腰腿。 [深屈右侧](frames/DEEP_R_NEW.png) · [深屈左侧](frames/DEEP_L_NEW.png) |

复验使用 Dora SSR 1.10.2.17 的 22 张原图、11 组同机位同姿态对照。七段动作每段检查 481 个等距时点。局部贴合与相交部件逐项保存在几何表，当前只按表内相关部件判定。 [原图和相位](SKIRT_CAPTURES.json) · [Dora 实拍日志](DORA_SKIRT.txt)

独立复核核对了 22 张最终宿主原图与日志，逐字节重建了试件，并完整复算了深屈膝的 481 个时点。复核确认侧面有实质开衩，也看到现版外撑偏宽、深屈时前摆横翘和浅色垂带被挡。

## 文件与运行方式

v12 的可编辑源通过本机 BBMODEL 结构检查。Dora 试件以 v11 已实跑 GLB 为底座，仅替换六件摆片和两条垂带。各段网格闭合，结构检查与严格自相交检查均通过。实际 122 个网格中 114 个与 v11 一致。图集、节点和七段原轨一致。v12 整件 Blockbench 原生打开和导出仍需补证。 [可编辑源](3D-SOL-001_v12_SKIRT_EDITABLE.bbmodel) · [Dora 试件](3D-SOL-001_v12_SKIRT_DORA.glb) · [替换报告](REPACK_EXPORT.json)

- `fit-skirt.py <仓库> <v11 BBMODEL> <v11 GLB> <v08 pose-clearance.py> <候选 JSON>` 使用初试摆片和旧垂带来筛查；最终垂带修订在 [建模脚本](build-skirt.py) 的两条弧形截面中。
- `build-skirt.py <v11 BBMODEL> <v12 BBMODEL> <候选 JSON>` 生成最终编辑源。 `repack-skirt-fixture.py <仓库> <v11 GLB> <v11 BBMODEL> <v12 BBMODEL> <v12 GLB> <替换 JSON>` 生成试件。 [侧摆候选试算](SKIRT_CANDIDATES.json)
- 沿上一版的地面模型及去显示弓试件准备，使用 [捕获脚本](side-slit-probe.lua) 输出原图。 `check-skirt.py <仓库> <v11 BBMODEL> <v11 GLB> <本目录>` 复算。 `make-comparison.py <本目录> <衣装 PNG> <v12 BBMODEL>` 重建对照和前后缘点位。 [SHA-256](SHA256.txt)

v12 保存在本机 D 盘。下一轮优先收前摆近腰部的外张，处理屈膝下的前摆、垂带及腰套交界。项目正式挂点、运行尺规、整体外观和团队验收仍未通过。

