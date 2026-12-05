# 3D-SOL-005 · 预备队候选编队试景

2026-12-03 · TEAM-ASSET-001-B。按 [任务卡](../../../tasks/TEAM-ASSET-001/B/PRODUCTION.md#3d-sol-005) 做落地预览。Dora SSR 1.10.2.17 Windows OpenGL 读取 3D-SOL-001、002、003 的候选 R1 装配 GLB。每种使用同一份原装配文件实例化四人，共 12 人。三组各为两行两列，模型、贴图和动作沿用源文件。

| 正面画面从左到右 | 运行源与工作稿 | 试景 X 中心 |
| --- | --- | ---: |
| 弓箭手 | [装配 GLB](../3D-SOL-001_v01/assembly/character.glb) · [源报告](../3D-SOL-001_v01/REPORT.md) | −1.62 |
| 长枪兵 | [装配 GLB](../3D-SOL-002_v01/assembly/character.glb) · [源报告](../3D-SOL-002_v01/REPORT.md) | 0.00 |
| 刀盾兵 | [装配 GLB](../3D-SOL-003_v01/assembly/character.glb) · [源报告](../3D-SOL-003_v01/REPORT.md) | +1.62 |

同组列间距 0.50、行间距 0.74，均为本次试景单位。候选统一缩放 16/33.585、旋转 180°，加载后、播放 Idle 前的包围盒底边读回 Y=0。镜头停在同一 Idle 相位。Walk 图在 0.500001 秒取样，模型仍在原地展示。三组均为空手，正式队列站位、装备持用及预备状态标记由游戏线确定。

正面能读到绿衣、蓝衣浅巾和褐衣浅头带，后排有遮挡。高位斜俯可以数清各组四个人，近似俯视能看清两排关系。指挥远景仍能读到三组色块和分组，角色面部、动作和持具细节不能从这一机位确认。正式接地还需结合 [Walk 接地复验](../../../tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01/REPORT.md)。

- [正面](previews/FRONT.png) · [左斜侧](previews/LEFT.png) · [右斜侧](previews/RIGHT.png) · [背面](previews/REAR.png)
- [肩顶近俯](previews/TOP.png) · [高位斜俯](previews/HIGH.png) · [指挥远景](previews/FAR15.png) · [Walk 取样](previews/WALK.png)
- [来源组合表](SOURCE_REFERENCES.md) · [实际场景脚本](previews/reserve-formation.lua) · [实测日志](previews/engine.txt) · [站位、取样时间及 SHA-256](previews/RUNTIME.json)

三份源仍待团队批准，版本、许可、正式包围盒和挂点随获批源登记。取得批准后，按真实校场位置和游戏标记复验；本次空手编队可用来对照站位遮挡和角色辨识。

复跑沿用 [B 包独立试景环境](../../../tasks/TEAM-ASSET-001/B/dora-preview-v01/REPORT.md#试景环境)。将表内三个装配 GLB 按资产 ID 命名，与 [平地](previews/ground.glb) 一起放入副本 `SmokeAssets/reserve-formation-v01`，再使用此处 Lua 作为副本 `Script/init.lua`。八张截图写在试景输入目录。

[YC-012A 原地图预备队试装](yc012a-reserve-v01/REPORT.md)补了原弓队预备槽、原面板及首章两种波次条件的实机证据。
