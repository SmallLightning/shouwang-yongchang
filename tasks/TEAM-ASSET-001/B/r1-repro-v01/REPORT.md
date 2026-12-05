# B 包四角色 R1 装配复验

2026-12-03，Windows，Python 3.12.16、NumPy 2.5.4、Pillow 13.0.0。按 [B 包验收表](../ACCEPTANCE.md) 和 [R1 生产接口](../../../../asset_records/standards/ASSET-BASE-001-R1/MODULE_STANDARD.md)，在 D 盘干净副本套用团队版 `lint.py` 和 `build.py`。母体与四个角色共 17 个模块版本通过 lint，四个角色各使用 4 件独立模块与同一母体。

| 资产 | 模块数 | 复装方块数 | GLB 顶点 | 带几何的骨数 | 补充动作 |
| --- | ---: | ---: | ---: | ---: | --- |
| 3D-SOL-001 弓箭手 | 4 | 107 | 2,568 | 21 | 无 |
| 3D-SOL-002 长枪兵 | 4 | 109 | 2,616 | 20 | 无 |
| 3D-SOL-003 刀盾兵 | 4 | 104 | 2,496 | 20 | [StanceDraft](3D-SOL-003_stance.json) |
| 3D-ENM-001 基础敌方近战兵 | 4 | 113 | 2,712 | 20 | [StanceDraft](3D-ENM-001_stance.json) |

每套覆盖 14 个母体区域。弓箭手和长枪兵使用原 R1 命令直接得到逐字节一致的 BBMODEL、图集和装配记录。刀盾兵和基础敌兵的几何、图集、装配记录和 7 段公共动画直接一致。从各自归档 BBMODEL 原样提取 `StanceDraft` 动作数据作为两份补件。装配后各回填对应补件，两套 BBMODEL 也逐字节复现。

另外回读四份已归档的装配 GLB，合计 10,392 顶点，每个顶点均全权重绑定一根骨。27 骨的名字、父级和局部原点与 R1 装配源一致，每根骨的顶点数与源文件对应分组匹配。内嵌图集重新解码后与各自的 256 × 512 PNG 的 RGBA 像素完全一致。GLB 为现有交付件的回读检查。引擎加载与动作取样沿用 [Dora 试景](../dora-preview-v01/REPORT.md)。

通过 GitHub 在 [PR #14](https://github.com/SmallLightning/shouwang-yongchang/pull/14) 的已提交头 `1267dda` 读取四个装配 GLB 的 Git blob SHA，与本地检查件逐一吻合。参考图批准、正式装备和运行接口仍按团队验收。

[复验脚本](verify-assembly.py)接收一个尚不存在的临时工作目录。在与上文一致的 Windows Python 环境执行 `python tasks/TEAM-ASSET-001/B/r1-repro-v01/verify-assembly.py <临时工作目录>`。脚本使用仓库的版控工具、模板和源模块，生成装配副本和 [R1_REPRO.json](R1_REPRO.json) 同结构结果。
