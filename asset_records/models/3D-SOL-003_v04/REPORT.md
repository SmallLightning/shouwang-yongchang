# 刀盾兵 v04 腰带与交臂复验

**本地候选，整件视觉验收未通过。** 正面和斜侧的腰带层次更接近设计。团队公共交臂动作中的手与下身衣片穿插已修，肩袖和胸腰的交叠仍有记录。刀盾兵在指挥镜头的辨认未获通过。

[编辑用标准九动作模型](assembly/model.bbmodel) · [Dora 标准运行件](assembly/character.glb) · [服装模块 v5](modules/sol003_outfit/5/model.bbmodel) · [候选设计原稿](../3D-SOL-003_v01/REFERENCE_MAIN_DRAFT_v01.png)

![候选设计和实拍](WAIST_COMPARISON.png)

| 核对项 | 实测与判断 |
| --- | --- |
| 布结位置、长短尾和衣摆 | 依正面参考把布结移到画面右侧，让长尾垂在浅色衣摆前。标准模型中，静姿正面的最低可见点超出内摆约 1.50 BB，v03 为 0.00 BB。Dora 斜侧特写捕捉到两步行走、深屈和交臂起始，长尾均能看到。带尾仍偏方，内摆过齐，斜侧可见较硬的侧腰边缘。[显色与自然材质对照](SASH_VISIBILITY.png) · [原生视口复核](construction/blockbench/SASH_REVIEW.md) · [运行截图及时间](camera/CAMERA_EVIDENCE.json) |
| 带尾接合与净空 | 独立检查九段原动作，每段 481 个相位。长短带和侧面小布片在所测相位都沿实体接合回到外腰带，未检出其穿过手臂、大腿、胫足。深屈峰值仅超出内摆 0.13 BB，部分方向仍被遮住。[标准技术复验](checks/standard/TECHNICAL_REVIEW.md) |
| 团队原版交臂与下身 | 微调六个既有裤边、侧腰、前摆部件的外缘，局部回收 0.2–0.6 BB。衣服仍绑定在原骨。正体积穿插的手臂与下身部件对由 24 组降至 0。0.08333 秒左右掌与前摆的实际三角面横穿由 9、8 对降至 0、0。公共动作还有既有的上身交叠。[同帧对照](CROSSARMS_COMPARISON.png) · [掌与摆的三角面采样](checks/standard/nine_TRI.json) |
| 可选穿衣交臂 | 在相同几何的十动作文件中加入 CrossArmsDressedDraft。两臂在胸前上下错开，481 相位中未检出手掌或前臂穿入胸腰、两臂互穿或穿到下身。部分已有的肩袖交叠在新相位仍出现，左侧肩披与袖侧折的交叠加深。公共交臂保持原数据。[Dora 动作对照](FOLDED_ARMS_COMPARISON.png) · [原生视口](motion-draft/checks/arms/ARM_POSE.png) · [独立复验](motion-draft/checks/independent/TECHNICAL_REVIEW.md) · [可选动作模型](motion-draft/assembly/model.bbmodel) |
| 指挥镜头 | 同一个 Dora 试景中比较 v03 和 v04。前斜方向在刀盾兵区域有 25 个像素的 RGB 单通道差值达到 16，后斜方向逐像素相同。其余三名角色的对应区域逐像素相同。当前归档没有可复核的本轮首次看图回执，继续保留 v03 两名盲读者未能稳定认出盾兵的结论。[相机、像素与原帧](distance/FAR_EVIDENCE.json) · [原尺寸随机排列图](distance/BLIND_NATIVE.png) |

制作沿用本机 blockbench-model-bridge 和项目 R1 规格。与 v03 比较，保留 27 骨的顺序与绑定矩阵、原图集和九段动作的真实关键帧时间与曲线值。最终 208 个方块，保留 171 个原方块的数据，调整 9 个，增加 28 个。标准版和可选版的顶点、蒙皮、拓扑和图集相同。两份编辑文件、两份 R1 运行件及其余重建材料共八项已从空的 D 盘目录重建并逐字节比对。[结构与动画核查](checks/STRUCTURE.json) · [复建脚本](rebuild/rebuild.ps1) · [复建指纹](checks/CLEAN_REBUILD.json)

角色整体还有明显的发髻和脸部、斜襟层次、深色裤褶及布料细节差异。项目负责人仍须进行视觉和正式游戏接入验收。v04 留在 D 盘本地，首轮草稿 PR #20 的范围仍是首轮 15 项候选。[归档校验](SHA256SUMS.txt)
