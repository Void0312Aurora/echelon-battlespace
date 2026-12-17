# HEI本地部署：几何控制与多视图社区路线

> **归档状态（2026-12-17）：**历史环境／选型建议，文中的“当前优先”和下一步不再作为执行顺序。[Comfy R2](<quality-reports/2026-12-15-hei-comfy-depth-ip-comparison.md>)已判图像任务失败；后续SEVA与社区网格结果见[研究索引](<README.md>)。

**调研：2026-12-15，Asia/Shanghai。用户现允许经SSH使用HEI部署模型；本轮仅只读硬件检查与官方源码／模型卡核验，没有安装、下载模型、启动服务或生成图片。**

> **同日现场更新：**用户指定HEI-LAN，确认已有ComfyUI，并强调当前伪3D不需要3D资产。后续盘点已发现可复用的SDXL＋Depth mid＋IP-Adapter／ViT-H权重与原Python环境；当前优先**复用既有ComfyUI完成二维PNG控制生成**，而不是新装Diffusers或先生成mesh。实际库存、服务状态与下一步见[HEI-LAN现场报告](<quality-reports/2026-12-15-hei-lan-comfyui-inventory.md>)。本文后面的新部署／固定mesh路线保留为备选，不再作为当前默认执行顺序。

## 1. 对当前问题的结论

本地部署最有价值的新增能力不是另换一个接受“坐标架图片”的通用模型，而是：

1. **把深度／边缘／法线作为网络内的空间条件**，直接作用于去噪；
2. **先固定同一个三维资产，再生成材质／贴图，最后确定性正交渲染八方向**。

前者可测试是否明显降低误差，但仍为学习到的软约束；后者可以固定相机与跨图几何。固定相机并不让错误模型自动变成正确车辆：七轮、炮塔、履带、天线与附件位置仍需建模／修正。最终游戏可以只使用2D sprite，不必引入运行时3D资产系统。

背景：[八方向实验](<quality-reports/2026-12-15-current-model-eight-view-generalization.md>)、[体块软参考对照](<quality-reports/2026-12-15-block-geometry-assist-comparison.md>)、[用户2.6候选测量](<quality-reports/2026-12-15-user-image26-candidate-measurements.md>)。它们测试的是普通图像参考，并非本节ControlNet的网络内条件。

## 2. HEI现场条件

SSH别名HEI，2026-12-15只读快照：

| 项目 | 实际检查 |
|---|---|
|系统|Linux x86_64|
|GPU|RTX3090，24576MiB总显存，18575MiB空闲（约18.1GiB），驱动580.178.04|
|RAM|121GiB总计，约111GiB available|
|磁盘|根／home同分区，约164G可用|
|工具|python3与nvcc存在；python3为3.14.4；blender未在当前PATH|

这是瞬时资源，不是预留或推理峰值。没有停止当前占显存进程。系统Python3.14不直接用于这些科研栈，部署时使用独立环境；当前Diffusers路线采用Python3.11较合适，MV-Adapter／3D栈单独固定环境，避免污染Echelon-Forge已有环境。

## 3. 第一优先验证：SDXL＋空间ControlNet＋参考外观

### 3.1 可执行社区做法

```text
同一个参数化车辆mesh
  → 固定正交相机、尺度、pivot、画布
  → 导出对齐的深度＋Canny/轮廓，法线可后加
  → SDXL＋ControlNet条件去噪
  ＋ IP-Adapter引入母图外观
  → 每张原图测量角度、轮廓与结构
```

与此前试验的区别：不是希望模型“看懂第二张灰色体块”，而是专用空间控制网络向主去噪器注入对应条件残差。官方机制见[Diffusers ControlNet文档](https://github.com/huggingface/diffusers/blob/v0.43.0/docs/source/en/using-diffusers/controlnet.md)。

推荐最小组合：

- `stabilityai/stable-diffusion-xl-base-1.0`。
- `xinsir/controlnet-union-sdxl-1.0` **original**，先depth＋Canny，normal作为后续消融；不是同仓ProMax权重混用。
- 原版Union模式depth=1、thin-line/Canny=3、normal=4，网络支持多条件融合；[模型卡](https://huggingface.co/xinsir/controlnet-union-sdxl-1.0)、[作者代码](https://github.com/xinsir6/ControlNetPlus)。
- 可选`h94/IP-Adapter`的`ip-adapter-plus_sdxl_vit-h.safetensors`，对应ViT-H编码器是`models/image_encoder`，不是bigG的`sdxl_models/image_encoder`；[官方模型卡](https://huggingface.co/h94/IP-Adapter)。车辆不使用FaceID分支。
- [Diffusers v0.43.0原生Union管线](https://github.com/huggingface/diffusers/blob/v0.43.0/src/diffusers/pipelines/controlnet/pipeline_controlnet_union_sd_xl.py)包含IPAdapterMixin与多个control_mode，可在同一UNet使用控制残差和图像embedding；这是源码兼容性核验，尚未HEI执行。
- 另一条更直接文档基线是两个独立SDXL ControlNet：官方Canny＋depth-small组合。depth-small为实验性小模型，不能把它的速度／显存优势当作复杂几何更准的证据。

[ComfyUI IPAdapter Plus风格／构图JSON](https://github.com/cubiq/ComfyUI_IPAdapter_plus/blob/main/examples/ipadapter_style_composition.json)可借鉴外观与构图权重分离；该仓自2025-04-14为maintenance-only。首个可审计实验建议用短Diffusers脚本，后续再做ComfyUI界面。

### 3.2 防止再次测到同一种失败

- 几何图来自确定性渲染，不再对简模RGB用单目深度网络重新猜深度。
- 控制图与输出同画布，不逐方向独立裁剪／拉伸；深度远近编码、背景和法线坐标／RGB通道需匹配权重训练约定。Blender原始world normal EXR不是直接通用ControlNet输入。
- IP-Adapter过强可能引入母图构图与原视点；先试无IP、低权重IP，再调高。0.25／0.5只作为试验档位，不是已证实最优值。
- CLIP默认中心裁剪会损失非方形图的长炮管／履带，母图应先完整letterbox进方形。
- 不把SD1.5 normal ControlNet接到SDXL，不把MV-Adapter的position图随意当普通depth ControlNet输入。
- 初期batch1、逐图、fp16／CPUoffload，实测peak allocated/reserved、nvidia-smi与耗时；现有18.1GiB空闲使试验有可行性，但尚无本机峰值保证。

当前[Diffusers v0.43.0 setup](https://github.com/huggingface/diffusers/blob/v0.43.0/setup.py)要求Python≥3.11、torch≥2.6；MV-Adapter旧README的Python3.10不要直接混装进这一环境。

## 4. 最稳的最终路线：固定mesh＋生成贴图＋八向渲染

这是对“相机与几何精度”最直接的方案：

```text
人工／参数化mesh 或 image-to3D草稿
  → 校正轮数、车体／炮塔／炮管与附件
  → 保留几何权威副本
  → AI生成贴图／材质，投回同一mesh
  → 验证导出未改变表面／薄部件
  → 同mesh、同光照、ORTHO相机输出8×仰角30°
```

最终不再对每方向做高denoise重绘，否则会重新放开几何。允许用生成输出辅助材质设计，但最后的轮廓与深度由固定mesh渲染决定。刚性直边是否等于世界XY方向需由mesh明确，非从图片主观猜测。

### 4.1 MV-Adapter的正确用途是贴图，不是改两个参数直出八向30°

[MV-Adapter官方](https://github.com/huanngzh/MV-Adapter)确实提供image＋geometry条件、多视图注意力及[固定mesh图生贴图脚本](https://github.com/huanngzh/MV-Adapter/blob/main/scripts/texture_i2tex.py)。几何输入是position＋normal的六通道，身份参考另走reference注意力，不必再无条件叠IP。

关键限制经[推理脚本](https://github.com/huanngzh/MV-Adapter/blob/main/scripts/inference_ig2mv_sdxl.py)与[注意力实现](https://github.com/huanngzh/MV-Adapter/blob/main/mvadapter/models/attention_processor.py)核对：

- 普通i2mv虽接受azimuth列表，但现成脚本elevation硬编码0；
- geometry分支使用水平四视图＋顶底，共六视图，注意力也按六视图索引／拼接；
- “Image-to-Arbitrary-Views”展示行没有对应已发布权重／demo闭环；不能把`num_views=8`当作已支持八向30°。

适合做法：**用其标准六视图生成／投影UV贴图，再由同mesh渲染需要的八向30°**。官方输出是shaded RGB贴图，不自动等于干净可重打光PBR；要检查烘焙光照、接缝、重影和遮挡残留。

资源官方口径：普通i2mv约14G，text＋geometry >12G、image＋geometry >16G；这是配置说明，不是HEI峰值实测。SD2.1 geometry分支有<10G说明，可做低资源备选，但非同等画质证明。

作者实际[ComfyUI工作流目录](https://github.com/huanngzh/ComfyUI-MVAdapter/tree/main/workflows)有可下载JSON，包括view selector、SDXL ControlNet。它们仍是预设视图工作流，不是现成精确八向sprite管线。

## 5. 图生3D草稿候选

| 项目 | 官方资源／功能 | 对HEI判断 | 关键限制 |
|---|---|---|---|
|[TRELLIS原版](https://github.com/microsoft/TRELLIS)|Linux，NVIDIA≥16GB；单图／多图条件，mesh等空间表示|较适合作为第一项图生3D草稿试验，18.1GiB当前空闲在纸面要求之上|薄杆、履带、未见面仍会补错；多图是免训练采样融合而非专门多图训练；原版纹理不等于完整生成式PBR|
|[TRELLIS.2](https://github.com/microsoft/TRELLIS.2)|Linux，≥24GB；4B，原生PBR；已发布[现有mesh纹理生成](https://github.com/microsoft/TRELLIS.2/blob/main/example_texturing.py)|3090总显存恰在下限，但当前空闲不足以承诺；真实stage-offload存在，仍需实测|官方验证A100/H100，时间表不可外推3090；DINOv3/RMBG等依赖访问与许可单列|
|[Pixal3D](https://github.com/TencentARC/Pixal3D/tree/master)|基于TRELLIS.2、像素回投影；[官方CLI](https://github.com/TencentARC/Pixal3D/blob/master/inference.py)称low_vram峰值约18G→10–12G|值得作为第二阶段身份保持／显存候选；该数字为代码help声称，非本机测试|默认master，NATTEN／T2依赖复杂；相机估计和草稿重建不保证七轮或正交八向；实际DINO依赖与NOTICE有落差需固定核对|
|[Hunyuan3D-2.1](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1)|shape10GB／paint21GB／合用29GB|shape单独可列备选；完整PBR同时驻留不适合当前空闲资源|分阶段／offload需代码实测；Gradio --low_vram_mode不等于完整paint offload；自定义条款额外复杂|

社区[visualbruno/ComfyUI-Trellis2](https://github.com/visualbruno/ComfyUI-Trellis2)确有MeshOnly、MeshTexturing、MeshWithTexturing等JSON，提供现成组合实践，但依赖作者fork／CUDA扩展，并不是官方一键兼容保证；Preview3D默认透视也不是最终正交sprite相机。

**几何锁定特别注意：**TRELLIS.2普通导出即使remesh=False仍可能simplify、清小部件或补洞，天线可在后处理阶段丢失；不要只看模型宣传的细节。texture-only路径更贴近保留表面，但仍有归一化、轴转换、UV顶点分裂，导出前后必须比较几何／轮廓权威副本。材质alpha、置换也需显式设置。最后交给Blender渲染，并不自动消除前段运行依赖的问题。

## 6. 许可是工程选型项，不只看顶层徽章

这是来源条款核验摘要，不替代具体产品发布时的许可审阅。

- Diffusers代码Apache2；Xinsir Union、h94 IPAdapter、MV-Adapter权重卡Apache2。SDXL基础权重／部分独立ControlNet仍有各自OpenRAIL条款，不能按代码许可概括全链路。
- MV-Adapter与TRELLIS系使用nvdiffrast；[NVIDIA LICENSE §3.3](https://github.com/NVlabs/nvdiffrast/blob/main/LICENSE.txt)当前明示研究／评估的非商业使用限制。TRELLIS.2固定的v0.4.0也有该限制，nvdiffrec亦需单列。顶层MIT／Apache不是端到端商业承诺。
- TRELLIS.2另涉及DINOv3自定义条款和[BRIA RMBG-2.0](https://huggingface.co/briaai/RMBG-2.0)非商业／商业许可分支；透明输入不必然绕开官方加载依赖。
- [Hunyuan3D-2.1条款](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1/blob/main/LICENSE)有地域限制并明确延伸到Output，以及用途／规模条件；若希望游戏全球发行，这会显著影响优先级。不要仅引用“腾讯不主张输出版权”就忽略其他条款。
- ComfyUI包装代码GPL等与模型权重是不同层。试验、内部生产、对外发布分别固定依赖及权重版本再判断。

最小SDXL＋ControlNet路线采用Blender输出条件图，可避开为geometry raster专门引入nvdiffrast，但仍要核查实际选用的其余依赖／权重。

## 7. 推荐的最小验证顺序

### 第一阶段：先回答空间条件能否控制误差

1. 暂不部署一整套3D生成器，先建立**带七轮／车体关键直边的参数化中等简模**，比旧灰色体块更接近母图轮廓。
2. 先只渲染45°与315°，β30、正交，同orthoscale／画布／pivot，保存alpha、depth、edge与RGB。
3. 启用SDXL＋Union depth+Canny；A不加IP，B加低强度IP。至少两个固定seed、相同控制图，batch1；无需先LoRA训练、换refiner或加超分。
4. 记录X/Y逐组误差、轮廓IoU／边界距离、关键点像素位移、轮数和附件、显存峰值／时间。先在参数化模型渲染图上校验测量器。
5. 若两视角几何与外观都有收益，再扩八向；若仍漂移，停止以逐视图扩散作为空间权威，进入固定mesh贴图路线。

这不是保证新模型一步达到任意阈值；阈值按最终sprite尺寸和旧P3D-QC测量限制预先冻结，不把26.565°套到全部正轴方向。像素栅格本身也有端点量化误差，不能追求浮点零残差。

### 第二阶段：固定形体、降低返工

先试TRELLIS原版草稿或直接参数化建模，修正轮数／比例和薄部件，再评估MV-Adapter或TRELLIS.2 texture-only。只要最终相机出自同一个固定mesh，八方向切换不再重新发明底盘与炮塔；画风不足可从材质、光照和固定几何贴图入手。

本轮未执行部署；后续部署需独立目录、锁定环境、磁盘／显存预算，不停止HEI现有作业，不改系统Python。模型权重来源、commit、SHA256、依赖条款和测试结果作为资产流水线证据保留。

## 8. 调研边界

内置web_search本轮HTTP401，未改搜索配置；随后直接读取官方仓库、模型卡、源码和实际JSON。上述“已支持”是资料／源码核验，不是HEI推理测试，尚无本项目的新模型效果、速度或显存实测。
