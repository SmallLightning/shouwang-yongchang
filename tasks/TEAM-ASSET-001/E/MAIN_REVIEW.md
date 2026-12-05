# E 包 main 迁移与专项送审

先前 [PR #16](https://github.com/SmallLightning/shouwang-yongchang/pull/16) 已关闭。本轮以 `main@941f7d2` 为基线，逐字节迁入 302 个旧分支文件，并保留 main 里的其他包目录与资产表记录。继续使用 [Issue #5](https://github.com/SmallLightning/shouwang-yongchang/issues/5) 跟踪。

## 17 张专属复核板

下列 PNG 使用本包任务卡及 Blockbench 实际截图制作，供复核首版候选。原有参考板继续随分支一同送审。团队审图结果待负责人记录。

- [3D-BAT-002](../../../asset_records/models/3D-BAT-002_v01/REFERENCE_REVIEW.png)
- [3D-BAT-004](../../../asset_records/models/3D-BAT-004_v01/REFERENCE_REVIEW.png)
- [3D-BAT-005](../../../asset_records/models/3D-BAT-005_v01/REFERENCE_REVIEW.png)
- [3D-BAT-006](../../../asset_records/models/3D-BAT-006_v01/REFERENCE_REVIEW.png)
- [3D-CUL-003](../../../asset_records/models/3D-CUL-003_v01/REFERENCE_REVIEW.png)
- [3D-CUL-004](../../../asset_records/models/3D-CUL-004_v01/REFERENCE_REVIEW.png)
- [3D-CUL-005](../../../asset_records/models/3D-CUL-005_v01/REFERENCE_REVIEW.png)
- [3D-DAY-010](../../../asset_records/models/3D-DAY-010_v01/REFERENCE_REVIEW.png)
- [3D-ENG-002](../../../asset_records/models/3D-ENG-002_v01/REFERENCE_REVIEW.png)
- [3D-FUR-009](../../../asset_records/models/3D-FUR-009_v01/REFERENCE_REVIEW.png)
- [3D-TOL-002](../../../asset_records/models/3D-TOL-002_v01/REFERENCE_REVIEW.png)
- [3D-TOL-007](../../../asset_records/models/3D-TOL-007_v01/REFERENCE_REVIEW.png)
- [3D-TRN-002](../../../asset_records/models/3D-TRN-002_v01/REFERENCE_REVIEW.png)
- [3D-TRN-003](../../../asset_records/models/3D-TRN-003_v01/REFERENCE_REVIEW.png)
- [3D-TRN-004](../../../asset_records/models/3D-TRN-004_v01/REFERENCE_REVIEW.png)
- [3D-TRN-007](../../../asset_records/models/3D-TRN-007_v01/REFERENCE_REVIEW.png)
- [3D-TRN-008](../../../asset_records/models/3D-TRN-008_v01/REFERENCE_REVIEW.png)

## 8 个专项模型

每项含可编辑 BBMODEL、内嵌贴图的独立 GLB 及灰模和贴图四视图。Blockbench 5.2.2 校验通过，Blender 5.2.3 已逐个重新导入。[回读记录](VARIANT_VERIFICATION.json)

- [3D-BAT-001](../../../asset_records/models/3D-BAT-001_v01/REPORT.md) · 已补短端及直角转角，保留原直段。正式拼接口与碰撞待接入确认。
- [3D-CON-006](../../../asset_records/models/3D-CON-006_v01/REPORT.md) · 船桨与竹篙已独立导出。NPC005 双手握点及水线待联调。
- [3D-TOL-006](../../../asset_records/models/3D-TOL-006_v01/REPORT.md) · 固定外壳保留，活塞与拉杆一体移动。Blender 回读两姿态行程为 0.1625 GLB 单位，拉杆在槽口高度范围内留有余量。正式端限及排气接口待确认。
- [3D-TOL-007](../../../asset_records/models/3D-TOL-007_v01/REPORT.md) · 两片钳身绕同一固定轴转动。Blender 回读开口为 0.10938 GLB 单位、闭口为 0.00138 GLB 单位。正式交互角度待确认。

`3D-BAT-006` 保留静态占位，已附复核板。任务卡将具体外形及表现要求标为待团队确认。风箱和夹钳本轮验证为两组静态端姿态。正式动作、接口和 Dora 联调仍在 [验收清单](ACCEPTANCE.md) 内。
