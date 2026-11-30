# 3D-SHR-001 · 独立头型库 v01

TEAM-ASSET-001-A · P0 · Issue #1 · **成人变体与原配样件待复核**。柯负责，泠朔复核，浮风最终验收。

交付四套已确认的成人与老人原配头型，以及成人男、女各自的方脸、椭圆脸、圆脸。十个头槽模块都包含可编辑 BBMODEL、独立 albedo 和模块清单。变体保留各自母体的头颈枢轴、表情像素和逐面 UV。每个模块均通过独立 R1 lint 和原配六槽重装配，图集与对应母体一致。[十个模块与装配说明](modules/README.md) · [R1 重装配记录](evidence/R1_CHECKS.json)

## 同机位对照

| 审阅项 | 正面素头与原配发型 | 侧背接颈 | 素头侧面和头壳顶视 |
|---|---|---|---|
| 成人和男女老人原配 | [原配正面](evidence/original-fit/HEAD_COMPARISON.png) | [原配接颈](evidence/original-fit/NECK_INTERFACE.png) | [原配素头轮廓](evidence/original-fit/HEAD_PROFILE_AND_TOP.png) |
| 成人男三款 | [成人男正面](evidence/adult-variants/AdultMale_FACE.png) | [成人男接颈](evidence/adult-variants/AdultMale_NECK.png) | [成人男素头轮廓](evidence/adult-variants/AdultMale_PROFILE.png) |
| 成人女三款 | [成人女正面](evidence/adult-variants/AdultFemale_FACE.png) | [成人女接颈](evidence/adult-variants/AdultFemale_NECK.png) | [成人女素头轮廓](evidence/adult-variants/AdultFemale_PROFILE.png) |

各板为 Blockbench 5.2.2 正交实拍，使用相同倍率并对齐各自头部枢轴。正面先看方脸下颌的直线、椭圆脸的渐收和圆脸的颊部，再从侧背核查颈基与衣领。成人女和男女老人的素头顶视保有原头壳的深色区，换发型时需复核覆盖。

![六款中的成人女素头与带发对照](evidence/adult-variants/AdultFemale_FACE.png)

## 绑定和脸贴

| 原配体型 | Head 枢轴（X, Y, Z） | Neck 枢轴（X, Y, Z） | 逐面 UV |
|---|---|---|---:|
| 成人男 | (0, 24.80, 0) | (0, 24.00, 0) | 120 |
| 成人女 | (0, 24.27, 0.01) | (0, 22.78, 0.04) | 372 |
| 老人男 | (0, 23.78, −1.50) | (0, 22.50, −1.07) | 456 |
| 老人女 | (0, 21.11, −1.48) | (0, 19.98, −1.00) | 396 |

枢轴单位为 BB，脚底位于 Y=0，源正面为 −Z。四套原配 1,344 个面和六款成人变体 1,476 个面已逐面核对 UV 与旋转。成人变体的独立贴图和装配图集沿用对应母体像素。[原配枢轴与 UV JSON](evidence/original-fit/HEAD_BINDINGS_AND_UV.json) · [原配逐面 UV CSV](evidence/original-fit/HEAD_UV_FACES.csv) · [变体几何和绑定记录](evidence/adult-variants/GEOMETRY_AND_BINDINGS.json)

## 转头与走步

六款成人头型均通过原配转头与原地走步验收。在检查的姿态中头颈保持叠合，发梢、发束和发簪与颈部、上身衣料没有相交。最接近的是成人女转头时的后发束，至颈部的最小投影分离量约 **0.80 BB**。视频约 16 秒，包含正斜视、背斜视接颈近景和全身走步。[动态对照 MP4](evidence/motion/SHR001_MotionReview.mp4) · [动态验收与可编辑试景](evidence/motion/REPORT.md)

成人三款变体和四套原配样件待团队复核。后续扩充老人脸型与儿童比例，跨体型装配按各母体重新核验。正式运行尺寸、挂点和接入路径为 TBD。

[参考依据](REFERENCE_PROMPT.md) · [来源与授权](PROVENANCE.md) · [交付文件 SHA-256](SHA256SUMS.txt)
