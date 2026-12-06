# Dora 独立试景

在 Dora 1.10.2.7 的本机独立场景中核验。运行时顺序为站姿、前行、持图与角色动作、四套换装、四套换装走步与屈膝。

用安装目录的 Dora.exe 通过 cli run -p 打开这个目录，入口为 init.lua。场景只引用同目录的 GLB。保留了本轮 [采集日志](DORA_ENGINE.txt) 和 [检测数据](DORA_RUNTIME.json)。[Dora 实机走步定帧](SCREEN_Walk.png) 保留在同一目录，原录像已清理。

比例沿用 33.52 BB 成年男参考为 1H。实际试景比例对所有样件为 16/33.52。BBMODEL 的脚底坐标为 Y=0，上轴 +Y，源面向为 −Z。GLB 在该场景按 180° 旋转朝向 +Z。下表以试景单位列出加载时的高度和脚底，正式游戏尺寸与碰撞待定。

| 样件 | GLB | 高度 | 最低 Y |
|---|---|---:|---:|
| 王叔果卷图 | [npc-004_main.glb](npc-004_main.glb) | 0.96420 | 0.00000000 |
| 儿童无包 | [npc-012_bare.glb](npc-012_bare.glb) | 0.69988 | -0.00000001 |
| 宁村来客 | [npc-015_main.glb](npc-015_main.glb) | 1.00194 | 0.00000000 |
| 王叔果展图 | [npc-004_spread_map.glb](npc-004_spread_map.glb) | 0.96420 | 0.00000000 |
| 儿童右腰包 | [npc-012_bag.glb](npc-012_bag.glb) | 0.69988 | -0.00000001 |
| 农户衣装 | [npc-014_field.glb](npc-014_field.glb) | 1.00194 | -0.00000000 |
| 商贩衣装 | [npc-014_merchant.glb](npc-014_merchant.glb) | 1.00194 | 0.00000000 |
| 议事长衣 | [npc-014_council.glb](npc-014_council.glb) | 0.96420 | 0.00000000 |
| 铁匠衣装 | [npc-014_smith.glb](npc-014_smith.glb) | 1.00194 | 0.00000000 |

王叔果两份 GLB 是本段录像的 r01 回放基线。其最终衣摆版与复验见[动作验收索引](../../../../../../asset_records/models/3D-NPC-003_v02/evidence/dora-motion/REPORT.md)。

### 实机抽帧

- [站姿](SCREEN_Stand.png)
- [向前走](SCREEN_Walk.png)
- [持图与角色动作](SCREEN_Action.png)
- [换装站姿](SCREEN_Wardrobe.png)
- [换装屈膝](SCREEN_WardrobeMove.png)
