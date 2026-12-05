# 刀盾兵 v03 下身、衣摆与站姿审查

2026-12-05 · TEAM-ASSET-001-B · Hbzzz（Hb-zzz-momo）

**本地候选，整件视觉验收未通过。** 与[候选设计原板](../3D-SOL-003_v01/REFERENCE_MAIN_DRAFT_v01.png)和[v02](../3D-SOL-003_v02/REPORT.md)相比，鞋的外缘和站姿已有改善，浅色内摆在正面、斜侧可见。人物的头身、手脸、衣料纹理、分层和动作接触仍有明显差异。下表只对能够定位的局部下结论。两位独立盲读者的结论在[远景记录](blind/REVIEW.md)。此版本未推送，不在首轮草稿 PR #20 内。

[设计与四种实拍](LOWER_BODY_COMPARISON.png) · [衣摆返修前后](HEM_COMPARISON.png) · [动作同帧比较](ACTION_COMPARISON.png) · [交臂开始时的手与摆](actions/early-crossarms/ACTION_COMPARISON.png) · [前后两侧远景](FAR_COMPARISON.png)

[可编辑 Blockbench 文件](assembly/model.bbmodel) · [Blockbench 原生导出](native/character.glb) · [游戏预览用 R1 GLB](assembly/character.glb) · [衣裤模块](modules/sol003_outfit/3/model.bbmodel) · [鞋模块](modules/sol003_shoes/2/model.bbmodel)

## 逐项看图

| 核对项 | 可定位的证据 | 判断 |
| --- | --- | --- |
| 裤腿和鞋的轮廓 | 正面人物自上而下 74% 处，两腿外缘占身高的比例，v02 为 21.7%，v03 为 31.3%，设计约为 36.8%。96% 高度处，两鞋总跨由 20.7% 增至 38.2%，设计约为 40.5%。连续行的中位数见[轮廓统计](camera/SILHOUETTE_BANDS.json)和[逐行值](camera/SILHOUETTE_ROWS.csv)。 | 双鞋和裤腿都加宽了。裤腿仍比设计窄，膝部像方盒，脚背折线过直。设计与游戏截图投影不同，比例只用于对照，无团队误差阈值。 |
| 为什么放弃更宽的站姿 | [早期宽站原帧](camera/earlier-wide/FRONT_BOTH.png)和[多行统计](camera/earlier-wide/SILHOUETTE_BANDS.json)显示，虽然鞋外跨接近，鞋间空隙中位数却达身高 20.7%。候选原图约 11.3%，本轮为 12.5%。 | 收回大腿外张，单独增宽鞋前掌。双足不因迎合一个外缘数值而过度分开。新姿态作为独立诊断动作保留。 |
| 外褂、浅内摆和裤腿的前后层次 | [原生 Blockbench 对照](construction/blockbench/CLOTH_COMPARISON.png)固定 0.28 秒。另见[Dora 同机位图](HEM_COMPARISON.png)。在[两个固定矩形](camera/HEM_PIXELS.json)内，浅布色跨到的横向像素列数正面由 20 增到 106，斜侧由 26 增到 88。Dora 返修前后分别冻结在 0.29234 秒和 0.27941 秒，均为下身静止的同一诊断站姿，不同运行的头、胸呼吸相位有微差。 | 浅内摆重新覆盖双腿。外摆横边过直，腰带尾短，外褂下缘有稀疏暗线。颜色筛选也可能包含带尾，不能证明布料相同。裤面找不到精确共面的位置；目前无法据此确定暗线成因。[原生衣摆检查](construction/blockbench/CLOTH_REPORT.md) |
| 鞋底接地与结构 | 用有原鞋和新鞋的两份实际 GLB 播放同一诊断站姿。足骨距都是 7.724 BB；单脚支撑面积由 13.184 增至 17.943 BB²，最外鞋底间距由 11.118 增至 13.759 BB。新鞋每脚四段底面均接地。[鞋底测量](checks/DRAPE_SHOE_SUPPORT.json) · [原生网格差异](checks/DRAPE_SHOE_MESH_SCOPE.json) | 此姿态的鞋底有连续接合和足够几何支撑。制作单位是 BB。游戏移动、碰撞和正式站姿不在这项测试内。 |
| 原有动作和交臂 | [24 张动作帧的索引](actions/ACTION_EVIDENCE.json)把行走两个相位、深屈和交臂的新旧模型分别锁在同一时刻。另有[交臂早段 24 帧](actions/early-crossarms/ACTION_EVIDENCE.json)，含 0.083333492 秒的正、侧和斜侧。独立检查对 9 段动作各取 481 点，逐个核对实际部件。v03 相比对应 v02 没有新增的手衣干涉时点，但交臂仍有 24 组既有干涉。在 0.083333 秒左右掌对前摆分别有 9 和 8 对三角面实际横穿。[技术复验](checks/action-clearance/TECHNICAL_REVIEW.md) · [三角面数据](checks/action-clearance/TRIANGLE_CHECK.json) | **交臂未通过。** 两个行走相位可见浅边和裤缘，斜侧仍有碎线。深屈时衣摆与裤面大量互相遮住。采样并未覆盖连续时间，每组配对数量也会随部件数变化。 |
| 角色完整外观 | [整身四列实拍](LOWER_BODY_COMPARISON.png)可直接比较脸、发髻、胸襟、腰带与下身。设计里可见斜襟层叠、布条收束、深浅不同的裤褶。模型的大面积平色、直方裤口和扁平五官仍明显。 | **不符合“完全符合设计”的整件验收。** 尚无团队签收。 |

## 文件、复建与实拍条件

- 制作按本机 blockbench-model-bridge 的结构校验与真实视口复核，并沿用团队 R1 模块和项目母体。[模型及两模块校验](checks/BLOCKBENCH_SCHEMA.json)。原有 114 个方块中 92 个未改、22 个有调整，新增 66 个。图集和 27 骨的绑定、骨序不变。8 段已有动作的实际播放采样输入和输出逐段相同。新增第 9 段 ModerateIdleDraft。最终模型含 180 个方块、2160 个三角形。[逐项结构差异和文件哈希](checks/SOURCE_CHECK.json)
- [复建入口](rebuild/rebuild.ps1)依次运行衣裤模块生成、鞋模块生成、追加独立站姿、Blockbench 5.2.2 原生导出及 R1 打包。参数为仓库绝对路径、新的 D 盘工作目录、带 Pillow/NumPy 的 Python 和 Blockbench 5.2.2 路径。已从空目录重建，编辑源、图集、装配记录、R1 运行件与归档逐字节相同。[复建校验](checks/CLEAN_REBUILD.json)
- Dora 1.10.2.17 在同一进程将角色冻结在 0.279414594 秒，比较旧件、只改姿态、只改衣裤与鞋、合并修改，并加原鞋对照。五个近景和两个指挥视角共 77 帧。近景空手显示衣身，远景同时拍原有装备展示和空手对照。旧件与添加诊断动作但播放旧 Idle 的画面逐像素相同。前斜、后斜镜头高度均为 15，俯角 56°；其余角色、相机、灯和展示附件保持原样。[输入与实拍时间](camera/STAGE_INPUTS.json) · [帧哈希和部位差异](camera/CAPTURE_EVIDENCE.json)
- 复核人可以先看[设计与实拍](LOWER_BODY_COMPARISON.png)，再打开[远景原尺寸盲图](blind/BLIND_NATIVE.png)独立判断，最后读[盲评与揭盲记录](blind/REVIEW.md)。整个本地目录的 [SHA-256 清单](SHA256SUMS.txt)包含原帧和取证脚本。图像证据属于此模型和这些机位，不能代替正式游戏镜头和团队验收。


[独立美术复核](checks/ART_REVIEW.md)也指出短腰带尾在浅摆上方终止。下一项美术试验将锁定裤鞋和站姿，只改带尾的偏向与露出长度；实机行走和弯腰中仍要能分辨带尾与深裤。交臂保持未通过。
