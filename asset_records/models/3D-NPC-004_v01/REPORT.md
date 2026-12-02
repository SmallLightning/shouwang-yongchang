# 3D-NPC-004 · 王叔果 · v01

TEAM-ASSET-001-A，Issue #1。柯制作，泠朔技术复核，浮风最终验收。状态为**待复核**。仓库资产版本 v01 对应本地动作修订 v05。

王叔果首次在仓库登记，包含卷图与展图两个同版装配。装配基线为项目本地 r01，藕灰长衣、板巾、短尖须与王叔杲有区分。图册、独立 R1 模块及角色外观仍待专项评审。卷图版沿用基线 Walk，展图版沿用已实测的 v02 接地校正和原有 MapHeld。

长衣候选包含 v04 内覆片和 v05 左侧外摆下层修订。局部让位保留外轮廓及前后接缝。逐条比对确认 v03 到 v05 的全部动作轨道一致，鞋底轨迹保持原样。净空修订保存在最终装配源和 GLB。独立衣装模块的回写与复装仍待验证。

最终模型保留 27 关节，GLB 为单网格、单图元、单材质，贴图内嵌且与 BBMODEL 逐像素一致。源文件脚底为 Y=0，+Y 向上，正面朝 −Z。Dora 试景沿用原 1H 标尺，视觉节点旋转 180° 对齐 +Z。正式路径、碰撞、挂点和任务触发由游戏线确认。

| 样件 | 编辑源 | 运行候选 | Blockbench | 同哈希 Dora 回放 |
|---|---|---|---|---|
| 王叔果卷图 | [BBMODEL](variants/rolled_map/model.bbmodel) | [GLB](variants/rolled_map/character.glb) | [屈膝](variants/rolled_map/BEND_KNEE.png) · [站姿基线](variants/rolled_map/STAND_V03_BASELINE.png) | [v05 GLB](../3D-NPC-003_v02/evidence/dora-motion/04-left-outer-hem/scene/after/004.glb) |
| 王叔果展图 | [BBMODEL](variants/spread_map/model.bbmodel) | [GLB](variants/spread_map/character.glb) | [屈膝](variants/spread_map/BEND_KNEE.png) · [站姿基线](variants/spread_map/STAND_V03_BASELINE.png) | [v05 GLB](../3D-NPC-003_v02/evidence/dora-motion/04-left-outer-hem/scene/after/004map.glb) |

[Dora 四轮实机视频与复验索引](../3D-NPC-003_v02/evidence/dora-motion/REPORT.md) · [最终模型结构及哈希](../3D-NPC-003_v02/evidence/dora-motion/FINAL_MODELS_QA.json) · [本版 SHA-256](SHA256SUMS.txt)
