# 六人生产接口候选 R1

人体版本 yc-boy-1、刚性核心 yc-core-1，裸身 33.585 BB，单位换算和骨轴见 SKELETON_COMPATIBILITY_REPORT.md。场景缩放与旧含发冠高度策略分别记录。稳定 region 清单在 templates/regions.json，骨架 JSON 给出父级、工程空间枢轴和局部预旋转（本版全零）。编辑骨架可由 core-rig.bbmodel 或 hero-rig.bbmodel 起步。肩、肘、腕、髋、膝、踝、颈、发冠和饰物一律以指定版本接口为准。

独立包目录为 modules/模块ID/版本/，包含 model.bbmodel、albedo.png 与 module.json。文件名可跨包重复，全局身份为 模块ID / 版本 / 纹理ID。BBMODEL 内嵌纹理用于独立打开，PNG 为装配像素源；提交时 lint 要求二者完全一致。使用像素整数边界，保留每面的 UV、镜像次序、90°方向和最近邻采样。每个资产使用标准骨的空层级；非骨分组用 模块名~部件类别~骨名，挂在对应骨上，局部旋转零、枢轴同骨。继续编辑已有方块保留 UUID，新增方块使用新 UUID。

元数据例子见 templates/metadata-example.json，可复制后填写。id、version、author、slot、layer、textures、compatible_body、skeleton、covers、retain、replacements、requires 均承担具体装配含义。依赖写槽名。衣装仅在覆盖清单内剔除完整基础方块；接缝处保留袖口、颈、手、脚或用同骨替代件。腰部只有一件外腰带，每条手臂护腕走同一配件槽，覆盖争用拒绝装配。旧版保证只覆盖本次体型和已测姿势。
