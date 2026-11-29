# 原生粒子与世界渲染

## 文件与导出

六套效果各有一份可编辑的 1.80.8 `.efkefc`、一份可复建的 XML `.efkproj`、三张原创 RGBA 纹理和一份供 Dora 加载的 `.efk`。制作源为 `make_effects.py`。PNG 由曲线、色块与透明度程序生成，粒子位置、速度、扩张、寿命和淡出在工程中定义。

本机 Dora 的 `Script/Lib/Dora/en/Dora.d.ts` 声明了 `EffekNode:play(filename, pos, z)`、`stop(handle)` 和 `onEffekEnd(callback)`。节点继承普通 Node 的变换。当前绑定没有逐句柄的播放速度设置。引擎运行日志报告 1.10.2.10。

本机 Effekseer 1.80.8 成功生成编辑工程及 SKFE 1810，Dora 播放此运行格式返回 -1。使用官方便携版 1.70e 从同一 XML 再导出，检查六个运行文件的头部均为 SKFE 1710。两个工具均采用 `-cui` 模式。复建时依次运行以下命令，检查项目目录中的 FILES_SHA256.csv 可核对本次交付实物。

```powershell
python -B .\make_effects.py
python -B .\export_compat.py --tool ".\_runtime\compat\Tool\Effekseer.exe"
```

1.80.8 的运行格式测试件放在临时导出目录，最终资源使用兼容导出。工具依据见 [命令行说明](https://effekseer.github.io/Helps/18x/Tool/zh_CN/ToolReference/index.html) 与 [1.70e 官方发布](https://github.com/effekseer/Effekseer/releases/tag/170e)。

## 原生播放与章节 HUD 共存

直接把 EffekNode 加入 Node3D 被本机绑定拒绝。把它作为场景兄弟节点时，曾收到六个正常结束事件，但固定机位截图没有对应的六处画面变化。直接在 Surface3D 中长期保留运行的 EffekNode 能显示粒子，却会让打开的信笺消失。前后对照位于 evidence/v4UiProbe-ca9ae9b2。引擎源码将运行中的 EffekNode 数量作为启用整场后处理的条件。[View.cpp](https://github.com/IppClub/Dora-SSR/blob/main/Source/Render/View.cpp)

最终 EffekManager 为每个并发效果分配一个原生 EffekNode 和 256×256 透明 RenderTarget，粒子由 Effekseer 实时绘制。专用 Scheduler 在每帧更新期间接收结束通知，随后将粒子源移出运行场景树。Surface3D 将透明纹理放到事件的三维坐标，朝向屏幕并参与场景遮挡。信笺在特效前后均可见的复测位于 evidence/v4UiProbe-33065188。每个效果的局部粒子合成在同一块朝向镜头的表面，因此其内部粒子与墙角逐颗交错的精度受限。

每个槽同时只承担一个播放句柄。普通火箭命中在已有 5 个效果时让位给重要事件，总并发上限为 10。自然结束隐藏对应表面，重用其节点及纹理；结束战斗停止活动句柄，退出章节清理整个池。十槽并发时，仅 RGBA 色缓冲合计 2.5 MiB，其他引擎与驱动内存另计。

## 触发与实测口径

| 运行资源 | 游戏时机 | 锚点 |
| --- | --- | --- |
| fx_combo_heavy | Attack01 第四式动作命中窗口 | 主角位置 |
| fx_perfect_dodge | 成功触发极限闪避，或恢复本波检查点前 | 闪避者或回溯前的位置 |
| fx_rally_horn | 战意满格且实际接受 Q 命令 | 当前主角 |
| fx_oil_fire | 已布置油罐释放，或燃火箭矢实际命中 | 器械作用点或被击者 |
| fx_boss_break | 已受友军牵制的头目架势降至零 | 当次受击头目 |
| fx_cook_golden | 黄金火候判定后进入摆盘阶段 | 小馆灶面上方 |

固定角色、机位与场景时钟，在同一坐标逐个播放，保留播放前、播放中和全部消散后的原生 TGA。pixel_diff.csv 计入与前后两帧最大通道差均超过 14 的画面中央像素，记录数量与范围。六格审阅图由各原帧等像素裁切排版并叠字，游戏截图保留整帧。另行通过游戏规则驱动出锅、完美闪避、回溯、第四式、守具、火箭、号令与破架，记录在对应进程的 test.log。