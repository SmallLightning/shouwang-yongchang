# 3D-NPC-010 · Dora 独立验收

Dora SSR 1.10.2.7 的 12.5 秒录像依次展示站姿、原地走步、右膝屈曲和回到站姿。300 帧来自原生截图，加了段落字幕。

![](frames/PREVIEW_STAND.png)

[Dora 走步定帧](frames/PREVIEW_WALK.png) · [原地走步背视](frames/PREVIEW_WALK_REAR.png) · [屈膝帧](frames/PREVIEW_BEND.png) · [播放记录](DORA_RUNTIME.json) · [原生引擎日志](DORA_ENGINE.txt)

启动 Dora 后，运行 Dora cli run -p 指向本目录下的 scene 文件夹。场景由 Lua 入口、验收时同一哈希的 GLB 与独立展示底台组成。动作范围、脚底和后摆筛查见[总报告](../../REPORT.md)。
