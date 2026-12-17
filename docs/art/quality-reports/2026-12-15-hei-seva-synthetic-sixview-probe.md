# 合成平视四面＋上下六视图：SEVA输入诊断

> [美术研究总索引](<../README.md>) · [文档与证据约定](<../../../CONTRIBUTING.md>)

> **归档状态（2026-12-17）：**历史缺陷输入诊断。后续[官方标定对照与车辆几何重审](<2026-12-15-seva-calibrated-controls-geometry-audit.md>)已完成；车辆四／五参考后续对照仍未执行，不把计划写成结果。

## 结论

**已按用户思路生成六视图、拆成六张独立图，并在HEI完成四水平参考／六参考的匹配对照。当前这套六视图加入上下图后未建立稳定改善，两组均出现重复周视镜、额外天线和车顶武器形变，未通过同车结构验收。**

这是对**有已知矛盾的合成参考＋假定相机拟合**的诊断，不是对理想、已标定六视图的否定。本轮没有继续抽图、调参或更换模型。

## 1. 六张输入怎样生成

用`gpt-image-2.5-flare`编辑原始母图，一次生成3列×2行表格：FRONT／LEFT／REAR，RIGHT／TOP／BOTTOM。四水平图要求0°pitch与roll、轴向观察；上下沿竖直轴，车头均朝画面上方。要求透视54°FOV，不用正交图硬配透视矩阵。

第一版顶视独立周视镜不清楚，预算内第二次调用只修正设备对应与边距。两版均保留。接口实际返回medium、1254×1254，而非请求的high、1536×1024；原表单格约414×623，不是请求的方格。后续按实际格线去边框／文字，按主体包围框等比放入576×576白底，不拉伸、修图或补画部件；这是放大准备，不增加原始细节。

![拆分后六个独立参考](<../../../artifacts/hei-seva-sixview-20261215/six-inputs-prepared.png>)

独立输入：[前](<../../../artifacts/hei-seva-sixview-20261215/inputs/00-front.png>)、[左](<../../../artifacts/hei-seva-sixview-20261215/inputs/01-left.png>)、[后](<../../../artifacts/hei-seva-sixview-20261215/inputs/02-rear.png>)、[右](<../../../artifacts/hei-seva-sixview-20261215/inputs/03-right.png>)、[顶](<../../../artifacts/hei-seva-sixview-20261215/inputs/04-top.png>)、[底](<../../../artifacts/hei-seva-sixview-20261215/inputs/05-bottom.png>)。

### 输入已知问题

- 四张水平图与上下方向类别可辨识，两侧各7负重轮（不含端轮），但未验证真实pitch／roll或焦距。
- **底视漏掉了伸出车头的主炮**，与顶视／侧视矛盾。
- 顶视补出了周视镜，但精确位置与轮廓不构成已验证的同一三维物体。
- 右侧、车尾、底面包含母图未展示面的合成补全，没有真值。
- 识别为平视不等于正交；水平透视相机也可能看到相机中心以下面的顶面，不根据这一点单独推断俯角。

所以这套图**不满足合格、已标定六视图门槛**。发现缺陷后未追加第三次生图；为检验加入上下图的实际后果，继续做了明确标记的缺陷输入诊断。见[输入验收](<../../../artifacts/hei-seva-sixview-20261215/input-review.json>)、[生图调用摘要](<../../../artifacts/hei-seva-sixview-20261215/generation-record.json>)。

## 2. 相机假设与匹配条件

使用FLU车辆坐标（+X车头、+Y车辆左、+Z上），水平轴向四相机与上下相机朝同一中心观察。透视K按54°FOV设置；每视图距离只拟合共同粗车辆包围框的最大跨度，主点再按包围框中点平移。

**这不是相机恢复或标定。** 尤其侧视图拟合最大宽度后，粗包围框高度约0.327画幅，而图像主体高度约0.575／0.601；残差很大，距离拟合没有解决一致性。顶／底外形比例也不相同。全部残差、图像缩放及K／c2w保存在[输入与相机清单](<../../../artifacts/hei-seva-sixview-20261215/input-manifest.json>)。

| 项目 | 匹配设置 |
|---|---|
| 环境 | 复用已建HEI SEVA隔离环境，不新装包或下载模型 |
| 核心设置 | 576×576，21槽，50步，seed23，CFG4，cfg_min1.2，camera_scale2 |
| A FOUR | 仅前／左／后／右4张输入；顶／底槽作为额外生成诊断 |
| B SIX | 六张全部输入 |
| 共同评估目标 | 槽6–20，共15张；假定方位0、24、…、336°，仰角30° |
| 共同控制 | 总槽数、目标相机、归一化矩阵、seed、采样前CPU RNG状态、其余采样参数一致 |
| 输出计数 | 两轮各21槽；共同目标各15张，输入条件槽不计作生成成功 |

两组是两个联合采样窗口，不是30次独立重复。A额外生成顶／底而B输入顶／底，这属于改变输入条件数量的实验设计；没有单独拆开顶视与底视贡献。相同seed和CPU RNG状态不是跨任意环境的位级复现保证。

## 3. 性能与完整性

| 条件 | 输入数 | 共同目标 | 采样含编解码 | 总时间 | 峰值已分配／保留显存 |
|---|---:|---:|---:|---:|---:|
| FOUR | 4 | 15 | 99.27秒 | 111.49秒 | 10.59／11.29GiB |
| SIX | 6 | 15 | 100.19秒 | 112.03秒 | 10.59／11.29GiB |

两轮都正常退出，42个PNG槽均已与记录SHA256核对，其中30张为共同目标。官方源码未修改，ComfyUI原包版本保持不变，无残留生成进程、未启动服务；GPU退出后634MiB占用、23489MiB空闲。证据：[匹配与性能摘要](<../../../artifacts/hei-seva-sixview-20261215/comparison-summary.json>)、[最终HEI复核](<../../../artifacts/hei-seva-sixview-20261215/final-verification.json>)。

## 4. 图像结果

![上排FOUR，下排SIX；相同四个预先指定目标](<../../../artifacts/hei-seva-sixview-20261215/four-vs-six-representative.png>)

### 可见事实

- 两组均能生成围绕车辆的大方向变化，米黄色车体和履带大类可辨识；方向标签为相机条件，不是实际输出角度精度。
- FOUR也有重复／叠层周视镜、武器变形与额外杆件，不是合格基线。
- SIX在请求方位48°时出现悬浮的保护式武器站与改变的屋顶设备连接；在192°时出现两个分离的周视镜状塔体；288°也出现重复塔体与分离小部件。
- 同为192°目标，FOUR是异常高的叠层塔体，SIX是两个独立塔体；两者都不是原母图的单个周视镜结构。

原始例图：[SIX 48°](<../../../artifacts/hei-seva-sixview-20261215/results/six-r576-t21-s50-seed23/target-08-az048-el30.png>)、[SIX 192°](<../../../artifacts/hei-seva-sixview-20261215/results/six-r576-t21-s50-seed23/target-14-az192-el30.png>)、[FOUR 192°](<../../../artifacts/hei-seva-sixview-20261215/results/four-r576-t21-s50-seed23/target-14-az192-el30.png>)。

全部结果：[FOUR全部15张](<../../../artifacts/hei-seva-sixview-20261215/four-all-targets.png>)、[SIX全部15张](<../../../artifacts/hei-seva-sixview-20261215/six-all-targets.png>)；动态预览：[FOUR](<../../../artifacts/hei-seva-sixview-20261215/four-orbit.gif>)、[SIX](<../../../artifacts/hei-seva-sixview-20261215/six-orbit.gif>)。

## 5. 能得出的结论与下一步

当前结果只支持：**这套生图六视图配假定相机，尚未得到结构稳定的输出；增加上下图本身没有建立优势。** 不支持“SEVA六参考总比四参考差”，也不支持“所有六视图方案都无效”。输入矛盾与相机模型残差共同限制了归因。

若继续，优先处理两项而不是直接增加抽图：

1. **先固定参考身份与投影一致性。** 当前顶／底与水平视图并非可验证的同一物体，底视还缺主炮；额外错误参考不是额外可靠信息。
2. **将相机拟合残差降到可接受再比较。** 本次54°默认K＋最大跨度距离拟合显然不足。可先用已知相机、同一物体的控制数据做多图管线正对照，区分相机／数据问题与模型问题；再考虑四水平＋顶视的五图消融，避免未经核验的底视约束。

本次没有执行这些后续实验，也没有追加模型下载。六张独立候选图均可取出，但应带着上述缺陷标记使用。

## 6. 复现与证据入口

- [计划及发现缺陷后的处置记录](<../../../artifacts/hei-seva-sixview-20261215/PLAN.md>)。
- [拆图与相机准备脚本](<../../../artifacts/hei-seva-sixview-20261215/prepare_sixviews.py>)、[SEVA对照驱动](<../../../artifacts/hei-seva-sixview-20261215/run_multiview.py>)、[原像素对照板脚本](<../../../artifacts/hei-seva-sixview-20261215/build_comparison.py>)。
- [FOUR运行记录](<../../../artifacts/hei-seva-sixview-20261215/results/four-r576-t21-s50-seed23/run.json>)、[SIX运行记录](<../../../artifacts/hei-seva-sixview-20261215/results/six-r576-t21-s50-seed23/run.json>)。
- [FOUR日志](<../../../artifacts/hei-seva-sixview-20261215/four-run.log>)、[SIX日志](<../../../artifacts/hei-seva-sixview-20261215/six-run.log>)、[人工视觉验收](<../../../artifacts/hei-seva-sixview-20261215/visual-review.json>)。

远端运行根：`SEVA_RUNTIME/runs/20261215-synthetic-sixview`（公开路径占位，历史原路径留在本地证据）；保留用于后续复核。本次实验当时未提交、未推送，未改现有服务。
