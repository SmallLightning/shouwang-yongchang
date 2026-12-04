本目录保留同版源生成脚本，MODEL_PLAN.json保留实际几何。直接在仓库目录中运行本目录build_final_24.py及对应资产ID，voxel_author.py自动定位仓库根目录。依赖NumPy、本机已安装的blockbench-pixel-art纹理计划编译器、RES001v07材料源与Blockbench插件。重建仅生成本地候选，不修改地图或正式接口。

迁移保护：重建脚本输出 *_rebuild_candidate 新目录，并拒绝覆盖已有目录；正式版本登记需人工核对。不要用旧脚本重建覆盖 main 的 v01。
