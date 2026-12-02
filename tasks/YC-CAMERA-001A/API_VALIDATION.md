# Dora 本机 API 核验

声明来自安装目录 `C:\Daily_Software\Dora SSR\Script\Lib\Dora\en\Dora.d.ts`。Windows 独立进程版本与客户区、实际缓冲均保存在每档 trace.log 首行。ImGui 对应同目录 ImGui.d.ts。技术边界参考 YC-011A / YC-011A-R1 的报告。

| 接口 | 声明或已有调用 | 本次证据 |
|---|---|---|
| Camera3D.lookAt、Director.pushCamera/removeCamera | 2196、4963、4975 行 | CamRig 实际挂载；第三人称、分镜与观察场原生帧；章节重复启动 |
| Keyboard.isKeyPressed/isKeyDown、Mouse.delta/wheel/rightButtonPressed | 2534、2577–2595 行 | 接入真实输入轮询。可复现轨道测量通过同一输入处理函数注入位移，实体鼠标手感待浮风试玩 |
| AppEvent WindowFocusLost/Gained | 3020 行 | AppEvent 监听挂在独立宿主，自动输入焦点回归与网页点击端到端实测 |
| BodyDef3D、FixtureDef3D.box、PhysicsWorld3D.raycast | 4049、4092 行起及 YC-012A/native_collision.lua | 真实静态刚体、倾斜屋面、五条原生近裁切射线；室内测试记录命中和实际安全距离 |
| Model3D.getMaterial、Material3D.baseColor/alphaMode | 4131、4135、4204 行 | 按实例改材质，实测局部淡出及离开后恢复，保存独立同机位对照 |
| Node3D、DirectionalLight3D、Node3D.convertToWorldSpace | 同文件 Node3D/DirectionalLight3D 声明 | GLB 代理、可动部件和玉佩实际坐标；UI 适配器发布面部、手部、玉佩像素坐标 |
| App.saveScreenshot、bufferSize、runningTime、entry.stats | 806 行及同文件 App 和 Scene3DStats | TGA 来自主帧缓冲；PNG 同像素转码；CSV 记录实际帧间隔、draw calls、三角数 |
| Label、Director.ui、ImGui | LabelClass 7502 行起，ImGui.d.ts 第 665–671 行 | 轻量预演字幕和原章节面板；真实 Edge 页面通过本机回环适配器与 Dora 交换焦点 |

单独最小复现可运行 preview.lua，右拖环绕角色，再向宗祠门内移动。HD/FHD/QHD 自动复现入口为 CamExercise.lua。当前代理动作以独立刚体部件表达，角色正式蒙皮 Clip 的验证归建模线程。当前路线使用第三人称透视相机。

最小绑定复现为 CamProbe.lua，运行 ./run.ps1 api。原生射线结果和单立方体截图在 evidence/api-0a109d61/。
