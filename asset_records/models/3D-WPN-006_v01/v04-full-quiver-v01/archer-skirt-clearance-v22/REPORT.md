# 3D-SOL-001 v22 右前摆、护腕与浅麻垂带

**深屈膝时指定的三对横穿已清除，整体外观仍未通过。** 右前摆只在深屈形变端调整外侧下缘。两条垂带在中性端向外让开前摆，在深屈峰值回到原来的贴垂形状。第一版把中性形状沿用到整个动作，短垂带在峰值明显拱起，因此淘汰。

![v21 与 v22 的 Dora 同姿原片对照](CLEARANCE_COMPARE.png)

| 条件 | 右前摆与右护腕 | 右前摆与短垂带 | 右前摆与长垂带 |
| --- | ---: | ---: | ---: |
| 深屈膝 | 37→0 | 18→0 | 12→0 |
| 站姿 | 0→0 | 481→0 | 481→0 |
| 普通单膝 | 0→0 | 481→479 | 26→0 |
| 步行 | 0→0 | 302→260 | 240→0 |

计数为每段 481 个采样时点中检测到严格横穿的时点数。七段共检查 228 对指定网格，未发现新增横穿时点，八件受测布片未发现自相交。两条垂带在全部采样时点仍以原接缝方式与布结相接。深屈右侧峰值截图逐像素相同，正面差异仅位于右前摆局部。短垂带拱起在早期试件中可见，在最终峰值对照中消失。Dora 对照镜头统一临时隐藏弓。

[首轮弃用试件的画面对照](REJECTED_STATIC_SASH.png) · [实际命中相位及几何证据](CLEARANCE_GEOMETRY.json) · [22 张原帧时点与 SHA](FOLLOW_CAPTURES.json) · [形状调节的顶点范围](CLEARANCE_EDITS.json)

[中性 BBMODEL](3D-SOL-001_v22_NEUTRAL_EDITABLE.bbmodel)及[峰值 BBMODEL](3D-SOL-001_v22_PEAK_EDITABLE.bbmodel)均已在 Blockbench 5.2.2 打开并导出。两个原生文件分别是[中性形状 GLB](3D-SOL-001_v22_NEUTRAL_BLOCKBENCH_NATIVE.glb)和[峰值形状 GLB](3D-SOL-001_v22_PEAK_BLOCKBENCH_NATIVE.glb)。[本地 Dora 动态 GLB](3D-SOL-001_v22_CLEARANCE_DORA.glb)从这两个原生端点组装，包含四条 DeepBend 形变权重轨。[组装输入与 SHA](CLEARANCE_EXPORT.json)

短垂带在普通单膝和步行仍与右前摆相交。侧视前摆在深屈膝时仍明显抬起。腰结和侧开外形仍需对照设计稿。正式接入与团队验收仍未完成。
