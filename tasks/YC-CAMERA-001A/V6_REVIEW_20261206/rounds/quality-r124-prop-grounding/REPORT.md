# 晒网架、鱼篓与码头接地复验

## 场景调整

码头与晒网场共用同一件新晒网架。柱脚落在河石座，横枋由木销和斜撑连接，网绳用两股绑绳固定，三枚陶坠压住弧形下缘。网孔为真实几何间隙。底色区分河石、湿木、麻绳和陶坠，木纹与纤维变化接入低模的切线空间法线，粗糙度贴图分开表现四类表面。

以 Dora 实际加载的铺面三角形采样。晒网场两只柱脚与鱼篓原来埋入硬地 0.034 H，现在底面均为 0.034 H。码头木板上的架脚为 0.035 H，粮袋木台为 0.080 H。共采样 126 点，修订后各接合面的竖向误差小于 0.001 H。晒网场源布局和运行配置保存同一标高。

- [同机位对照](Dora-%E6%99%92%E7%BD%91%E6%9E%B6%E5%90%8C%E6%9C%BA%E4%BD%8D%E5%AF%B9%E7%85%A7.jpg)
- [四向参考](REFERENCE_NET_RACK.png) · 参考提示词与来源
- [Blockbench 四向白模](Blockbench-%E6%99%92%E7%BD%91%E6%9E%B6%E5%9B%9B%E5%90%91%E7%99%BD%E6%A8%A1.jpg) · 可编辑白模
- Blender 高低模 · [现行 GLB](../../../chapter_complete/full_campaign_v6/scene_new/07-net-rack-color.glb)

## 贴图与运行回归

Blender 5.2.2 的实雕高模 35,940 面，闭合低模 5,726 三角面。正式 GLB 使用一个绘制批次。512 像素图集占用 63.40%，采样未发现 UV 重叠，法线投射命中有效 UV 像素的 99.53%。贴图分别携带底色、烘焙法线和粗糙度。

Dora 1.10.2.7 私有桌面静音。四条绕行使用现行游戏移动入口。晒网场走过架子两侧，码头靠鱼篓侧用了更宽的绕行线。正穿会被网挡住，摄像机射线能透过网孔，木柱和横枋仍挡射线。每处晒网架使用一具原生静态复合碰撞体，两处合计减少四具静态碰撞体。

| 同机位各取 120 帧 | 调整前 P95 | 调整后 P95 | 超过 33.4 ms 的帧数 |
| --- | ---: | ---: | ---: |
| 晒网场 | 16.67 ms | 16.67 ms | 0 → 0 |
| 码头 | 16.67 ms | 16.67 ms | 0 → 0 |

登船、回岸和主堡门引路通过。31 项地图关系全部通过。自动回归从序章跑完 32 个节点和 18 波战斗，经尾声与片尾进入家宅。正式自动存档 SHA‑256 为 `06DBB223D312F02A158D36BBE94FD19EFDD571EE29625BFDD9EDC6CB9712C802`。

- [UV 布局](work/net-drying-rack/uv-layout.png) · [棋盘格](work/net-drying-rack/uv-checker.png) · [底色](work/net-drying-rack/albedo.png) · [法线](work/net-drying-rack/normal.png) · [粗糙度](work/net-drying-rack/roughness-metallic.png)
- [几何与投射记录](work/net-drying-rack/verified.json) · [接地与帧时](VERIFICATION.json) · [移动与射线](ground-after/rack-checks.tsv)
- [城门与码头通行](../quality-r13/access-installed/checks.tsv) · [地图关系回归](../quality-r113-folk-entry/regression/relationships.tsv) · 完整主线


> 本轮索引收录正式对照和可独立审阅的数据。其余本地取样路径已略。
