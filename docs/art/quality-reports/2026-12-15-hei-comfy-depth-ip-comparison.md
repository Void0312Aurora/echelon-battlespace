# HEI现有ComfyUI：Depth／Depth＋IP／仅IP二维对照

> [美术研究总索引](<../README.md>) · [文档与证据约定](<../../../CONTRIBUTING.md>)

**日期：2026-12-15，Asia/Shanghai；R2，用户复核后更正结论。用户明确要求停止当前ASR释放显存，使用现有模型执行对照。**

> **结论更正：本轮针对用户目标判定为失败。** 用户需要保留母图车辆身份、形体与细节的多方向图片，不是接近指定斜率的任意坦克。12张中没有一张同时满足母图细节保持、正确方向和结构完整。R1及回复中的“路线验证有效／二维控制链实际可用”将组件执行成功混同为任务有效，现撤回；原始图、参数和测量数据不改，数值仅保留为失败诊断，不构成路线推荐依据。

## 1. 结论

- **任务执行完成：**核验并正常终止两个ASR服务进程；使用既有ComfyUI与四个既有权重文件，完成2方向×2seed×3条件的**12张原始PNG**，无生成失败，无替换／挑图。
- **图像任务失败：**带Depth的8张主要复现了粗体块，而不是保留母图M1A2。观瞄、机枪、炮塔装甲、储物架和履带等身份细节丢失；配色接近不等于还原车辆。所有结果为不透明灰底，也未达到请求的白底或透明sprite。
- **仅能确认组件产生影响：**Depth改变了方向与轮廓，若干直边斜率接近目标；这不证明输出满足用户需求，也不挽救母图身份保持失败。
- **仅IP不负责相机：**4张中两张出现显著多炮管，315°两张仍朝左而非目标朝右；另一张045°虽是单炮管，却有裁边。它有更多细节，但不能作为结构／相机已稳定的证据。
- **本轮不宣称B优于A或八向已解决。**主测量24组仅18组合格支持，8张A/B里只有3张能计算完整三组D3；其余缺项保持NOT_EVALUATED。身份与结构已经失败，不应把继续测角、扩图或小调权重包装成接近交付。

## 2. 一眼比较

列：A仅Depth／B相同Depth＋IP0.35／C仅IP0.35。行：045seed1、045seed2、315seed1、315seed2。缩略图仅供比较，不用于取线。

![全部12张，A/B/C三列](<../../../artifacts/hei-comfy-depth-ip-study-20261215/comparison.png>)

[仅第一行代表对照](<../../../artifacts/hei-comfy-depth-ip-study-20261215/comparison-representative.png>)方便快速查看；评分始终使用原始1024图，不用接触表。

## 3. ASR与服务生命周期

身份复核：进程cwd、uvicorn模块、PID启动tick与GPU占用同时确认。PID34950是Qwen3-ASR GPU进程，约4902MiB；PID34941是同ASR工作目录中的另一服务进程。两者仅发送SIGTERM，均在等待内退出，未用SIGKILL。

| 阶段 | 显存 |
|---|---|
|停止ASR前|used5548MiB，free18575MiB|
|停止ASR后|used641MiB，free23482MiB|
|全部测试结束并关闭本次ComfyUI后|used641MiB，free23482MiB|

保留桌面串流sunshine等无关进程。ASR按用户要求保持停止，未擅自恢复。

ComfyUI使用原启动脚本与原Conda环境，仅监听127.0.0.1:8188；启用核心节点＋IPAdapter自定义节点，其他自定义节点跳过；设置HuggingFace／Transformers离线，未下载新权重。独立远端目录以下用环境占位表示，原路径仅保留在本地证据中：

```text
WORKSHOP_ROOT/_scratch/battlespace-comfy-depth-ip-20261215
```

接口实际验收通过system_stats、object_info；Depth、IP、CLIPVision、采样与保存节点均已注册。首次B图实际同时加载并执行两条条件分支，此图保留为12格中的B045-1，后续resume跳过，不是挑图或额外调参。

测试结束、队列为空且原图取回后，先请求卸载模型，再正常终止**本次**ComfyUI进程PID550380。托管SSH服务任务随后exit1是主动终止后的结果，不是推理失败。原先ComfyUI没有运行，结束后仍保持未运行，避免后台占显存。

**启动副作用与恢复：**ComfyUI0.34首次使用独立user目录时自动将旧user/comfyui.db改名为.bak并复制进实验user。发现后已从备份将原路径恢复为逐字节相同的副本，SHA256为`c920305202e608962a819fddce5bb493d99d064aa9727d978ef34ee91422119b`，备份保留；没有更改旧数据库内容。详见[最终生命周期证据](<../../../artifacts/hei-comfy-depth-ip-study-20261215/evidence/final-lifecycle.json>)和[ASR释放记录](<../../../artifacts/hei-comfy-depth-ip-study-20261215/asr-release.json>)。

## 4. 冻结输入与生成条件

### 输入

- 母图为既有沙漠色M1A2参考，原图SHA256 `9118e1039bd90b7fd5f9880a42f8ce228189ab383f5b413480e93375ccbebc68`；完整画布等比缩放，合成中灰底，letterbox到1024，保留炮口和天线。
- 目标45°与315°，仰角30°、滚转0、正交、方形像素；固定同一画布、尺度与pivot。
- Depth来自本地Pillow／NumPy解析z-buffer，不走单目估计器；近亮远暗、背景0，全方向固定归一化。**只输出控制PNG，没有创建／导出3D资产。**
- 几何是简化解析体块，含7路轮／侧、另有端轮、炮塔、炮管、天线。它不是母图精确几何；粗炮塔、履带和附件会作为强控制偏差传给输出。
- 最小边距80px，两方向共同fit，没有逐图拉伸／裁剪。

[输入清单与哈希](<../../../artifacts/hei-comfy-depth-ip-study-20261215/input-manifest.json>)、[母图实际输入](<../../../artifacts/hei-comfy-depth-ip-study-20261215/inputs/reference-1024.png>)、[045深度输入](<../../../artifacts/hei-comfy-depth-ip-study-20261215/inputs/depth-V045.png>)、[315深度输入](<../../../artifacts/hei-comfy-depth-ip-study-20261215/inputs/depth-V315.png>)、[远端接收哈希核验](<../../../artifacts/hei-comfy-depth-ip-study-20261215/evidence/upload-verification.json>)。

### 权重与参数

| 项目 | 固定设置 |
|---|---|
|Checkpoint|Animagine XL4，既有，约6.94GB；偏插画底座|
|空间条件|既有SDXL Depth mid，strength1.0，start0/end1|
|参考外观|既有IPAdapter Plus SDXL ViT-H，weight0.35，linear，V only，start0/end1|
|图像编码器|既有clip_vision_h，FP16 ViT-H|
|输出|1024×1024，batch1，原生PNG RGB|
|采样|DPM++2M／Karras，30steps，CFG6，denoise1|
|seed|20261215、20261216；同方向A/B/C配对|
|附加处理|无LoRA、refiner、Tile、超分、抠图、旋转、warp或生成后像素修正|

A断开IP，B同时使用Depth与IP，C断开Depth；每张的实际执行图保存在PNG metadata、Comfy history与单独API图。提示词要求沙色、单炮管、7轮、完整车体、白底与目标可见面；实际灰底记为偏离，不事后改成白底再评分。

实际权重整文件SHA256、完整提示词和执行图分别见[权重身份](<../../../artifacts/hei-comfy-depth-ip-study-20261215/evidence/model-files.json>)、[冻结生成合同](<../../../artifacts/hei-comfy-depth-ip-study-20261215/evidence/frozen-contract.json>)、[运行汇总](<../../../artifacts/hei-comfy-depth-ip-study-20261215/evidence/run-summary.json>)、[原图清单](<../../../artifacts/hei-comfy-depth-ip-study-20261215/output-manifest.json>)。原始文件经PIL和magic校验确为PNG；图像查看工具可能以JPEG预览传输，那不是磁盘文件编码。

## 5. 投影测量：原口径、保留缺失

沿用[P3D-QC/0.1](<../pseudo-3d-quality-control.md>)及已审计检测函数：LSD_REFINE_STD，原像素最短55、观察走廊半宽5、相对观察线方向6°、端点pad15、完整中心及±1px alpha≥200、区间novelty去重双角均值。RGB原图alpha等效255，alpha门不分割背景／阴影。

另一个assistant先逐张看8张A/B原图，冻结物理边缘与原图哈希后才计算目标残差；知道相机／条件，不声称盲评或人工评审。

- X1：可见近侧车体上缘，车顶／垂直侧面的交界。
- XH：同侧下方直线trim，原审阅名X2；机械映射到旧D3角色XH，坐标未动。与X1相关，不是独立holdout。
- Y1：车首平面下缘横贯车宽的可见连续段，排除灯／拖钩／圆角。

目标045 X=-26.565°、Y=+26.565°；315反号。表中为**有符号目标误差**；“—”表示冻结走廊内未找到满足原门槛的支持，不是零误差。没有看分数后移动走廊、改55px或替换一条更接近目标的线。

| 样本 | X1误差° | XH误差° | Y1误差° | 完整D3° |
|---|---:|---:|---:|---:|
|[A045-1](<../../../artifacts/hei-comfy-depth-ip-study-20261215/output/A_depth/V045-s20261215_00001_.png>)|-0.410|-0.725|—|—|
|[B045-1](<../../../artifacts/hei-comfy-depth-ip-study-20261215/output/B_depth_ip/V045-s20261215_00001_.png>)|-0.476|+0.065|+0.558|0.558|
|[A045-2](<../../../artifacts/hei-comfy-depth-ip-study-20261215/output/A_depth/V045-s20261216_00001_.png>)|+0.454|+0.068|—|—|
|[B045-2](<../../../artifacts/hei-comfy-depth-ip-study-20261215/output/B_depth_ip/V045-s20261216_00001_.png>)|+0.841|-0.059|—|—|
|[A315-1](<../../../artifacts/hei-comfy-depth-ip-study-20261215/output/A_depth/V315-s20261215_00001_.png>)|+0.168|-0.167|+0.227|0.227|
|[B315-1](<../../../artifacts/hei-comfy-depth-ip-study-20261215/output/B_depth_ip/V315-s20261215_00001_.png>)|-0.084|+0.059|-1.375|1.375|
|[A315-2](<../../../artifacts/hei-comfy-depth-ip-study-20261215/output/A_depth/V315-s20261216_00001_.png>)|-0.740|-0.657|—|—|
|[B315-2](<../../../artifacts/hei-comfy-depth-ip-study-20261215/output/B_depth_ip/V315-s20261216_00001_.png>)|—|-0.137|—|—|

- A的X角色8/8有支持，最大绝对误差0.740°；B的X角色7/8有支持，最大0.841°。
- Y角色仅A1/4、B2/4有严格支持，六个缺失组主要来自光滑弱边／碎片化或观察走廊与实际边缘局部偏移；本轮不以主观“看起来接近”补值。
- 只有B045-1、A315-1、B315-1的三角色齐全，D3分别0.558°、0.227°、1.375°，数值初筛≤3°。其余A/B不算完整角度通过。
- 18个有效组的参数扰动方向变化最大约1.215°；部分70px／3px等变体缺失，62.6px等短支持端点敏感度仍高。这些不是浮点精度的“真实相机测准”。
- 本次没有足够独立XY holdout、刚性Z滚转验证和最终尺寸集成；即便某图数值SCREEN_PASS，也不是完整P3D-QC通过。
- 不与历史1254／1536px、不同模型／不同控制图的10°级数据构成受控降幅；不把相关边数当独立样本n。

[冻结物理审阅](<../../../artifacts/hei-comfy-depth-ip-study-20261215/analysis/frozen-physical-corridors.json>)、[完整测量审计](<../../../artifacts/hei-comfy-depth-ip-study-20261215/analysis/scores-v1/measurements.json>)、[简表CSV](<../../../artifacts/hei-comfy-depth-ip-study-20261215/analysis/measurement-summary.csv>)、[B045观察边叠图](<../../../artifacts/hei-comfy-depth-ip-study-20261215/analysis/physical-overlays/B045-1.png>)、[B315观察边叠图](<../../../artifacts/hei-comfy-depth-ip-study-20261215/analysis/physical-overlays/B315-1.png>)。

## 6. 结构／外观独立结论

| 条件 | 观察 | 结论 |
|---|---|---|
|A仅Depth，4张|正确目标方向、稳定车体大轮廓，但方盒炮塔和简单轮组明显继承控制图；缺母图精细装备|可控空间草稿，不是身份保持成功|
|B Depth＋IP，4张|继续保持控制图方向；沙色／线条／质感更接近参考方向，但仍是简化车体；局部黑斑／类文字／蓝色描边与阴影存在|有外观变化，不等于恢复M1A2；没有证据宣布优于A|
|C仅IP，4张|045seed1双炮管；315seed1三炮管且错误朝左；315seed2仍朝左并有裁边；045seed2单炮管但后部裁边|未得到稳定空间／身份；4张均无同口径已冻结三角色角度分数|

所有原图为RGB灰底。没有透明结果，没有做抠图后测量；真实目标尺寸、轮数逐实例辨认、炮塔与车体分层／pivot等仍待资产阶段检查。模型身份细节不足是独立于角度的失败项。

## 7. 运行成本

| 条件 | 张数 | 服务端执行时间中位数 | 2s采样全GPU used峰值 |
|---|---:|---:|---:|
|A|4|10.401s|10960MiB|
|B|4|17.768s|10800MiB|
|C|4|10.489s|12432MiB|

首张B包含额外加载约23.99s服务端时间；墙钟脚本按3s轮询，会量化到约12／18／24s，不当作精确模型时长。服务端时间同样受模型缓存／执行次序影响。nvidia-smi为每2秒总设备采样，包含桌面占用、可能漏掉瞬时峰值；不是torch allocated／reserved，也不能据表声称B比A省显存。

## 8. 当前推荐

**撤回R1“仅调Depth/IP即可优先继续”的推荐。** 本轮只证明现存环境能执行这些节点，没有证明现存模型组合适合母图保真多视角任务。

实验设计存在以下局限，不能用小角度误差掩盖：

- 选择现存Animagine插画底座只是为了复用库存，缺少其适合车辆保真编辑的先验或基线证据；权重已经存在不代表适合任务。
- 本轮从空latent做denoise1重生成，母图仅通过IP-Adapter图像特征接入；这不是像素／局部结构保真的母图编辑，IP低权重也不是细节复制约束。
- strength1的粗深度和弱参考权重构成明显偏向粗体块的组合。低保真形状不是后处理小瑕疵，而是母图身份保持的核心失败。
- 单独降低Depth、提高IP是否能同时保留细节与投影尚无证据，不能据本轮承诺这一调参方向即可解决。

若后续另开试验，先建立**母图身份与细节保持基线**：同视角或极小变化仍应保留可辨认的炮塔装甲、观瞄、机枪、储物架、炮管和轮组关系；基线失败即停止扩多方向和精确测角。通过这一门项后，才联合验收目标方向、投影与背景，不以任一单项成功替代整体目标。该基线尚未执行，本轮不新增推理或部署。

**最终状态：12张执行成功，目标合格图0张；本组合／设置下母图保真多方向任务失败。** 此结论不外推为所有本地模型或二维方法都失败。此前已发布证据ZIP是R1执行快照；其中旧解释以本R2报告为准，原始证据保留不改。
