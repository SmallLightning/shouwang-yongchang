> 2026-12-04 迁移说明：本次作为 C 包草稿候选提交 main 评审；原文制作日期、工具检查与未验范围属于历史记录。尚未获得整包验收及合并批准。当前目录 `3D-RES-004_v01`；源候选 `3D-RES-004_v01`。迁移对照见本目录 MIGRATION_PROVENANCE.json。

# 3D-RES-004 v01 · 住宅背景壳 本地候选

2026-12-03 · 杜钰漩/Koi7/duyuxuan922。按用户最新要求先完成整包本地建模，最后统一确认再上传/更新PR。本件尚未推送，参考与模型最终审批待审，不伪造负责人通过记录。

## 同版成果

可编辑BBMODEL、albedo.png、原生SOURCE_NATIVE.gltf、自包含GLB、modules/中18个独立模块、原生总览和模块正背/斜视/底面截图、几何计划及实际引擎证据。方块991、材质1、图集1024×1024。专属参考PNG与逐字提示词随件保存；常用木石灰瓦图集复用RES-001 v07自绘像素，UV复用是明确的材料共享。



## 造型和接口

- background_shell_1: [3.2, 2.86, 2.57]H; per-variant registered structural bounds, open doorway [1.02, 1.48]H. Gallery translation (0.0, 0, 0) is not a map edit.
- background_shell_2: [2.85, 2.45, 2.18]H; per-variant registered structural bounds, open doorway [1.02, 1.48]H. Gallery translation (4.8, 0, 0) is not a map edit.
- background_shell_3: [3.55, 3.23, 2.93]H; per-variant registered structural bounds, open doorway [1.02, 1.48]H. Gallery translation (9.6, 0, 0) is not a map edit.
- Three unsigned background silhouette samples use repository D032 residential balanced/compact/spacious body proportions only; map integration size TBD.
- Each shell is sealed with a recessed static door; no interactive door or window slot is invented. Full underside, back wall and roof surfaces remain present.

未登记的静态样件按自身底面中心放原点；已登记建筑部件保留建筑共用原点，活动件保留登记铰链。图册排布平移仅用于展示，独立GLB去掉展示平移。登记尺寸按YC012A冻结包围盒，未登记的拼装口、接缝和游戏尺寸继续为候选/TBD，不将视觉样件写入地图/碰撞。

## 实际验证

- Blockbench5.2.2真实打开源并重存，原生校验无错误；总览与独立模块视图已录制，已查看总览及重点构件。
- 实际保存源991个方块（含旋转）同朝向共面重叠0对；未登记静态底面原点和登记部件局部边界分别检查。
- 从实际glTF打包GLB，内嵌PNG与外部图集逐像素一致，索引/UV范围有效。独立模块18件，登记冻结边界0件全部通过。
- 实际Dora 1.10.2.16完成本件全部模块载入、节点名、单材质、局部边界与整体正背渲染；本次未逐扇复测开角/扫掠，不能代替游戏交互验收。原始TGA留本机，交付PNG为无缩放无修图的无损格式转换，证据见dora/。

## 仍待统一确认

色板、历史形制、风格与未签模块接口待负责人审阅。角色进出、墙洞/扫掠、碰撞、屋顶触发、正式地图、全章与性能未在游戏中验证。没有修改游戏入口、地图、NPC、剧情、共享契约或运行绑定。

## 造型与组合继续项

三档封闭壳和独立屋顶已出；背景轮廓降细节/性能分级与正式布置待审，不新增交互门窗。
