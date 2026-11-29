# 《守望·永昌》全游戏 V4 实机交付

六套粒子已接入第四式、极限闪避与回溯、全军号令、火油与火箭、头目破架和珍品出锅。Windows PowerShell 试玩命令见 README.md。V4 按需从原项目读取 V3 及其只读依赖，使用独立存档。

## 原生画面与交互

固定机位的中央取样区中，每套特效相对播放前和全部结束后均产生可测变化。结束后的整帧像素与起始帧逐值一致。

| 效果 | FHD 变化像素 | QHD 变化像素 |
| --- | ---: | ---: |
| combo_heavy | 25667 | 43708 |
| perfect_dodge | 37546 | 66380 |
| rally_horn | 33346 | 59115 |
| oil_fire | 47158 | 83688 |
| boss_break | 29896 | 53024 |
| cook_golden | 21867 | 38785 |

实战与家园另外使用正常动作、伤害、架势和烹饪判断驱动事件。FHD 场景日志中的播放计数如下。

```text
gameplay combo_heavy plays=2
gameplay perfect_dodge plays=2
gameplay rally_horn plays=1
gameplay oil_fire plays=2
gameplay boss_break plays=1
gameplay cook_golden plays=1
```

宣纸手札按钮使用共享水平中心。下表为原帧字形墨迹中心相对按钮几何中心的偏移，保留字体自身的边距差。

| 画幅 | 按钮中心 x | 字形中心 x | 差值 px |
| --- | ---: | ---: | ---: |
| FHD | 959.5 | 958.0 | -1.5 |
| QHD | 1279.5 | 1277.5 | -2.0 |

战意条以玉青显示充能，100% 时变为朱砂底色，金边透明度随时间缓慢变化。满格与真实油罐释放使用同一帧取证。

- FHD 在 charged-16 采到 4334 个火焰纹理主色像素。
- QHD 在 charged-16 采到 7756 个火焰纹理主色像素。

## 第四章守城第三波性能

| FHD 机位 | 帧数 | 平均 FPS | P95 ms | P99 ms | 最慢 ms | 3D draw calls 峰值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| low | 4943 | 59.97 | 16.69 | 16.78 | 26.99 | 164 |
| high | 4932 | 59.98 | 16.7 | 16.81 | 17.21 | 141 |

Dora 1.10.2.10，Windows 本机，1920×1080。两个机位分别从第三波开始到结束逐帧计时，进程工作集最高 339.4 MiB。draw calls 取自 View3D 场景统计，进程峰值包含场景、纹理和音频。
压力用例固定满战意，并在末波把头目与存活友军摆入可交锋距离，使用正常命令、箭矢命中、主角攻击和架势规则产生特效。低、高机位分别统计。各效果可在同一波先后发生。

```text
native effects low: rally=1 oil=10 break=1 heavy=29
native particles peak=3 ally_fire_arrows=9 pool=3
native effects high: rally=1 oil=9 break=1 heavy=29
native particles peak=3 ally_fire_arrows=8 pool=3
```

## 回归与交付范围

- journey 从序章连续推进 32 个节点、18 波战斗至尾声与家园。reload 在新进程读取四个章节边界、结尾和家园。自动验收会跳过过场、加速部分未录制的流程。
- entrySmoke 逐个启动八个公开入口。家园验证覆盖摆放、转向、移动、回收、撤销、读档与珍品结账。节点正常结束和主动停止两条路径均有检验。
- 59 份音频、15 枚图标及 26394 份章节基线文件通过 SHA-256 核对。完整 V4 文件摘要见 FILES_SHA256.csv。
- 展示片长 42.88 秒，1280×720，来自 611 个原生采样帧。画面按实际时间戳保持原速，以 24 fps 容器保存；音轨为同一 Dora PID 的 WASAPI 立体声回环，以 AAC 封装。画面/音轨校时残差 P95 为 64.9 ms。
- 六格图为原生截图裁切排版。游戏内的粒子由 Effekseer 实时生成，256×256 透明表面承担与 3D 场景的深度合成。放大至极近距离可见纹理分辨率限制。此次验收包含自动化摆位和原帧审图，玩家手感与主观听感留待复核。

## 关键入口

EffekManager.lua 管理池和清理，CombatPeople.lua、DefenseTools.lua、HomeStudio.lua 对接实际事件。V3Panels.lua 与 voxel_ui_layer.lua 对接手札及战意条。V4Review.lua、V3Cases.lua、SiegeBenchmark.lua 对应画面、流程与性能验收。构建方法和兼容性试验见 EFFEKSEER_VFX_REPORT.md。
