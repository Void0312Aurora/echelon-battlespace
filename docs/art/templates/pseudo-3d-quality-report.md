# 伪 3D 资产质检报告 — TEMPLATE

> 按 [P3D-QC/0.1](../pseudo-3d-quality-control.md) 执行。复制到独立报告，不覆盖本模板。unknown／NOT_EVALUATED 保持显式；清空占位后再签署。

## 1. 身份与本次合同

| 字段 | 值 |
| --- | --- |
| report_id / revision / date / reviewer | TODO |
| asset_id / intended_use / target_display_size | TODO |
| source_path / source_sha256 / provenance | TODO |
| width / height / format / channels / alpha_range | TODO |
| transform_history / pixel_aspect_ratio | TODO |
| projection / handedness / object_axes | TODO |
| target_azimuth / elevation / roll / visible_faces | TODO |
| part_states_and_local_axes | TODO（未知写 unknown） |
| thresholds_and_version / required_gates | TODO（评分前冻结） |

参考和输入：

| role / order | path / SHA-256 | 解析参数或用途 |
| --- | --- | --- |
| TODO | TODO | TODO |

生成来源（非生成资产可注明不适用）：

```text
prompt_exact_or_path_and_hash:
requested_model / actual_route_evidence:
tool_version / parameters / returned_overrides:
local_serialization_evidence:
upstream_receipt_evidence: unknown
backend_reference_usage_evidence: unknown
controlled_comparison_eligibility:
```

## 2. 语义与结构检查

- [ ] 可见面、前后、左右、手性符合目标。
- [ ] 车体与各可动部件姿态已声明，遮挡关系合理。
- [ ] 身份、比例、附件、全车边界与目标用途符合。
- [ ] 无网格／轴／文字／额外物体泄漏。

结论／证据／疑点：TODO。未勾选不等于已执行失败，须写门项状态。

## 3. 冻结物理边缘计划

| edge_id | physical_group / structure_cluster | component / local_axis / expected_world_direction | fit/holdout/diagnostic | 轴向依据／位置覆盖 |
| --- | --- | --- | --- | --- |
| TODO | TODO | TODO | TODO | TODO |

记录计划冻结时间、后续修订、所有排除项及理由。天线／未知部件姿态不默认作刚性世界轴。

## 4. 检测、去重与实际端点

```text
software_versions / detector_parameters:
native_resolution / alpha_mask_threshold:
corridors / minimum_length_and_rationale:
same_edge_overlap_and_double_contour_rule:
within_group_weights / between_group_weights / cluster_caps:
rejected_segments_and_reasons:
endpoint_ledger / annotation_paths:
```

| group_id | segment_count | summed_length / unique_coverage_px | measured_signed_angle | target | signed_residual | sensitivity / quality |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| TODO | TODO | TODO | TODO | TODO | TODO | TODO |

## 5. 全局投影方向

- X／Y／Z 每组目标残差、各轴最大／中位绝对误差：TODO。
- `angle_screen`：TODO（仅点估计初筛）。
- fit 集、投影假设、语义分支、退化与未解决歧义：TODO。
- 条件性方位／仰角／滚转：TODO；缺项写 unknown。
- `E_view`／滚转误差／`E_rotation`：TODO；不互相替代。
- 成组留一、走廊／参数／像素扰动范围：TODO。
- 工程敏感度包络 `U`、构造方法与未覆盖假设：TODO。

## 6. 留出几何与同轴分散

| holdout_group | 已知部件姿态依据 | predicted_angle | observed_angle | wrapped_residual | sensitivity | status |
| --- | --- | ---: | ---: | ---: | --- | --- |
| TODO | TODO | TODO | TODO | TODO | TODO | TODO |

- 确认 holdout 未参与重拟合／调阈值／选分支：TODO。
- 每轴 fit／holdout 物理组数与相关结构簇数：TODO。
- 每轴 `D_axis`／两两最大角差 `P_axis`、跨结构极差及结构簇最大残差：TODO。
- 不依赖相机的整条边直线性／局部切向变化、保留的弯折：TODO。
- 未知部件转角、透视汇聚、局部弯折等竞争解释：TODO。
- 留一／重采样缺轴或退化的次数／比例及未覆盖的共同系统误差：TODO。

## 7. 图像、分层与集成

| 检查 | 证据 | status / 问题 |
| --- | --- | --- |
| 黑／白／灰／棋盘格 alpha、彩边、孤岛与孔洞 | TODO | NOT_EVALUATED |
| 比例、布局、材质、光照、型号依据 | TODO | NOT_EVALUATED |
| 实际显示尺寸下轮廓／细节可读性 | TODO | NOT_EVALUATED |
| pivot、安装点、局部轴、分层遮挡与动作极限 | TODO | NOT_EVALUATED |
| 多视图比例／枢轴一致性 | TODO | NOT_EVALUATED |
| 真实目标渲染环境的导入、过滤、色彩和排序 | TODO | NOT_EVALUATED |

## 8. 总判定与复现

| 门项 | status | 理由／阻塞项／证据 |
| --- | --- | --- |
| G0 输入证据 | NOT_EVALUATED | TODO |
| G1 语义与结构 | NOT_EVALUATED | TODO |
| G2–G3 取线与测量质量 | NOT_EVALUATED | TODO |
| G4 全局方向／姿态 | NOT_EVALUATED | TODO |
| G5 留出几何／稳定性 | NOT_EVALUATED | TODO |
| G6 图像与集成 | NOT_EVALUATED | TODO |

**总判定：待复核。**填写后按规范汇总为返工／待复核／按本次用途接收；仅 angle_screen 通过不改变总判定。

```text
reproduce_commands:
source_and_evidence_hashes:
derived_versions_and_separate_scores:
exceptions / approver / restricted_use:
next_actions / owner:
```
