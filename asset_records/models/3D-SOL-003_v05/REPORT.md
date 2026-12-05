# 刀盾兵 v05 斜襟试样

[设计和实拍对照](LAPEL_COMPARISON.png) · [可编辑模型](assembly/model.bbmodel) · [Dora 运行件](assembly/character.glb)

沿用 v04 已验证的站姿、腰带、裤腿和鞋，调整短襟、内领和长斜襟，增加一条内折布边。正面长襟从画面右侧颈边压过短襟，落向画面左侧的胸衣下半段，长度及层次更接近[设计原稿](../3D-SOL-003_v01/REFERENCE_MAIN_DRAFT_v01.png)。试用的是项目原有布色；贴图和 27 骨绑定相同。斜襟末端仍较直，立体布褶和衣料颜色与原稿有差异。

同一 Dora 进程将 v04 和试样固定在同一时刻。归档站立、走路、抬手和公共交臂四组各三向新旧帧，共 24 张。九段原动作的关键帧样值相同。每段 481 个相位的上身几何回归未检出新的手臂与斜襟相交时点，其他受测部件对的相交记录与 v04 一致。胸肩的旧交叠仍待修。[原帧证据](camera/EVIDENCE.json) · [上身回归对照](checks/UPPER_COMPARISON.json) · [编辑源与动画结构](checks/STRUCTURE.json)

此为本地试件，整件视觉尚未通过。取形用的骨架尺度沿用 R1，正式游戏镜头、动作切换与角色接入仍待验证。可用 [建模脚本](construction/build-lapel.py) 重建项目模块，再用 [前版原生导出脚本](../3D-SOL-003_v03/rebuild/export-wide.ps1) 及 [R1 打包脚本](../3D-SOL-003_v03/rebuild/pack-wide.py) 生成相同品类的运行文件。


已从空目录重建并核对模型、图集、装配记录、模块和运行件五项，字节完全一致。[复建结果](checks/CLEAN_REBUILD.json) · [归档校验](SHA256SUMS.txt)

## 指挥远景补拍

Dora 保持 v04 的前斜与后斜机位和同一灯光。在约 34 像素高的前斜刀盾兵区域，新斜襟让 15 个像素发生变化，其中 13 个至少有一个颜色通道变化达 16。后斜的刀盾兵区域与 v04 逐像素相同。其他三名角色也是逐像素一致。没有可核对的本轮独立读者回执，仍保留远景辨认未通过的判定。[双方向原帧与像素证据](distance/FAR_EVIDENCE.json) · [原尺寸随机排列图](distance/BLIND_NATIVE.png)
