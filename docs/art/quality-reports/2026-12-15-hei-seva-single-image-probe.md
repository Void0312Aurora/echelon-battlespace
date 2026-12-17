# HEI SEVA v1.1：隔离环境与原始车辆母图首测

> [美术研究总索引](<../README.md>) · [文档与证据约定](<../../../CONTRIBUTING.md>)

> **归档状态（2026-12-17）：**历史首测。后续[官方标定对照与车辆几何重审](<2026-12-15-seva-calibrated-controls-geometry-audit.md>)是当前SEVA解释锚；本文的相对角度标签和旧FOV假设不升级为有效车辆标定。

## 结论

**环境、辅助权重与两轮有界测试均已完成；相对相机转向有可见响应，小幅转动的车辆大形保持较好，但大转向出现明确结构失真，尚未形成严格母图保形的多方向精灵方案。**

- 小幅窗口：相对输入相机−15°至＋15°，生成20张目标图；大形与主要装备类别可辨识，但车顶光学、武器站和附件细节仍有变化，未建立严格通过结论。
- 大幅窗口：相对输入相机−90°至＋90°，生成20张目标图；＋60°出现第三根长天线状杆件，＋90°车顶部件连接、尾篮、后车体及履带机械结构明显失真，整个大转向序列未通过同车结构验收。
- 两轮各1个seed、各一次联合采样。40张目标图是两个窗口内的相关视图，**不是40次独立重复实验**，不推算总体成功率。
- 所有角度标签是**输入给模型的相对相机条件**，不是经图像测量确认的实际车辆角度。输出不是已验证的正交、平视三视图或统一30°俯角精灵。
- 完整执行了原计划两次正式采样；无OOM，无正式生成重试，无追加CFG／seed搜索。官方两阶段轨迹采样未测试，本结论仅适用于本次单阶段核心采样设置。

## 1. 隔离环境与范围

通过实验SSH别名HEI执行。以下使用环境路径占位符；原路径仅保留在本地冻结证据中。

```text
SEVA_RUNTIME
├── venv/
├── stable-virtual-camera/
├── run_probe.py
└── runs/20261215-mother-camera-probe/
```

隔离方式为以ComfyUI的Python3.10创建`venv --system-site-packages`，只继承可用依赖，新增或降版本的包放入独立venv；不修改ComfyUI运行代码或启动服务。

| 组件 | 实际版本／来源 |
|---|---|
| Python | 3.10.0，独立venv |
| PyTorch | 2.9.1+cu128，复用ComfyUI原安装 |
| NumPy | 1.24.4，独立venv |
| OpenCV | 4.8.1.78，独立venv |
| Gradio | 5.17.0，仅满足核心模块导入，不启动GUI |
| Diffusers | 0.35.2，复用 |
| OpenCLIP | 3.3.0，复用 |
| SEVA源码 | `fe19948e9b7bea261ab2db780a59656131404a83`，官方工作树保持clean |

安装过程中旧pip和setuptools不支持editable构建，已仅在独立venv升级后解决。原环境复核仍为NumPy2.2.6、Pillow12.0.0、OpenCV4.13.0.90、Torch2.9.1。

证据：[隔离环境](<../../../artifacts/hei-seva-runtime-20261215/evidence/environment.json>)、[包版本快照](<../../../artifacts/hei-seva-runtime-20261215/evidence/requirements-observed.txt>)、[原环境检查](<../../../artifacts/hei-seva-runtime-20261215/evidence/base-environment-check.json>)。

## 2. 权重准备

主权重及辅助权重全部保留在HEI，未将数GB权重取回本地：

```text
SEVA_MODELS/modelv1.1.safetensors
SEVA_MODELS/aux/sd21-vae/
SEVA_MODELS/aux/clip-vit-h-14/open_clip_model.safetensors
```

| 权重 | 字节数 | SHA256 |
|---|---:|---|
| SEVA v1.1主权重 | 5,056,009,640 | `b45d13cb89fe652d607c31989e5f71c2f1217a4f0939301fb60f3b941d6636da` |
| SD2.1 VAE | 334,643,276 | `a1d993488569e928462932c8c38a0760b874d166399b14414135bd9c42df5815` |
| OpenCLIP ViT-H/14 | 3,944,517,836 | `0084e75319a50ad85ef45377bad5bc38f2f58824459eb690048d51c9f8863be5` |

均经hf-mirror入口下载并校验完整哈希。SEVA官方引用的`stabilityai/stable-diffusion-2-1-base`当前返回404，VAE改从`sd2-community/stable-diffusion-2-1-base@4e63672c03103b6c636b8fb4119ba982469b2955`保留副本取得；该来源替换已明确记录，未声称核验了已失效原仓库的字节一致性。已有ComfyUI的ViT-H仅视觉文件为Transformers格式，本次选择下载原版OpenCLIP，未作格式转换。

没有下载完整SD2.1、DUSt3R或其他重建模型。没有在命令行、日志或证据里存储访问令牌。

证据：[主权重独立校验](<../../../artifacts/hei-seva-download-20261215/verification.json>)、[辅助权重版本与哈希](<../../../artifacts/hei-seva-runtime-20261215/evidence/aux-manifest.json>)。

## 3. 输入、相机与采样条件

使用[原始母图](<../../../artifacts/hei-comfy-depth-ip-study-20261215/inputs/mother-original-untouched.png>)，SHA256为`9118e1039bd90b7fd5f9880a42f8ce228189ab383f5b413480e93375ccbebc68`，不使用此前结构漂移的三视图作为输入。

处理为RGBA合成白底、等比缩放、完整保留画幅、不裁切：576×576画布中放入518×345图像，左上角为(29,115)。此处理有利于完整保留炮口／天线，但意味着小部件的实际像素数有限。[处理后输入](<../../../artifacts/hei-seva-runtime-20261215/evidence/input-white-contained-576.png>)与[输入清单](<../../../artifacts/hei-seva-runtime-20261215/evidence/input-readiness.json>)均已保存。

| 参数 | 两轮共同设置 |
|---|---|
| 分辨率 | 576×576 |
| 视图槽 | 21＝1个输入条件槽＋20个目标槽 |
| 采样器 | 官方EulerEDMSampler，MultiviewCFG，cfg_min1.2 |
| 步数／CFG／seed | 50／4.0／23 |
| camera_scale | 2.0 |
| 相机内参 | 官方默认54°透视FOV |
| 相机外参 | 输入相机置单位矩阵；相对输入相机坐标的orbit |
| 归一化参考 | 两轮均使用相同完整360°相机集合，不按小轨迹跨度各自重新缩放 |
| 精度与显存 | FP32存储权重＋官方FP16 autocast，官方lowvram CPU卸载，VAE单张编解码 |
| 源码变更 | 官方源码未修改；独立驱动只替换本地权重构造入口并设置测试相机 |

输入相机置单位矩阵只是坐标基准，**不是输入照片平视或正对车头的证明**。相机绕输入坐标的轴转动，而不是经过标定的车辆竖直轴；原图相对地面俯角、绝对方位和真实焦距未知，因此环绕时相对车辆的俯角及图像中竖直方向可能变化。54°FOV、焦点深度与场景尺度也是实验假设，不是母图真实元数据。没有目标图真值，不报告新视角PSNR或角度误差。

每轮输入条件槽仅作为诊断输出，未计入20张新生成目标；其中另有一个**目标相机与源相机相同的独立生成槽**，用于零运动重建诊断，没有拿输入拷贝当生成成功。

## 4. 实际性能

| 测试 | 生成目标 | 采样含编解码 | 进程总时间 | 峰值已分配／保留显存 |
|---|---:|---:|---:|---:|
| 相对−15°～＋15° | 20 | 99.38秒 | 110.88秒 | 10.59／11.29GiB |
| 相对−90°～＋90° | 20 | 98.83秒 | 109.92秒 | 10.59／11.29GiB |

硬件为RTX3090 24GiB。两个进程均正常退出；GPU恢复为641MiB占用、23482MiB空闲，无残留probe进程，也未启动服务。[最终独立复核](<../../../artifacts/hei-seva-runtime-20261215/evidence/final-verification.json>)。

## 5. 图像结果与身份验收

### 小幅变化

![母参考、−15°、0°、＋15°相对相机对照](<../../../artifacts/hei-seva-runtime-20261215/small-representative.png>)

大形、沙色、单主炮、两套车顶武器类别、独立周视镜与尾篮均保持可辨识，转向可见且总体连续；但零运动目标也有光学孔、瞄具与细小附件的软化／变形，不作为精确保形通过。

[全部20张小幅目标对照](<../../../artifacts/hei-seva-runtime-20261215/results/small-r576-t21-s50-seed23/all-targets-contact.png>)、[小幅动态预览](<../../../artifacts/hei-seva-runtime-20261215/small-orbit-preview.gif>)。

### 大幅变化

![母参考与−90至＋90度相对相机代表图](<../../../artifacts/hei-seva-runtime-20261215/wide-representative.png>)

- ＋30°：大形仍可辨识，但车顶武器、光学与附件形状已有变化。
- ＋60°：出现第三根长天线状杆件；母图仅有两根。车顶小武器几何进一步变化。
- ＋90°：尾篮与炮塔后部变成拉伸的暗色块，车顶武器状部件连接断裂，后车体与履带／轮组结构失去机械连贯性。该错误不是普通遮挡。
- 负角度侧向／前向变化较完整，但未据此认定不可见部件已正确还原，也没有将某一角度“像正面”当作绝对正前验证。

[全部20张大幅目标对照](<../../../artifacts/hei-seva-runtime-20261215/results/wide-r576-t21-s50-seed23/all-targets-contact.png>)、[大幅动态预览](<../../../artifacts/hei-seva-runtime-20261215/wide-orbit-preview.gif>)。

## 6. 诊断数字的适用范围

独立生成的零相机变化目标相对处理后母图：小幅轮全画布PSNR30.44dB，固定源物体外接框PSNR27.23dB；大幅轮分别为30.34和27.13dB。

这些只是同视角重建诊断，背景占比很大；它们既不是新视角质量指标，也不是部件身份或相机准确度的通过依据。详见[数值清单](<../../../artifacts/hei-seva-runtime-20261215/results-summary.json>)。

## 7. 本轮边界与后续判断

1. **工程状态：可运行。** 环境、主权重、辅助权重与核心单图采样已打通，后续不必重装或重下。
2. **小幅用途：可作为转向草案候选，仍需细节检查。** 本次只有一个母图与一个seed，不把大形稳定扩展成普遍保真保证。
3. **完整多方向精灵：本设置尚未达标。** 大转向错误有直接图像证据；本轮没有测试官方两阶段轨迹细化、多参考约束或真实物体相机标定。
4. 下一次若继续，优先区分“官方两阶段是否减轻结构漂移”与“车辆绝对方向／俯角标定”两个问题，避免把假定轨迹直接标成标准三视图；本次不执行额外采样。

## 8. 对旧三视图报告的纠正

复查本次母图确认，原始较小的车顶机枪本来指向车尾。此前生图工具实验将其描述成“母图朝前、输出朝后”的判断错误，已修正[旧报告](<2026-12-15-image-tool-threeview-stability.md>)及对应机器记录。旧C组6负重轮与相机精度未验证的事实不受该纠正影响。本SEVA测试不沿用这条错误的失败依据。

## 9. 证据与复现入口

- [冻结计划](<../../../artifacts/hei-seva-runtime-20261215/PLAN.md>)、[运行驱动](<../../../artifacts/hei-seva-runtime-20261215/run_probe.py>)、[辅助权重下载校验脚本](<../../../artifacts/hei-seva-runtime-20261215/download_aux.py>)。
- [小幅运行记录](<../../../artifacts/hei-seva-runtime-20261215/results/small-r576-t21-s50-seed23/run.json>)、[大幅运行记录](<../../../artifacts/hei-seva-runtime-20261215/results/wide-r576-t21-s50-seed23/run.json>)。
- [小幅相机矩阵](<../../../artifacts/hei-seva-runtime-20261215/results/small-r576-t21-s50-seed23/cameras.json>)、[大幅相机矩阵](<../../../artifacts/hei-seva-runtime-20261215/results/wide-r576-t21-s50-seed23/cameras.json>)。
- [小幅完整日志](<../../../artifacts/hei-seva-runtime-20261215/evidence/small-run.log>)、[大幅完整日志](<../../../artifacts/hei-seva-runtime-20261215/evidence/wide-run.log>)。
- [人工视觉验收记录](<../../../artifacts/hei-seva-runtime-20261215/visual-review.json>)。原始PNG均在相应运行目录，带SHA256清单。

正式源码与运行环境留在HEI供后续明确请求复用；本地仅保存实验脚本、输入／输出图像及证据。未提交、未推送。
