# 复用当前自定义图像 API 的多角度工作流

> **归档状态（2026-12-17）：**历史工作流提案。后续八方向、体块A/B及三视图已执行，但未建立母车精确保真生产流程；以[研究索引](<README.md>)的实际结果为准。

**日期：2026-12-14。执行约束：保留当前模型名、base URL与网关，不部署本机模型，不以更换供应商为前提。**

## 1. 对问题的直接回答

**有可复用的工作流结构，也有可改造的真实社区模板。**适用的是模型外部的“参考管理→提示模板→循环调用→审阅→局部返工”，不是把当前API塞进某个专用扩散网络的内部节点。

目前已核实当前DSH图像工具可以携带多张参考图、prompt与自定义model名调用现有网关；此前2.5研究证明该路径可以生成视角候选。因此可以保留生成端，研究工作流本身。

三种证据要分开：

- **平台接口能力已核实**：n8n／Dify HTTP节点支持自定义URL、认证和正文。
- **社区模板确实存在**：下文模板已读取真实JSON和生成节点，不只看宣传标题。
- **当前车辆任务尚未验证**：没有宣称现成模板已经适配我们的CPA并通过八方向验收。

## 2. 三种可复用流程

| 流程 | 当前模型如何参与 | 借鉴价值 | 待验证项 |
| --- | --- | --- | --- |
| 同母图＋方向模板批处理 | 每方向把母图和该方向参考交给现有图像API | 最容易保持调用条件与来源一致，不积累串行转图误差 | 不同方向独立补造的零件可能不一致 |
| 多视图设定板→单格高分精修 | 先用当前模型生成明确布局的视图板，审定后按格裁切，再回同一模型精修 | 先解决整体设计和隐面，再增加像素细节 | 多格重复、跨格串物、单格有效分辨率、精修漂移 |
| 审定锚点→补角度→审阅修订 | 当前模型先出前／侧／后等少量锚点，人工统一设计，再按方向生成其余图 | 可显式约束未见车尾与设备布局，减少每张另猜 | 锚点若矛盾会传播；多图是否按角色使用仍需验证 |

这些是可适配的流程，不依赖加载Qwen或FLUX权重。也不自动赋予当前API多视图注意力、LoRA或ControlNet内部条件。

**建议先采用“方向模板批处理＋人工审定锚点”，视图板作为对照。**一开始不串行用上一帧作为下一帧的唯一参考，也不把所有角度都并入一个超长prompt期待自动解决。

## 3. 已核验的社区模板与适配边界

### 3.1 n8n：一张产品图＋模板库→成套图像

[社区模板10250：Create stylized product photography with Airtable & Gemini Nano Banana](https://api.n8n.io/api/templates/workflows/10250)

已读JSON和描述：

- Product Images存母图，Templates存prompt和最多三张参考图；Jobs选择产品与模板组合。
- 下载产品／参考图，组合任务，按参考图数进入 `Generate with 1/2/3 refs` Gemini节点。
- 保存结果及pending／approved／rejected字段。
- 作者明确人工审核和拒收再生成需另加流程，不声称模板自带完整审核闭环。

**适配方式**：把“产品”换成车辆资产，把“风格模板”换成八方向模板；保留组合、循环、存档结构，把三个Gemini专用生成节点替换为**调用现有网关的HTTP节点**。Airtable也可换成现有任务清单／文件系统，不需要新开一个模型服务账号。

它不是现成的精确车辆turnaround，价值是“同一身份图＋可复用参考模板→批量图像”的真实可下载结构。

### 3.2 n8n：参考图一致角色的分阶段生成

[社区模板11594：Creating consistent character videos with Veo 3.1, GPT-4o, and Google NanoBanana](https://api.n8n.io/api/templates/workflows/11594)

已读JSON：参考图→首帧生成→结果提取→末帧生成，后面才接视频和发布。其生成节点通过KIE异步API创建／轮询任务。

可借鉴参考组和阶段化生成，删去视频／社交发布；替换首末帧图像服务调用。**当前CPA路径不是该模板的异步job协议，不能只换URL却保留原轮询和结果解析。**作者“perfect consistency”属于宣传，本调研没有复现实证，也不把它外推为车辆零件保证。

### 3.3 编排器不是关键依赖

- [n8n HTTP Request](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest.md)：支持自定义REST URL、header认证、JSON／multipart、文件响应与批处理；适合把社区图里的供应商节点换成当前模型。
- [Dify HTTP Request](https://docs.dify.ai/en/cloud/use-dify/nodes/http-request.md)：也支持自定义URL／认证／JSON／文件；接迭代、人工输入节点可形成同类流程。不要把通用聊天模型节点等同图像编辑接口。
- 现有DSH工具或短脚本同样可完成编排；若不需要图形编辑器，无需额外部署n8n／Dify。轻量编排器本地运行也不是本机部署生成模型。

若编排器运行在云端，它需能访问当前网关和参考图；本机文件路径不会自动变成远端可读URL，应沿用现有工具的base64读图或明确文件上传流程。

## 4. 接入当前API，只需封装生成边界

建议把实际调用封成一个子流程：

```text
generate_view(model, prompt, ordered_reference_images, generation_options)
  → output_files + raw_metadata + status
```

当前已审计的JSON请求形状是：

```json
{
  "model": "gpt-image-2.5-flare",
  "prompt": "IMAGE 1 is the identity reference. IMAGE 2 defines the requested view. ...",
  "images": [
    {"image_url": "data:image/png;base64,MASTER_BYTES"},
    {"image_url": "data:image/png;base64,VIEW_GUIDE_BYTES"}
  ]
}
```

目标是现有网关的 `/v1/images/edits`，不是fal的 `horizontal_angle`协议，也不是通用聊天 `/chat/completions`。具体认证与选项沿用当前配置；不将密钥嵌入导出的工作流JSON。

来源：[当前链路审计](../../artifacts/image-request-chain-audit-20261214/README.md#41-dsh-本地)。请求适配与返回base64／URL／文件处理集中在这一层，外围流程不绑定某个供应商。

不要在当前API没有已核实支持的情况下凭空加seed、相机矩阵、角度LoRA字段或任务查询接口。生成超时后的完成状态若未知，先记为待核，不盲重发；平台默认HTTP重试也应检查，避免重复计费。

## 5. 推荐的实际流程图

```text
上传母图＋确定部件状态
    → 建立方向模板表（前／前左／左／后左／后／后右／右／前右）
    → 先生成少量锚点〔当前自定义模型〕
    → 人工审定未见面、附件数量、迷彩与炮塔状态
    → 逐方向组装：身份母图＋审定锚点＋该方向参考
    → 调用同一个生成子流程〔仍是当前自定义模型〕
    → 保存原图／参数／来源
    → 拼成八方向审阅板
    → 人工＋现有测量逐项检查
    → 仅坏方向局部修订，有预算上限
    → 统一像素尺度／pivot／alpha并导出
```

后续最应比较的是：**直接母图批量、设定板裁格精修、审定锚点补角度，哪一种用当前模型获得整套可用资产更省成本。**这才是本次要复用的社区经验，不是再选一个供应商。上述适配尚未实现／试跑，未提交新生图。
