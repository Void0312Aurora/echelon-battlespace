# 无本机模型部署的多角度资产工作流

> **归档状态（2026-12-17）：**历史云API资料快照；价格、账户可用性及画质未在本任务实测，不代表当前仍排除HEI或固定网格。当前结果见[研究索引](<README.md>)。

**核验日期：2026-12-14（Asia/Shanghai）。约束：生成模型全部通过云端 API／托管服务调用。**

**需求再次澄清：用户要复用当前自定义模型，而非更换云端供应商。执行建议以[当前模型的可复用工作流](current-model-multiview-workflows.md)为准；下列fal／Meshy内容仅作可选服务资料，不是接入工作流的前提。**

本机只负责编排、文件保存、图像质检和资产整理；常规三维渲染可另选本机轻量渲染或云端作业，不要求本机加载生成模型。前一份[模型路线调研](multiview-workflow-survey.md)中的显存／安装信息转为技术背景，不再作为本项目部署建议。

## 1. 结论：优先采用现成推理 API，而非先租卡安装模型

| 优先级 | 入口 | 实际可以做什么 | 主要限制 |
| --- | --- | --- | --- |
| 1 | 现有 2.5 图像编辑 API | 同母图／审定锚点→按八方向任务批量生成→整套筛选 | 相机靠提示／参考约束；需保持身份与尺度 |
| 2 | fal Qwen2511 Multiple Angles | 传水平角、仰角、景别，云端自动构造角度 prompt | 数字参数最后转文本，不是严格相机投影 |
| 3 | Meshy 图像编辑 multi-view | 单次任务生成前／侧／后等锚点，拆成透明 PNG | 通常三张、可能更少；没有指定八方向／30°的接口 |
| 4 | fal FLUX2 Multiple Angles | 与 Qwen 类似的托管角度 API | 按 processed MP计价；不是已实测优于当前2.5 |
| 条件路线 | fal TRELLIS.2／Meshy 图生三维→渲染 | 先得到同一个 GLB，再固定相机生成任意方向 | API生成模型与精确渲染是两段，不能把预览缩略图当精灵图 |
| 扩展路线 | Comfy Cloud／RunningHub | 将需要多节点的社区图工作流放到云端运行，以API提交 | 节点、权重与环境支持须逐项核对；运维复杂度高于现成模型 API |

**最小可用选择：以现有模型API封装生成子流程，复用参考管理、方向模板循环和审核返工。**新供应商不是必要依赖；fal等仅保留为可选对照资料。

本轮仅核验公开文档／OpenAPI schema，未使用用户凭据、上传资产、运行推理或产生付费任务。公开接口存在不等于已验证账户可用、延迟或实际画质。云端源文档与hash见[来源清单](../../artifacts/multiview-workflow-survey-20261214/cloud-source-manifest.json)。

## 2. 最直接的现成角度 API：fal Qwen

### 2.1 已核验的接口与字段

- 模型 ID：`fal-ai/qwen-image-edit-2511-multiple-angles`
- 同步入口：`POST https://fal.run/fal-ai/qwen-image-edit-2511-multiple-angles`
- 异步入口：`POST https://queue.fal.run/fal-ai/qwen-image-edit-2511-multiple-angles`
- 认证：`Authorization: Key $FAL_KEY`
- 输入 `image_urls` 必填；可设 `horizontal_angle`、`vertical_angle`、`zoom`、`additional_prompt`、`lora_scale`、`image_size`、`seed`、步数等。
- 返回 `images[]`、实际使用的 `seed`、自动构造的 `prompt`。异步还返回 request ID与 status／response URL。

后左30°候选的示意请求体：

```json
{
  "image_urls": ["MASTER_IMAGE_URL"],
  "horizontal_angle": 225,
  "vertical_angle": 30,
  "zoom": 5,
  "additional_prompt": "Keep the same vehicle, paint scheme, attachments and turret-to-hull orientation. Show the whole vehicle, including the barrel and antennas, against a plain background.",
  "lora_scale": 1,
  "image_size": {"width": 1024, "height": 1024},
  "seed": 42,
  "num_images": 1,
  "output_format": "png"
}
```

这是按当前schema制作的模板，尚未提交，不声称效果通过。fal 0°是前、90°是右，故项目FLU后左135°对应其225°，不是直接填135°。

每个请求只指定一组角度。`num_images=4`表示该请求角度的多张输出，不等于自动遍历四个方向；八方向应编排八个有明确方向标签的任务。

来源：[官方API说明与价格](https://fal.ai/models/fal-ai/qwen-image-edit-2511-multiple-angles/llms.txt)、[OpenAPI schema](https://fal.ai/api/openapi/queue/openapi.json?endpoint_id=fal-ai/qwen-image-edit-2511-multiple-angles)。

### 2.2 为什么它适合对照，而不是精确投影器

公开API明确说会自动构建 `<sks> [angle] [elevation] [distance]` prompt；未提供内外参矩阵或正交相机开关。其数字角度是**服务输入参数**，不等于输出图已准确到该角度。

本地开源LoRA卡给出4仰角档，云端schema额外允许90° bird's-eye；这属于服务接口与开源卡范围差异，不凭其中一方推断另一方全部行为。对当前任务固定30°即可，并保存响应里的构造prompt来核对实际请求。

接口接受多个 `image_urls`，但文档没有精确定义“身份图＋坐标图＋锚点图”的专门角色协议。首个对照宜只传母图；多参考是否有效另设试验。该接口默认PNG也不等于保证有alpha，背景移除可另走云端后处理。

### 2.3 成本口径

本次官方页面列 **$0.035／MP**。仅按输出原始像素面积估算，8×1024²约 **$0.29／套**，8×1536×1024约 **$0.44／套**。这是理想面积估算，尚未核实平台最小计费单位、取整／输入计费细则、失败计费或附加处理；不是保证账单。若每方向3候选，生成预算先近似乘3，再加失败重试和抠图等成本。

所有价格以请求前页面／账户实际计费为准；比较时以“**一套最终可用八方向**”成本为主，不只看单张价格。

## 3. 另一类现成服务：Meshy 的 multi-view 图像入口

这项发现比“自己安装某个六视图模型”更贴近云端需求：Meshy图像编辑API本身就有 `generate_multi_view`。

```text
POST https://api.meshy.ai/openapi/v2/image-to-image
Authorization: Bearer $MESHY_API_KEY
```

示意请求体：

```json
{
  "reference_image_urls": ["MASTER_IMAGE_URL"],
  "ai_model": "gpt-image-2-5-flare",
  "prompt": "Create consistent views of this same vehicle. Preserve the paint, equipment layout and turret-to-hull orientation.",
  "generate_multi_view": true,
  "background": "transparent"
}
```

公开v2文档确认：

- 图像编辑接受1–5参考图，公开模型表含GPT Image和Nano Banana系列；上面的2.5名称来自该服务文档，不是本会话现有网关模型名。
- multi-view语义是**前／侧／后**，各视图单独放在 `output.image_urls`，通常三张。
- 分离视图失败时可能返回更少张，而任务仍为 `SUCCEEDED`；应自行检查数量、语义与alpha。
- multi-view模式不接受 `aspect_ratio`，也不接受 `background: "opaque"`。
- 返回202 task，随后 `GET /openapi/v2/tasks/{id}`、SSE或webhook取结果。输出有到期时间，及时下载。

这里的“multi-view”是服务工作流能力，文档没有披露它是否联合扩散，也没有数值相机外参。它适合先得到成套身份锚点，不应宣传为一请求直接生成严格30°八方向。

公开价格页要求 **Pro或以上API资格**；图编辑表列GPT Image为12 credits／request，其他图像模型3–9 credits等。multi-view实际扣费与套餐换算仍应在开通前确认，不把credit直接等同美元。

来源：[图像编辑v2完整文档](https://docs.meshy.ai/en/api/v2/image-to-image.md)、[价格](https://docs.meshy.ai/en/api/pricing)。

## 4. 云端图生三维，再统一渲染

### 4.1 fal TRELLIS.2 是现成API，不需要本地模型

- 模型 ID：`fal-ai/trellis-2`
- 输入：`image_url`、seed、空间分辨率、纹理尺寸／简化参数。
- 输出：`model_glb.url`，即一个带材质的空间资产。
- 本次公开价格：512档 $0.25、1024档 $0.30、1536档 $0.35／request。

来源：[API与价格](https://fal.ai/models/fal-ai/trellis-2/llms.txt)、[schema](https://fal.ai/api/openapi/queue/openapi.json?endpoint_id=fal-ai/trellis-2)。这些档位是三维生成配置，不是“已经返回八张相应分辨率PNG”。

### 4.2 Meshy可用多张审定锚点生成同一个模型

[Meshy Multi-Image-to-3D v2](https://docs.meshy.ai/en/api/v2/multi-image-to-3d)接收1–4张同一对象的图，文档要求**第一张作为正前**。可以把前／侧／后锚点接进去，而不是上传八张互相冲突的候选让服务自行猜。

公开价格表中，当前standard模型的mesh only为20 credits，带2K／4K纹理30 credits等；版本、附加处理及套餐分别核算。形体生成不会自动保证车辆炮管、履带和细天线准确，也不自动建立机械关节。

### 4.3 渲染环节必须单列

```text
图像API生成／修订锚点
    → 云端图生三维API
    → GLB下载与形体审阅
    → 普通renderer固定正交30°和八个方位
    → PNG／alpha／normal／depth／部件mask
```

最后一段可以用本机常规渲染，也可在云端跑headless Blender；它是常规图形作业，不是部署生成模型。**本轮没有核实一个上述服务自带的“任意正交相机→透明PNG序列”现成API**，所以不将三维生成API说成完整一站式sprite服务。先用此路线时，应同时明确渲染执行位置和费用。

若当前只需要少量八方向图，并容忍一定角度误差，纯图像API更短；当需要16／32方向、炮塔独立旋转、动作或持续迭代时，空间中间资产更值得评估。

## 5. 不想写编排代码：云端工作流平台

社区ComfyUI JSON不必在本机运行，可以作为托管工作流素材。

- [Comfy API v2](https://docs.comfy.org/development/comfy-api/overview.md)：官方支持Comfy Cloud／Developer Platform部署；新接入用v2，不沿用已标deprecated的v1 Cloud API。
- [官方云端快速开始](https://docs.comfy.org/development/api-development/quickstart.md)：API需要付费Cloud订阅，导出API格式图后提交、等待、下载；目标环境须有模型与节点。
- [RunningHub API](https://www.runninghub.ai/runninghub-api-doc-en/)：公开文档有workflow ID、节点输入覆盖、任务状态／输出／webhook以及LoRA上传接口。

这些证明“远程执行社区工作流”的产品能力；**没有证明某个特定八方向Qwen／MV-Adapter图在某套餐上直接可用**。上线前还要核实节点白名单、具体权重、依赖、排队、并发和实际计费。默认优先现成fal角度API，避免在调研阶段先引入云端环境维护。

## 6. 适用于现有2.5与新云端入口的统一工作流

1. **定义资产合同**：车辆前向、八方向名称、仰角、炮塔／炮管固定状态、光线与目标显示尺寸。
2. **准备身份包**：母图；必要时人工审定前／侧／后锚点。矛盾锚点先修正，不串行绕一圈积累漂移。
3. **星形任务编排**：每方向从相同身份包出发，调用现有2.5或fal角度入口；方向与seed候选表显式保存。
4. **先存任务ID再取结果**：超时先查询旧任务，避免盲目重发造成重复扣费；尊重429与并发限制，采用状态查询／webhook。
5. **下载原图并留账本**：请求参数、构造prompt、输出hash、任务ID、实际尺寸、费用；短期签名URL不作为唯一存档。
6. **整套质检**：前后／左右、零件增减、炮塔相对车体、角度误差、迷彩闪烁、alpha、统一比例与pivot。
7. **只局部返工**：坏方向回到身份包重做；不让一张失败候选成为所有后续视图的唯一母图。
8. **导出sprite**：等比缩放、地面锚点对齐、打包；不按每张外接框分别放大到填满画布。

**当前建议：保留自定义模型，采用[可替换生成节点的成套编排](current-model-multiview-workflows.md)。**fal、Meshy和云端3D仅作为以后明确需要时的可选服务，不是当前工作流的依赖。

远程服务条款、商业使用、数据保存／训练使用与资产私密性应按选定供应商另核；开源权重许可证不能代替云端服务合同。本轮也未将公开schema核验写成已通过账户验收。
