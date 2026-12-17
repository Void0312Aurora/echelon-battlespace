# 社区多角度图像生成工作流调研

> **归档状态（2026-12-17）：**历史机制／来源调研。文中执行优先级反映当日约束，不是当前部署计划；现行结果与边界见[研究索引](<README.md>)。未实际测试的社区模型仍为资料核验。

**调研日期：2026-12-14（Asia/Shanghai）。状态：来源核验与方案比较，尚未运行这些模型。**

**后续约束更新：本机部署模型不现实，而且用户要继续使用当前自定义模型。执行建议以[当前模型的可复用工作流](current-model-multiview-workflows.md)为主；本文保留模型机制、社区图与许可差异作为背景，不要求更换模型。**

**2026-12-15再次更新：用户已允许经SSH在HEI部署模型。最新推荐、只读硬件快照和源码／依赖限制见[HEI本地部署选型](<hei-local-multiview-options.md>)。上段保留为历史约束，不再表示当前排除远端本地部署。**

## 1. 结论与选型方向

沿用已成立的工程前提：当前 2.5 路线能生成一定角度误差内的候选。现在关注的重点从“能否换视角”转为 **整套视图的身份一致性、批量可控性与返工成本**，不继续追查网页端 2.6 身份。

社区已有三种本质不同的工作流：

1. **图像编辑＋角度提示／LoRA**：每方向生成一张，改造成本低，保留插画风格较方便；各张通常没有联合几何约束。
2. **联合多视图扩散／环绕视频**：多张图在一次去噪过程中交换信息，一致性设计更强；不少模型只生成预设相机，服务于三维重建而非精灵图。
3. **图生三维／简模＋纹理，再统一渲染**：相机、尺度、遮挡来自同一空间模型；前段形体仍可能错误，但后续每个方向不再重新“发明”零件。

**对本项目的推荐不是立即替换当前模型，而是分两条线：**

- **近期纯二维生产试验**：继续用现有2.5 API，借鉴“同母图星形生成＋锚点视图＋整套审阅”；另有已核验 **fal托管Qwen Multiple-Angles API**，无需本机安装LoRA／ComfyUI，见云端调研。
- **后续规模化与可动部件**：把“云端图生三维API→固定相机批量渲染”作为长期候选；最终只输出二维sprite，不意味着运行时一定采用三维模型。
- **研究背景**：MV-Adapter、SV3D_p等说明联合多视图的不同机制；未核实即用云端入口的模型不进入当前优先执行清单。

这是一份针对已核验代表项目的选择性调研，不是全网穷举或本机效果排名。内置搜索本次返回 HTTP 401，随后直接读取官方仓库、模型卡、节点源码与它们链接的社区实现；未改搜索配置。来源快照与哈希见[证据索引](../../artifacts/multiview-workflow-survey-20261214/source-manifest.json)和[补充索引](../../artifacts/multiview-workflow-survey-20261214/supplement-manifest.json)。

## 2. 先区分“相机控制”的四个层级

| 层级 | 实际输入 | 代表路线 | 能推断什么 |
| --- | --- | --- | --- |
| A：语义提示 | front／back-left／elevated 等文本 | 通用编辑、Qwen 角度 LoRA | 学到某类镜头分布，不是解析投影 |
| B：数值条件 | 相机角度 embedding／射线特征 | Stable Zero123、MV-Adapter、SV3D_p | 模型收到数值控制；输出仍是生成估计 |
| C：联合视图 | 多视图注意力、三维特征融合、视频联合去噪 | Zero123++、Era3D、SyncDreamer、SV3D | 改善跨图关系；不等于所有部件身份锁定 |
| D：同一空间资产渲染 | 固定 mesh／材质＋确定相机 | Blender 等 renderer | 相机与尺度由渲染器确定；模型本身的形体正确性另验 |

漂亮的 3D 相机 UI 可能只输出 A 级文本；一次输出 6 张也不表示支持任意角度。**视角多、画质高、几何一致与符合我们的投影合同是四个不同指标。**

## 3. 代表路线比较

表内尺寸是来源所述的默认／原生输出，不是本次实测；三维分辨率不等于最终二维渲染尺寸。

| 路线 | 输出与相机约束 | 适合的用途 | 本项目主要落差 |
| --- | --- | --- | --- |
| Qwen-Edit-2511＋fal 角度 LoRA | 8 方位×4 仰角档×3 景别；文本条件逐张编辑 | 有现成fal托管角度API | +30°是训练标签；正交、跨图零件一致性没有硬保证 |
| FLUX.2 Multi-Angles v2 | 角度词 LoRA，非 FLUX Kontext | 同类备选研究 | 卡片组合数量自相矛盾，数字仰角未闭合，base 许可另查 |
| Stable Zero123／Zero123C | 相对视角数值条件；ComfyUI 核心节点默认 256²，可批量角度增量 | 低分辨率新视角基线 | 非联合身份锁，输入相机／坐标需校准；C 与普通版权重条款不同 |
| MV-Adapter SDXL | 768²；正交射线条件＋联合视图；默认 6 个水平视图 | 联合多视图、风格 LoRA、几何引导纹理 | 现成节点不是 +30°八方向；修改相机列表不等于权重已适配 |
| Zero123++ v1.2 | 6×320²；固定相对方位，仰角 +20°／−10°交替，FoV 30° | 稀疏多视图→三维重建 | **FoV 30°不是仰角 30°**；不是固定俯视八方向 |
| Era3D | 6×512² RGB＋normal；标准模型输出正交、世界仰角 0° | 正交重建前端 | 预测输入相机不等于任意设置输出相机；缺两后斜向 |
| Wonder3D v1.0 | 6×256² RGB＋normal；输入相机坐标系中的正交视图 | 固定稀疏视图重建 | 斜母图的相机轴不等于车辆世界竖轴；非现成 30°环绕 |
| SyncDreamer | 16×256²；固定目标仰角 30°，每 22.5°一张，透视 | 低清 30°联合环绕对照 | 隔一取一有八方位，但原生细节低；独立权重许可与包装需再核 |
| SV3D_p | 21×576²；可传 elevation／azimuth 列表 | 有数值相机条件的联合环绕 | 未核实正交支持；原生 ComfyUI 默认环绕不恰含整套 45°方向 |
| Stable Virtual Camera／SEVA | 576P；输入多视图＋目标相机／轨迹 | 一般场景新视角研究 | 不是现成 sprite 输出器；输出亦受 NC 条款；常见包装有废弃 WIP |
| TRELLIS／TRELLIS.2／Hunyuan3D | 图生 mesh／空间表示，再由 renderer 出图 | 任意相机、多部件资产长期流程 | 细杆、履带、未见面可能补错；须修模，输出通常不自动可动 |

一手入口：[Qwen fal 模型卡](https://huggingface.co/fal/Qwen-Image-Edit-2511-Multiple-Angles-LoRA)、[MV-Adapter](https://github.com/huanngzh/MV-Adapter)、[Zero123++ 相机表](https://github.com/SUDO-AI-3D/zero123plus#camera-parameters)、[Era3D 论文 §3.1](https://arxiv.org/html/2405.11616v3#S3.SS1)、[Wonder3D FAQ](https://github.com/xxlong0/Wonder3D#common-questions)、[SyncDreamer 源码](https://github.com/liuyuan-pal/SyncDreamer/blob/main/ldm/models/diffusion/sync_dreamer.py)、[SV3D 官方采样脚本](https://github.com/Stability-AI/generative-models/blob/main/scripts/sampling/simple_video_sample.py)、[SEVA](https://github.com/Stability-AI/stable-virtual-camera)。

## 4. 最贴近当前目标：Qwen 多角度工作流

### 4.1 模型卡确实支持什么

基础模型是 **Qwen/Qwen-Image-Edit-2511**。fal 作者称 LoRA 使用 3000+ Gaussian Splatting render 训练，96 个位置＝4 仰角×8 方位×3 景别。基础模型和该 LoRA 卡均标 Apache-2.0。

固定词串格式：

```text
<sks> [azimuth] [elevation] [distance]
<sks> back-left quarter view elevated shot medium shot
```

其中 `elevated shot` 对应作者 +30°档，`high-angle shot` 是 +60°，`low-angle shot` 是 −30°仰拍。推荐强度 0.8–1.0，作者建议从 0.9 开始。`wide shot` 是景别，不是正交投影开关。

模型卡把 front／eye-level／medium 列为参考姿态，但没有任意输入图外参标定算法。我们已有前左斜视母图能否稳定按**车辆自身前后**换面，仍需实际检验，不能把标签解释为相对该母图精确旋转了多少。

来源：[LoRA 卡](https://huggingface.co/fal/Qwen-Image-Edit-2511-Multiple-Angles-LoRA)、[基础模型卡](https://huggingface.co/Qwen/Qwen-Image-Edit-2511)。

### 4.2 已核验真实 JSON，不只是一张教程截图

- [fal 原配工作流 JSON](https://huggingface.co/fal/Qwen-Image-Edit-2511-Multiple-Angles-LoRA/resolve/main/comfyui-workflow-multiple-angles.json)：本次快照有 19 个顶层节点。LoadImage→图像缩放→Qwen 编辑编码；加载 Qwen 2511、角度 LoRA 和 Lightning 4-step LoRA；4 steps／CFG 1／Euler／simple→VAE decode→保存。
- [Comfy 官方相机模板 JSON](https://raw.githubusercontent.com/Comfy-Org/workflow_templates/main/templates/template_qwen_multiangle.app.json)：原生 CameraAngle＋Qwen 编辑子图；含 int8 模型与 turbo 切换。它是更便利的 UI 入口，不是更强的几何约束。
- [原生 CameraAngle 源码](https://github.com/comfyanonymous/ComfyUI/blob/master/comfy_extras/nodes_camera_angle.py)：连续滑块方位按 45°分桶，仰角以 −15／15／45°为界分四桶。例如 20°和 40°输出完全相同的 `elevated shot`。
- 官方模板的 `camera_info` 输出未接入 Qwen，只有 STRING 接入。因此 preview 的 perspective 相机矩阵不是模型条件。

两个具体复用注意项：

1. 官方 CameraAngle 输出没有 `<sks>`，与 fal 卡“trigger essential”的推荐格式有差异。尚未实测影响；复用时显式前置 trigger 可控制这个变量。
2. fal 原配 JSON 的角度 LoRA 节点选中名称正确，但 `properties.models` 的下载 URL 误复用了 Lightning。应从角度模型卡核对实际权重，不盲从该下载元数据。共享节点名称带 FluxKontext 不代表基础模型是 Flux。

### 4.3 坐标映射是实际接入时的坑

我们的 FLU 是 +Y 向车辆左侧，正方位从车前转向车左；fal 图示从 front 转向 right 为正。规范前向已对齐时，名义映射为 `fal_angle = (-FLU_angle) mod 360`，仍以可见面复核，不把它当模型相机标定。

| 项目 FLU 方位 | 目标可见方向 | fal 方位标签 | 文本 |
| --- | --- | --- | --- |
| 0° | 正前 | 0° | front view |
| 45° | 前左 | 315° | front-left quarter view |
| 90° | 正左 | 270° | left side view |
| 135° | 后左 | 225° | back-left quarter view |
| 180° | 正后 | 180° | back view |
| 225° | 后右 | 135° | back-right quarter view |
| 270° | 正右 | 90° | right side view |
| 315° | 前右 | 45° | front-right quarter view |

每条再接 `elevated shot medium shot`。直接把本项目 135°填到 fal UI，会选成后右。

## 5. 联合多视图：哪里真正不同，哪里仍有预设

### 5.1 MV-Adapter：值得研究，但默认不是我们的八方向相机

它把 SDXL 等二维模型扩展为联合多视图生成器，支持图像条件、风格 LoRA，以及 mesh 的 position／normal 几何引导。相机通过正交射线特征进入网络，不只是一句镜头文本。

[官方 ComfyUI 仓库](https://github.com/huanngzh/ComfyUI-MVAdapter)实际提供：

- [图像→多视图 JSON](https://github.com/huanngzh/ComfyUI-MVAdapter/blob/main/workflows/i2mv_sdxl_diffusers.json)
- [LoRA 版本](https://github.com/huanngzh/ComfyUI-MVAdapter/blob/main/workflows/i2mv_sdxl_ldm_lora.json)
- [视图选择版本](https://github.com/huanngzh/ComfyUI-MVAdapter/blob/main/workflows/i2mv_sdxl_ldm_view_selector.json)

源码核验结果：默认方位 `[0,45,90,180,270,315]`，elevation 全为 0；ViewSelector 也只列这六项。beta 权重粗测支持 2／3／4／6 视图。官方 image＋geometry 脚本则采用前后左右＋上下六视图。

因此改成八方位／30°需要适配并验证，不是把一个 UI 数字改成 8 就完成；模型表的 Image-to-Arbitrary-Views 一行没有给出独立权重下载。来源：[i2mv 脚本](https://github.com/huanngzh/MV-Adapter/blob/main/scripts/inference_i2mv_sdxl.py)、[Comfy 相机特征](https://github.com/huanngzh/ComfyUI-MVAdapter/blob/main/utils.py)、[ig2mv 脚本](https://github.com/huanngzh/MV-Adapter/blob/main/scripts/inference_ig2mv_sdxl.py)。

### 5.2 SyncDreamer：旧项目中一个贴近 30°环绕的对照

它不是四视图或六视图，而是 16 个固定视图、256²。源码目标 elevation 固定 30°；训练相机每 22.5°一张、35mm 透视。隔一张取一张，名义上得到八个相隔 45°的视图，但还要对齐车辆前向和视图索引。

CLI 的 `--elevation` 主要描述**输入图**仰角，不能理解为自由更改输出相机。它适合低清联合一致性对照，不宜凭超分把原生细节能力写成 1024／2048。本轮未核实独立权重许可或可用 ComfyUI JSON。来源：[README](https://github.com/liuyuan-pal/SyncDreamer)、[模型](https://github.com/liuyuan-pal/SyncDreamer/blob/main/ldm/models/diffusion/sync_dreamer.py)、[训练相机](https://github.com/liuyuan-pal/SyncDreamer/blob/main/blender_script.py)。

### 5.3 SV3D_p：相机条件可用，默认抽帧有陷阱

官方 `sv3d_p` 固定 21 帧，可传单值 elevation=30 或 21 项 elevation／azimuth。`sv3d_u` 没有这套相机条件，不能混称。

ComfyUI 核心已有 SV3D_Conditioning；默认 21 帧，源码相邻方位是 `360/(21-1)=18°`。直接从默认序列抽 8 张，不会恰好得到一整套 45°间隔。官方脚本的默认方位列表生成方式也不同，应保存实际列表而非只存“21 帧”。

若要指定八目标方向，可设计包含这些角的 21 相机路径并保留输出映射；官方脚本还会把末视图作相对方位基准，并在解码后把末帧替换为输入。这个末帧不是独立生成的一致性成绩。改变为 9 帧虽在 UI 参数范围内，也不等于已验证训练 21 帧模型的最佳用法。

来源：[官方采样脚本](https://github.com/Stability-AI/generative-models/blob/main/scripts/sampling/simple_video_sample.py)、[ComfyUI 核心节点](https://github.com/comfyanonymous/ComfyUI/blob/master/comfy_extras/nodes_stable3d.py)。

### 5.4 其他固定视图与空间重建工作流

[ComfyUI-3D-Pack](https://github.com/MrForExample/ComfyUI-3D-Pack)有真实工作流集合：Zero123++→InstantMesh、Era3D→InstantMesh、Wonder3D→Gaussian／mesh、Unique3D、Hunyuan3D 等。可在多视图 IMAGE 输出处取图，未必执行后续重建。

但 [Zero123Plus→InstantMesh JSON](https://github.com/MrForExample/ComfyUI-3D-Pack/blob/main/example_workflows/Zero123Plus_to_InstantMesh.json)会将 v1.2 的 state dict 替换为 InstantMesh 配套 diffusion 权重，不是纯原版 Zero123++基线。应逐节点检查真实模型，不能只看工作流文件名。

[SEVA](https://github.com/Stability-AI/stable-virtual-camera)更自由地接收目标相机与轨迹，适合一般 NVS 研究；本轮未核实其正交相机模式。一个名字很像即用方案的[社区包装](https://github.com/Pablerdo/ComfyUI-StableVirtualCameraWrapper/issues/1#issuecomment-2874817664)被作者说明为已放下的 hackathon WIP，不列入优先部署清单。

## 6. 空间中间资产：不追求完整游戏模型，也能只为二维服务

基本流程：

```text
母图／经审定多视图
    → 图生 mesh 或人工低模初稿
    → 修正轮廓、细杆、部件连接、车辆朝向
    → 统一纹理／固定灯光
    → 正交相机固定 elevation=30°、八方位或十六方位
    → 颜色＋alpha＋depth／normal／部件mask
    → 统一像素尺度、地面pivot与sprite打包
```

可核实的现成前段：

- [TRELLIS](https://github.com/microsoft/TRELLIS)：输出 mesh／Gaussian／radiance field；官方有多图条件，但声明该免训练组合算法未必对所有图最佳。官方 Linux、NVIDIA 至少 16GB，代码／模型主许可 MIT，子模块另查。
- [TRELLIS.2](https://github.com/microsoft/TRELLIS.2)：单图到带 PBR 的 mesh，MIT；官方 Linux、至少 24GB。模型卡承认小孔洞和风格变化。其 512³／1024³／1536³是空间分辨率，不是每张 sprite 像素；H100 的约 3／17／60 秒不代表本机性能。
- [Hunyuan3D-2.1](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1)：shape→PBR paint 两段；官方列 shape 10GB、paint 21GB、合用 29GB。有 [Windows ComfyUI 包装与示例](https://github.com/visualbruno/ComfyUI-Hunyuan3d-2-1/tree/main/example_workflows)，但纹理阶段含 C++／CUDA 扩展，受 Python／Torch／CUDA 版本约束。
- [PartCrafter](https://github.com/wgsxm/PartCrafter)：单图生成多个独立部件 mesh，是拆件方向的相关研究；**分件不是关节绑定**，没有保证炮塔轴心、炮管俯仰轴或自动材质生产就绪。

优势是同一 geometry 被反复观察，不是每角重画。错误也会一致地保留：若前段把车尾、履带或炮口补错，八方向会一致地错，仍需检验。

对可动炮塔／炮管，长远应在中间资产中设置独立部件和正确轴心。纯二维若枚举车体 N 方向×炮塔 M 方向×炮管 K 俯仰，组合数迅速增加；整车生成图抠掉炮塔也不会自动恢复车顶被遮挡区域。是否采用分层运行时资产仍是后续设计，不在本调研中冻结。

“简模→深度／法线／边缘→图像美化”是另一条折中：用空间代理提供投影，再由现有编辑模型或 ControlNet／MV-Adapter 增添风格。网络仍可能偏离代理；若要求最稳定轮廓，可优先把生成用于贴图，再在同一 mesh 上渲染，而不是逐视图重绘。

## 7. 显存、成本与许可：应如何读社区数字

### 7.1 已核实的资源口径（技术背景，非本机部署建议）

| 路线 | 一手资料可引用数字 | 边界 |
| --- | --- | --- |
| Qwen angles | 未找到该工作流峰值 VRAM 基准；官方模板列模型文件大小 | 文件体积不是峰值显存；量化、offload、分辨率和 batch 都影响实际资源 |
| MV-Adapter SDXL | 官方包装约 13–14GB | 默认多视图配置；不外推为八视图30°实测 |
| Zero123++ | 官方 v1.1 示例约 5GB，带 depth ControlNet 示例约 5.7GB | 不包含所有社区后续重建节点 |
| Era3D | ComfyUI-3D-Pack 声称至少 16GB | 是包装方说明；论文多视图 13秒段落未绑定明确推理 GPU，未作硬件对比 |
| SyncDreamer | 官方 sample_num=1、batch_view_num=4 称低于10GB，但更慢 | 低分辨率且分批去噪，不代表高分辨率配置 |
| Hunyuan3D-2.1 | shape 10GB／paint 21GB／合用29GB | 版本特定，不能套到 2.0／mini／所有 offload 包装 |
| TRELLIS.2 | 官方至少24GB，Linux | 不承诺 Windows 即装即用或本机速度 |

本轮未运行模型，不给每资产人民币成本或成功率。更有意义的后续成本指标是 **每套可用八方向的费用＋人工作业时间＋失败重做次数**，不是单张耗时。

### 7.2 许可不能只看节点代码

下表是来源声明摘要，不把权重标签当整条商业管线的统一许可；上线前固定具体版本再复核。

| 路线 | 已核验声明／需要保留的差异 |
| --- | --- |
| Qwen2511＋fal angles | base 和 LoRA 卡均 Apache-2.0；若添加 Lightning、抠图模型等，还要核对这些附加组件 |
| MV-Adapter | 仓库与权重卡 Apache-2.0；SDXL／个性化底模、LoRA、抠图器分别核对 |
| Zero123++ | 代码 Apache-2.0，权重 CC-BY-NC4；README称输出可自由使用，但模型进入商业产品流水线受限 |
| Era3D | GitHub README称 AGPL-3.0并覆盖预训练模型；官方 HF 卡标 Apache-2.0，存在待澄清冲突 |
| Wonder3D | 代码 MIT，官方权重卡 AGPL-3.0；不合并写成“MIT模型” |
| Stable Zero123 | 普通版 NC；Zero123C 是不同许可版本，不凭相近名称替代核查 |
| SV3D | generative-models代码 MIT，SV3D权重原文为 NC Community、生产用途另行许可；不套用其他产品的营收门槛 |
| SEVA | 仓库许可含 model／software／documentation 的 NC；官方 README明确输出同样 NC，输出所有权归用户不等于放开商业用途 |
| TRELLIS／TRELLIS.2 | 模型和主体代码 MIT，依赖与 renderer 子模块另有条款 |
| Hunyuan3D-2.1 | Tencent Community 自定义条款；含地域、规模、分发和用途条件，不写成 Apache／MIT |
| FLUX.2 angles | LoRA 卡标 OpenRAIL-M；base FLUX.2-dev另受 BFL NC许可；输出商业用途条款与模型生产部署许可分开 |

关键原文：[Era HF](https://huggingface.co/pengHTYX/MacLab-Era3D-512-6view/blob/main/README.md)、[Era GitHub](https://github.com/pengHTYX/Era3D#license)、[Wonder HF](https://huggingface.co/flamehaze1115/wonder3d-v1.0/blob/main/README.md)、[SV3D 权重许可](https://github.com/Stability-AI/generative-models/blob/main/model_licenses/LICENSE-SV3D)、[SEVA README](https://github.com/Stability-AI/stable-virtual-camera#question-qa)、[Hunyuan3D-2.1 许可](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1/blob/main/LICENSE)、[BFL dev 许可](https://github.com/black-forest-labs/flux2/blob/main/model_licenses/LICENSE-FLUX-DEV)。

FLUX.2 角度卡另有资料质量问题：文字写“8方位×9仰角×3景别＝72”，算术应为216，且没有给仰角词到数字的完整映射。因此保留为备选，不承诺它恰好覆盖所需30°。[原卡](https://huggingface.co/lovis93/Flux-2-Multi-Angles-LoRA-v2)。

## 8. 如何把社区经验用到当前 2.5 路线

以下是建议流程，不是本轮新增实验结果；也不要求安装 ComfyUI 后才能做。

### A. 星形生成，避免连续八次旋转积累漂移

```text
                    → 前
                    → 前左
同一母图／审定锚点组 → 左
                    → 后左
                    → 后 ……
```

每个方向回到同一身份来源，固定部件状态、背景、光线、画布与完整占框；不要默认用“上一张→下一张”绕完一圈。串行路线可作补盲备选，但要标注谱系，最终仍与最初母图检查回环。

先生成前／侧／后等少数锚点，**人工先统一未见车尾与附件设计**，再补斜角。若母图与锚点冲突，先修冲突，不把两张互相矛盾的图同时塞给后续生成器期待自动统一。

### B. 网格／contact sheet 是审阅载体，不是相机保障

同一画布生成多格视图能共享更多上下文，是值得尝试的通用编辑模式，但不像专用 joint-view 模型那样自动获得固定相机训练。总像素分给多个格子后，每视图有效分辨率下降，也可能格间串物／重复视角。

因此可先用于**整套设计与一致性审阅**，再用审定格子＋母图生成单张高分辨率候选；单张精修可能再次漂移，要重新整套检查。本轮没有证据认定“九宫格优于独立生成”。

### C. 所有路线都需要相同的资产整理

- alpha预处理检查炮管、天线和轮组；记录模型是否按非零alpha裁框，避免隐藏背景／低alpha噪点改变主体占框。派生图与源图分开。
- 多方向使用同一物理尺度，地面接触点／车体pivot对齐，不逐图按外接框填满同尺寸；炮管伸向不同方向会改变外接框。
- 固定世界光源或明确约定烘焙光照；环绕视频中“灯跟相机转”可能不适合游戏光照。
- 保存语义方向、名义角度、实际可估误差、来源、seed／任务ID、后处理历史和拒收原因。
- 用整套转盘／方向切换预览检查体积跳变、迷彩闪烁、零件增减与首尾回环，而不只挑八张各自好看的图。

## 9. 建议的下一阶段评估合同（尚未执行）

不重新把所有路线都押在旧的 ±3°门槛上；先按实际目标显示尺寸定义可接受误差与身份规则。

1. **先比工作流，再比模型**：以现有2.5为对照；同母图星形、审定锚点组、joint-view候选或mesh-render，各自明确流程和人工介入。
2. **冻结一个八方向合同**：车辆前向、坐标手性、仰角、正交／近正交要求、炮塔／炮管状态、光源、像素尺度及pivot。
3. **先四向门槛再扩到八向**：若背面身份已经漂移，不立即扩大方向数；以完整视图集为统计单位，逐图通过率只作辅助。
4. **允许误差但分开记账**：角度偏差、零件身份、风格、透明边缘、目标尺寸可读性、人工作业分钟分别记录。
5. **适配测量退化**：正前／正侧视图的轴投影可能退化，旧后左双斜率估计不自动适用于所有方位；缺足够基准就用适当证据，不强套相机拟合。
6. **一次性生成预算与失败规则先定**：固定候选数量、不只统计挑出的最好图，人工修正时间也算成本；4-step／量化版本与完整版分别标识。

质检沿用 [P3D-QC/0.1](pseudo-3d-quality-control.md) 的证据与原图／后处理分离原则；这不表示当前测量脚本已覆盖完整多方向序列。

**执行优先级以后续[当前模型的可复用工作流](current-model-multiview-workflows.md)为准：保留现有API，比较母图批处理、设定板和锚点补角度流程。**不要求本机模型部署或更换供应商，也不把任意单一项目的宣传一致性当作车辆零件一致性的实测。
