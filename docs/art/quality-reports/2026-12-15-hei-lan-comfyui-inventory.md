# HEI-LAN现场盘点：优先复用ComfyUI做二维伪3D

> [美术研究总索引](<../README.md>) · [文档与证据约定](<../../../CONTRIBUTING.md>)

> **归档状态（2026-12-17）：**历史库存快照；“下一次12张”已经执行，执行成功不等于图像目标通过。当前解释以[Comfy R2](<2026-12-15-hei-comfy-depth-ip-comparison.md>)和[研究索引](<../README.md>)为准。

**检查日期：2026-12-15，Asia/Shanghai。使用SSH别名HEI-LAN。用户明确：当前伪3D不需要3D资产；本轮目标是检查既有环境，不是部署新栈。**

> **同日后续执行已完成：**用户随后要求停止ASR并运行对照；现有Depth／IP模型已实际成功执行12张，结果与服务结束状态见[实测报告](<2026-12-15-hei-comfy-depth-ip-comparison.md>)。本文“未启动／未加载”描述的是此前只读盘点阶段，不是最新执行状态。

## 1. 结论与上一轮建议的调整

1. **已有足够的文件级组件，值得先测试纯二维SDXL＋Depth ControlNet＋IP-Adapter。** 不必先安装Diffusers0.43／新Python环境，也不必先运行图生3D。
2. **ComfyUI有现存环境、启动脚本和历史运行记录，但本次未发现正在运行的服务。** 节点存在不等于本轮成功注册，权重存在不等于模型成功加载。
3. **空间控制先用已有Depth mid，不先下载Union／Canny／normal。** 上轮提到的Union在此机器只有相关节点源码，没有在检查到的活动模型树内找到权重。
4. **所有交付仍可为二维PNG／spritesheet。** 几何约束用的二维深度图与轮廓图可以独立制作；若借用少量解析体块，只是离线控制图生成器，不要求生产级mesh、UV、PBR或模型导出。
5. Workshop确有实际3D生成权重和二进制，但目前对这个任务更有价值的是其中的抠图、边缘清理、局部修补与ComfyUI接口代码。

本轮没有远端写文件、安装／升级、启动／重启、CUDA／模型导入、模型推理或生成调用；未停任何现有GPU作业。仅在本仓库保存检查证据和文档。

## 2. 证据与覆盖范围

- [ComfyUI文件与工作流清单](<../../../artifacts/hei-lan-comfy-audit-20261215/comfy-filesystem.json>)：模型目录、39个自定义节点条目、103个可解析图工作流、相关safetensors头部验证及组合建议。
- [Workshop清单](<../../../artifacts/hei-lan-comfy-audit-20261215/workshop-inventory.json>)：AssetFurnace及相关目录、实际权重／二进制、二维组件源代码位置与缺口。
- [运行状态与环境元数据](<../../../artifacts/hei-lan-comfy-audit-20261215/runtime-status.json>)：现场进程／端口、已有Python环境、历史日志中的版本和启动时间。

这是有界目录检查，不是全盘搜索：活动模型树深度6，节点源码深度4，用户工作流深度6，VMaker外部工作流深度5；Workshop为针对性目录检查。未输出提示词历史、凭据、环境变量或日志原文；大权重未全量读取／散列，只对选定safetensors读取有限JSON头部、张量形状与文件范围。

## 3. ComfyUI环境与运行状态

公开文本使用环境路径占位符；历史原路径仅保留在本地证据中，实验版本与观察结果不变。

```text
ComfyUI根目录： COMFY_ROOT
启动脚本：      COMFY_ROOT/start_comfyui.sh
已有环境Python：CONDA_ENV/bin/python
```

| 检查项 | 观察结果 |
|---|---|
|SSH目标|HEI-LAN，与上一轮HEI快照为同一主机；具体账户及主机标识仅存本地|
|GPU|RTX3090，总24576MiB，检查时空闲18575MiB；快照不是显存预留|
|ComfyUI源码版本|0.34.0|
|已有Conda环境|Python3.10.0、torch2.9.1、Diffusers0.35.2、Transformers4.57.3；来自包元数据，不是执行导入|
|历史日志|2026-11-30记录启动至127.0.0.1:8188，torch2.9.1+cu128|
|本次进程／端口|未发现匹配ComfyUI的进程；8188／8000未监听；已检查其他服务未返回ComfyUI system_stats|
|Docker／systemd|本次运行中容器列表和所查service文件未发现ComfyUI；不代表不存在其他未检查的用户／代理配置|

因此下一步是**使用现存环境启动并验证**，而不是根据系统Python3.14重建整套环境。本轮没有替用户启动。

## 4. 直接相关的实际模型

下表尺寸为磁盘文件，不是显存要求。文件路径均相对下面的远端目录：

```text
COMFY_ROOT/models/
```

| 能力 | 实际文件 | 状态／注意 |
|---|---|---|
|SDXL基础模型|`checkpoints/Animagine_XL_4.safetensors`、`AnythingXL_xl.safetensors`、`Illustrious-XL-v1.1.safetensors`、`waiIllustriousSDXL_v170.safetensors`|各约6.94GB，头部形状符合SDXL；均偏动漫／插画家族，不能据此承诺车辆预渲染画风|
|参考外观|`ipadapter/ip-adapter-plus_sdxl_vit-h.safetensors`|847,517,512字节，SDXL交叉注意力宽度2048；有标准版同类权重|
|参考图编码器|`clip_vision/clip_vision_h.safetensors`|1,264,219,396字节，F16，形状确认ViT-H/14，匹配上述vit-h IP-Adapter|
|另一份编码器|`clip_vision/CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors`|同架构F32约2.53GB，不是bigG；首测可用较小F16版|
|深度空间控制|`controlnet/controlnet-depth-sdxl-1.0-mid.safetensors`|1,090,369,822字节，头部符合SDXL控制模型；值得首先复用|
|Tile控制|`controlnet/TTPlanet_SDXL_Controlnet_Tile_Realistic.safetensors`|约2.50GB；偏细节／重绘控制，不等于相机角度锁定|
|人体姿态控制|`controlnet/control-lora-openposeXL2-rank256.safetensors`|约774MB；不是车辆几何控制的优先路线|
|超分|`upscale_models/4x-UltraSharp.pth`|66,961,958字节；超分不修复相机，首轮测量先关闭|

头部完整范围与文件长度匹配是格式证据，不是整文件哈希校验或模型加载验收。

### 已有节点与实际缺口

- IPAdapter Plus源码及Advanced／StyleComposition等节点在；ControlNet辅助预处理器源码也在。
- **DepthAnything／MiDaS／Zoe／BAE等有节点包装，不等于估计器权重已缓存。** 检查到的aux默认ckpts只有DWPose权重。导入预制深度PNG可跳过估计器与自动下载。
- Union类型选择节点源码存在，但活动模型树内未见Union／normal ControlNet权重，也未见独立Canny权重。
- 未见MV-Adapter／MVDream／Zero123／相机LoRA的现成安装证据。
- Qwen／FLUX相关源码、节点与示例存在，但所查unet／diffusion_models只有占位文件，Qwen VAE／text_encoder子目录为空；Workshop里的Qwen3-ASR是音频模型，不是Qwen图像模型。
- 四个SDXLcheckpoint都是风格化家族。先验证结构控制，不把初次画风不合适误判为空间控制失效；真正需要新增模型时再单独决定。

## 5. 工作流现状：有模板，但没有已验证的Depth＋IP组合图

实际读取了103个可解析图工作流，保留节点类型和模型引用，不读取／输出用户提示词。

- 用户默认测试图引用现有Animagine＋TTPlanet Tile＋UltraSharp，可以作为基础加载／SaveImage链参考。
- IPAdapter示例和VMaker社区工作流都在，但有的引用缺失的SD1.5、Proteus或AlbedoBase；不能直接把示例JSON判成现成可跑。
- 两个Advanced_V38社区图虽同时有IP与ControlNet节点，实际指向noobIP／bigG／其他Canny或pose权重，不是本机vit-h＋depth组合。
- 本次检查未见引用现有Depth mid的现成图，也未核验出已就绪的SDXL＋IPAdapter＋Depth组合图。
- 部分3D纹理工作流引用缺失的Union ProMax／Juggernaut；Qwen模板引用的图像权重也缺失。模板引用不是安装证据。
- 三个用户JSON有解析问题；一个自定义节点源文件静态解析有SyntaxError。它们不必阻止基本图运行，但启动时要观察实际节点注册结果，而不是全量盲升级。

### 最小二维图：仅复用已安装权重

下面是待组装的连接关系，不是已经执行／保存到远端的工作流：

```text
CheckpointLoaderSimple（已有SDXL）
 ├─ MODEL → IPAdapterAdvanced ──────────────────────────────┐
 │             ↑ Plus SDXL vit-h + clip_vision_h           │
 │             ↑ 母图LoadImage（完整车体letterbox进方形）    │
 ├─ CLIP → 正／负提示 → ControlNetApplyAdvanced ────────────┤
 │                         ↑ Depth mid                    │
 │                         ↑ 目标方向深度PNG LoadImage      │
 └─ VAE ────────────────────────────────────────┐           │
                              KSampler ←───────┼───────────┘
                                  ↓           │
                              VAEDecode ←─────┘
                                  ↓
                              SaveImage PNG
```

A仅Depth，B同Depth＋低强度IP，C仅IP作为控制效应对照；相同checkpoint、画布、seed、采样配置。先两方向两seed，不直接拼八图批量；不加人物LoRA、Tile、超分或面部修复来混淆比较。

**这仍是二维生成管线。** 深度控制PNG可以由已知投影参数解析生成，或从合适图像估计；后者只反映输入图像的深度，不会自动得到新的正确视角。普通坐标架RGB不直接充当深度图。目标控制图应体现车体层次／轮廓并保持画布注册，且需近亮远暗等编码约定匹配权重。

我们已有[Pillow／NumPy正交引导脚本](<../../../artifacts/image25-block-guide-study-20261215/render_guides.py>)，内部已有投影与z-buffer。后续可以只导出其深度／覆盖PNG，不生成或交付3D文件；这比引入完整图生3D栈更符合当前需求。现有脚本本轮未修改，坐标板／标注合成图也不是直接可喂Depth ControlNet的控制PNG。

## 6. Workshop里哪些值得借用

主要项目远端位置：

```text
WORKSHOP_ROOT/AssetFurnace
WORKSHOP_ROOT/wai_v170_B200
```

### 优先借用的二维组件

| 组件 | 文件位置（相对AssetFurnace） | 对当前任务的价值 |
|---|---|---|
|抠图与边缘清理|`image_to_3dlab/matte.py`|有意义alpha检查、BiRefNet抠图、半透明边缘去污染；实际BiRefNet-lite ONNX存在，尚未本轮执行|
|局部修补|`viewer/image_api.py`|先局部生成，再羽化贴回以保留修补区域外像素；适合避免修天线却把整车角度改掉|
|中性参考背景|`image_to_3dlab/back_view.py`|参考图统一灰底／画布，减少背景和裁剪变化|
|ComfyUI传输|`image_to_3dlab/comfyui_backend.py`|上传、排队、history、view下载逻辑可复用；现有结果过滤只收mesh／压缩包，接PNG需小改|
|轮廓／叠图检查|`scripts/compare_to_source.py`及相关工具|可借用接触表、alpha轮廓叠图；角度验收仍沿用本项目P3D-QC|

AssetFurnace的纯图片生成／参考编辑API源码确实存在，但其自身sdcpp二进制和所配置FLUX／Qwen图像权重在检查位置缺失；应借用代码思路／接现有ComfyUI，而不是把README菜单当作已就绪推理服务。

WAI项目另有可解析的标准节点API／GUI图和实际LoRA，证明PNG工作流骨架已经存在；人物／风格LoRA不是车辆视角约束，不作为本次默认组件。

### 已有3D生成设施作为背景保留

- AssetFurnace实际含Pixal3D单图／多图两组GGUF、原生二进制及CUDA库，不只是模型名目录。
- 包含SkinTokens绑定权重，但本任务不需要骨骼。
- 名为trellis-cli的二进制来自Pixal3D实现，不代表另有原版TRELLIS Python管线。
- Hunyuan的NumPy正交法线／位置渲染源码可单独借用，但其world normal／position不直接等于SDXL depth；当前已有本仓解析渲染器，没必要为此先接整套AssetFurnace。

**本轮不建议生成mesh、贴图、UV或绑定资产。** 仅在后续纯二维路线实测收益不足、用户又选择进一步探索时，才重新讨论3D中间表示。

## 7. 建议的下一次实际验证

1. 用原启动脚本／原环境启动现存ComfyUI，核验system_stats与object_info，确认IPAdapterAdvanced、ControlNetLoader／ApplyAdvanced、SaveImage注册；不升级、不一次修所有无关节点。
2. 准备45°／315°的纯深度PNG及母图，先验证深度编码与画布注册；不要求任何3D资产。
3. 只用现有模型组装A/B/C，2方向×2seed×3组，共12张；先跑一张验证加载，再执行其余对照。
4. 原始输出先按相同P3D-QC口径测车体X/Y直边与结构，再评价外观；记录实际显存、耗时、模型文件名与参数。保持无warp的原图证据。
5. 只有确认现有Depth路径的具体短板后，才考虑新增Canny／Union或更适合车辆的checkpoint；不要以新部署替代本轮已有环境复用。

以上是后续验证计划，本轮未启动服务、未排队生成，也没有效果改善的实测结论。
