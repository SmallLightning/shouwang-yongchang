# 3D-SHR-003 基础手型库 · R1 装配与 Dora 验收 v01

TEAM-ASSET-001-A · P0 · Issue #1 · **待复核**。柯负责，泠朔复核，浮风最终验收。仓库 v01 对应已审 r01。

![Dora 三种手型同尺度站姿](PREVIEW.png)

以已审的 3D-SHR-003 r01 手型和 3D-NPC-009 v08 成年男性母体制作。松手、握杆、单手端物各一套模块，每件含左右镜像手。方杆与浅盘各走独立 `prop` 模块，试景把道具装在右腕，左手同机位展示脱具轮廓。

## 接入方式

NPC-009 v08 的六个成品槽位仍用原定义。本地候选提取人体模块的旧手块，写入 `npc009_body_shr003_socket@1`。该副本剔除八块旧手几何，保留全部腕轴、前臂、衣袖与核心骨。三个候选均通过单独的 `hand` 槽供件，并由腕座和拇指根复用四个原手部保护区 UUID，装配时仍保护颈和手。原头、发、衣、鞋、腰带均复用发布版。

上游 R1 `lint.py`、`build.py` 与 `export.py` 在离线副本运行。原 R1 装配器支持自定义层 2 模块，但 `hand` 尚未登记为项目运行槽。此接法供复核，正式槽、挂点和其他体型兼容仍待确认。

## 结果

| 组合 | R1 方块 | 逐像素核对 |
|---|---:|---:|
| [自然松手](assembled/SHR003Relaxed/character.glb) | 257 | 1,542 面 |
| [握杆](assembled/SHR003Rod/character.glb) | 268 | 1,608 面 |
| [握杆卸具](assembled/SHR003RodBare/character.glb) | 267 | 1,602 面 |
| [单手端物](assembled/SHR003Tray/character.glb) | 262 | 1,572 面 |
| [单手端物卸具](assembled/SHR003TrayBare/character.glb) | 257 | 1,542 面 |

- 11 个复用和新建模块通过原 R1 lint。五组显式选版装配只移除 NPC-009 v08 原覆盖清单所列区域，腕座、拇指和颈的保护区供件齐全。Blockbench 5.2.2 重开五套装配，均 0 错误、0 警告。
- 五个 GLB 各有 27 关节、1 网格、1 图元和 1 个不透明材质，内嵌最近邻 PNG。保留 NPC-009 v08 的 13 个动作并加 1 个 WristFit。左右腕在各母体根坐标为 (±4.98, 14, −0.35) BB。
- 五套均在 Dora 1.10.2.7 中独立加载。统一 1H、鞋底 Y=0、视觉朝向运行 +Z。带具近景播放中立、屈肘及转腕。方杆随右腕，浅盘水平。松手走步按 NPC-009 v08 的 0.48276H/s 实际前移约 1.3H。卸具两套完成加载和 WristFit 播放检查。带具走步、其他体型以及正式地图接入尚待验。
- 方杆与浅盘是触点试具。手部模块的肤底沿用母体，原木贴图仅用于可拆卸试具。

[模块目录](modules/README.md) · [R1 装配检查](ASSEMBLY_QA.json) · [GLB 检查](GLB_QA.json) · [Dora 运行记录](evidence\dora-r01/DORA_RUNTIME.json) · [Dora 手持道具定帧](evidence/dora-r01/frames/DORA_PROPS.png) · [参考分板和提示词](reference/REFERENCE_PROMPT.md)

[手型库可编辑源](source/HandLibrary.bbmodel) · [腕袖及握持近景](evidence/blockbench/WRIST_FIT.png) · [复装说明](r1_fit/README.md) · [来源与授权](PROVENANCE.md) · [文件 SHA-256](SHA256SUMS.txt)
