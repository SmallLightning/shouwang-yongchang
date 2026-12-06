# 《守望·永昌》V6 近期交付与验收

本次汇总 PR #19 的后续改动，基于 `main` 的 `30cd17ff`。覆盖整图建模收尾、部件关系、场景通行和交互、探索及第四章帧时优化，以及 v0.3 音频替换。

## 改动与审阅入口

| 范围 | 已完成内容与记录 |
| --- | --- |
| 场景与建模 | 码头、船板、两岸、桥头、民居、街市、城防和剧情道具的建模与接合。近轮施工木架和备用龙灯附参考、Blockbench 白模和 Blender 高低模。 [分轮验收](ROUNDS.md) · [运行资产索引](../chapter_complete/full_campaign_v6/scene-rebuild-asset-index.csv) |
| 通行、交互与碰撞 | 主堡门绕梯、码头往返、门前交互、家宅家具和工地的相机碰撞，附实际场景测试数据。 [场景关系](dora/relationships.tsv) · [构件和碰撞采样](dora/placements.tsv) |
| 性能 | 第四章高位总览、战斗冷加载，以及街市和外围建筑批次优化。沿用各轮同机位采样与画面对照。 [第四章高位总览](rounds/quality-r134-siege-render-budget/REPORT.md) · [远景加载](rounds/quality-r142-distant-batch-loading/REPORT.md) |
| 音频 | 现用 v0.3 音频、事件及来源。安装记录含 89 条，87 条随本版保留，2 条旧备用混音退役。 [资产目录](../../YC-AUDIO-001A/docs/ASSET_CATALOG.md) · [生成与版本记录](../../YC-AUDIO-001A/docs/ACE_STEP_V03.json) · [Dora 绑定验证](dora/audio-v03.txt) |
| 文件清理 | 清理旧试玩版本、重复导出和测试缓存，交付库保留当前运行资产、可编辑源、精选同机位图和验收数据。旧提交仍可通过 Git 历史核对。 |

## 发布前验证

- Dora SSR 1.10.2.7 在独立桌面静音运行。31 项场景关系通过，完整跑过 32 个剧情节点和 18 波战斗，并进入片尾后的家宅。测试前后正式存档校验一致。 [实机战役结果](dora/campaign.txt) · [场景回归](dora/relationships.tsv)
- 核对现行音频哈希、WAV 格式、Lua 绑定路径和本轮改动的 GLB 结构。已有音频实机记录覆盖 87 个可解码并启动播放的绑定。 [静态结果](verification.json)
- 性能数字来自各轮本机试景。音频验证为静音触发和播放状态检查，人工听感留待试听。全图逐场景复查继续暂停。

[验收包校验表](SHA256SUMS.txt)
