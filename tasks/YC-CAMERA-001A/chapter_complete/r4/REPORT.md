# YC-CHAPTER-001-R4 · 第一章单窗口试玩候选

本机已从新游戏走通三日流程到章节结尾，另开 Dora 进程成功继续结尾检查点。探索菜单、对白、战场四态和音量设置都在同一个游戏窗口中运行。浮风可按 [README](README.md) 的 Windows PowerShell 命令分别进入正常章节或战场练习。

## 可复核的结果

| 验收项 | 本轮结果 | 一手证据 |
| --- | --- | --- |
| 章节与存读档 | 14/14 主线、5 波、章末回标题；新进程成功续档。此项使用自动操作推进 | [完整流程](evidence/campaignTest-34ebfd32/chapter.log) · [新进程](evidence/continueTest-5cfc66b8/chapter.log) |
| 九处路边互动 | 9/9 可用，重复交互不重复给粮，不扣主线 AP，跨日、重建状态、舆图拦截输入均通过 | [互动日志](evidence/checks-a5fb582e/chapter.log) |
| 战斗与残时玉 | 主角实际造成 4 次命中，成功格挡 13 次；该三波样本 28 击退、14 突破、5 伤员。另验两令上限、在途不计战力、当波回溯恢复部署状态和多次进出战场 | [实战](evidence/combatFilm-da648904/chapter.log) · [规则](evidence/rulesAudit-1ba9c093/rules.log) |
| 三档 UI | 1280×720、1920×1080、2560×1440，每档 13 张原生画面；共核对 249 个可见按钮矩形。功能页开启时角色、章节进度和游戏 tick 保持 | [界面报告](UI_INTEGRATION_REPORT.md) · [矩形检查](viewport_checks.csv) |
| 分辨率及音量 | 15 秒超时回退、确认切换、三总线实时增益及设置重载均取得引擎记录 | [设置实测](evidence/settingsAudit-bf026718/settings.log) |
| 音频 | 59 项源文件哈希通过，六首宗祠/战场 v0.2.1 主题全部实际播放，草案映射为零，鸟鸣保持禁用 | [音频报告](AUDIO_INTEGRATION_REPORT.md) · [资源明细](AUDIO_CUE_PLACEMENT.csv) |
| FHD 第三日第三波 | 低机位 59.99 FPS，P95 16.667 ms，P99 16.693 ms；高机位 59.98 FPS，P95 16.701 ms，P99 16.799 ms | [性能采样](performance.csv) · [逐帧](evidence/combatAudit-4c977c3e/frametimes.csv) |
| 保护范围 | 开工前登记的 R1/R2/R3 共 20,595 份文件复核内容一致。R4 独立读写玩家存档和设置，使用上游只读章节资源与音频 | [保护清单](BASELINE_SHA256.csv) · [复验输出](verification.txt) |

前台自动鼠标在本次实机运行中完成九次按钮点击，含读档二次确认的取消分支并成功恢复探索。[点击与状态记录](evidence/pointerAudit-20911cfe/pointer.log)

性能采集取第三波低、高机位各 300 帧，同一台 Windows 主机、同一 FHD 缓冲。实测峰值 17 名存活敌人、24 名我方成员，最多 204 draw calls，整个测试进程私有内存峰值 610.5 MiB。该采样不能覆盖低配设备或长时间游玩的帧时波动。

## 画面和声音证据

[41.25 秒单窗口原速有声实录](review/single-window-audio.mp4) 展示了封面、探索、对白、功能页、宗祠音乐和实战四态。录像按审阅脚本定位宗祠并进入第三日，战斗时钟正常推进。原生采集 275 帧，间隔中位数 150 ms；成片以 24 fps 保留最近采到的实际画面。音轨取同一 Dora 进程的 WASAPI 输出，未另铺音。声画时钟拟合残差 P95 约 42 ms。[录像元数据](review/single-window-audio.json)

三档 PNG 均从对应原生 TGA 无缩放转码。全景设计和排版仍应结合实际存档在前台复核，原型参考缩略图仅用于制作对照。真人首次试玩与听感评价留给浮风和泠朔。[FHD 探索](review/ui-hud-dock.png) · [FHD 船家](review/ui-dialogue-boatman.png) · [FHD 战斗](review/ui-battle-live.png) · [FHD 结算](review/ui-battle-settle.png)

## 实现与复现

R4 自有入口、章节接线、原生 UI、地图投影、战场 HUD、设置、音频和验收脚本均在本目录。引擎为本机 Dora SSR，启动脚本使用独立运行缓存与进程目录。R3 战场、章节与村庄模型由搜索路径只读复用。参考原型和项目其他目录没有接入写入路径。

早期测试发现两个问题。部分音乐首次播放把非布尔值传给 AudioSource.looping，已改为布尔值并重新验证六首主题。复用旧章节验收入口时，面板可能没有 dt 参数，已兼容此入口并复跑全章。历史失败日志保存在 evidence 内，验收表指向后续成功运行。源、原始日志、视频与同尺寸 PNG 的交付哈希见 [FILES_SHA256.csv](FILES_SHA256.csv)。