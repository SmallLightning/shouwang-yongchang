# 3D-NPC-003 · 王叔杲 · v02

TEAM-ASSET-001-A，Issue #1。柯制作，泠朔技术复核，浮风最终验收。状态为**待复核**。仓库资产版本 v02 对应本地动作修订 v05。

[v01 装配、获批参考、独立模块与来源](../3D-NPC-003_v01/REPORT.md)。保留 v02 的 Walk 接地校正，叠加 v03 独立 BendKnee。

长衣候选包含 v04 内覆片和 v05 左侧外摆下层修订。局部让位保留外轮廓及前后接缝。逐条比对确认 v03 到 v05 的全部动作轨道一致，鞋底轨迹保持原样。净空修订保存在最终装配源和 GLB。独立衣装模块的回写与复装仍待验证。

最终模型保留 27 关节，GLB 为单网格、单图元、单材质，贴图内嵌且与 BBMODEL 逐像素一致。源文件脚底为 Y=0，+Y 向上，正面朝 −Z。Dora 试景沿用原 1H 标尺，视觉节点旋转 180° 对齐 +Z。正式路径、碰撞、挂点和任务触发由游戏线确认。

| 样件 | 编辑源 | 运行候选 | Blockbench | 同哈希 Dora 回放 |
|---|---|---|---|---|
| 王叔杲 | [BBMODEL](model.bbmodel) | [GLB](character.glb) | [屈膝](BEND_KNEE.png) · [站姿基线](STAND_V03_BASELINE.png) | [v05 GLB](evidence/dora-motion/04-left-outer-hem/scene/after/003.glb) |

[Dora 四轮实机视频与复验索引](evidence/dora-motion/REPORT.md) · [最终模型结构及哈希](evidence/dora-motion/FINAL_MODELS_QA.json) · [本版 SHA-256](SHA256SUMS.txt)
