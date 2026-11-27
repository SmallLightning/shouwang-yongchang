# ASSET-BASE-001-R1 · 人物制作精简包

供 TEAM-ASSET-001 的人物任务作生产接口候选。含 27 骨核心、36 骨扩展、裸身模板、18 个模块版本、便携装配脚本和两例原 R1 可编辑件/GLB。共用骨架适用于经确认的同体型。女性、老人、明显不同的体型有各自的尺寸和绑定候选。原顾溯川正式候选留用。

先看[队员快速开始](TEAM_QUICKSTART.md)、[模块接口](MODULE_STANDARD.md)和[来源与验证](PROVENANCE.md)。在自己的任务分支工作副本操作，避免替换团队包里的样件。

## 本机装配

测试环境为 Python 3.12，依赖版本见 requirements.txt。以下命令从本目录运行。

```powershell
python -m pip install -r requirements.txt
python tools/lint.py
python tools/build.py
```

默认生成 A、B、C、Hero 到 `assembled/<名称>/`，各有源模型、atlas.png 与 packing.json。为自己试做的组合使用新名称，显式指定各模块版本。衣服只覆盖 module.json 中声明的区域，按源模块保留相同槽位、骨架和贴图范围。

```powershell
python tools/build.py --name MyVariant --modules body head_youth hair_C outfit_B@2 shoe_A
```

角色模块每件提交 `model.bbmodel`、`albedo.png` 和 `module.json`。身份由模块 ID、版本、纹理 ID 决定。源 PNG 和嵌入贴图需一致。遮盖、保留和替换件随衣装登记，检查站姿、抬臂、屈膝、交叉手和行走。人物团队按任务卡交换模块，接入人装配角色级 GLB。

## 导出

保持本机 Blockbench 打开，按[安装指南](../../../docs/TEAM_MODELING_TASK_GUIDE.md)连接 MCP。候选工具默认使用本机 3939，端口不同可设置 `YONGCHANG_BLOCKBENCH_MCP_URL` 指向本机 MCP 地址。

```powershell
python tools/export.py MyVariant
```

工具从该装配目录打开自己的 BBMODEL，在同目录生成 parts.gltf 和 character.glb。分别在 Blockbench 和 Dora 核对能否打开、播放以及颜色和比例。已有 R1 的 A 与 Hero 成品保存在 `assembled/A`、`assembled/Hero`，可直接作为检查对照，重建命令应在工作副本里执行。

便携重建保留原 R1 的模块、核心骨架与图集规则。默认产物不读取旧顾溯川源文件，因而不拼入 LegacyGripTest。原 R1 的 Hero 对照 GLB 仍保存该验证片段，且迁移动作适配尚未完成。
