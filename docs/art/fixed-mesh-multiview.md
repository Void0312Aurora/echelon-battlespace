# 固定网格多视图：已验证的离线机制

**类型：专业操作指南（描述性）。范围：2026-12-16单一社区M1A2资产的已测流程。** 不是项目通用资产合同；目标输出仍可只是二维PNG，不要求游戏运行时加载3D模型。

## 方法边界

同一网格、零件姿态、材质和世界光保持不动，只换已记录相机。这会固定跨视角的几何和遮挡关系；它不修复源模型缺件、不证明真实尺寸，也不让另一资产变成原母车。

本次事实及原图见[实测报告](<quality-reports/2026-12-16-community-m1a2-fixed-mesh-views.md>)；稳定结果见[社区模型归档](<../../artifacts/community-tank-render-20261215/README.md>)。

## 已验证顺序

1. **检查来源**：源ZIP的SHA256、嵌套包CRC、路径与文件体积、作者／许可说明。外部输入原样保留，不能靠文件名证明身份。
2. **检查导入**：网格／顶点／三角面、UV、材质和实际贴图路径；用炮管、车体、轮组确认FLU。保留相对姿态，不做无记录的合并／尺度改动。
3. **显式处理材质兼容**：本例BMP无alpha，FBX导入RGB-as-alpha有问题才断开；基色sRGB、法线Non-Color。无源PBR图时的预览假设须记录，具体值由[冻结场景参数](<../../artifacts/community-tank-render-20261215/fixed-scene-template.json>)维护，不泛化到其他模型。内部Weight重开后不存在，不当缺件原因。
4. **先样片再批量**：factory startup、disable-autoexec、python-exit-code2。后者保证Python异常成为非零退出，避免进程exit0被误报成功；原环境版本见[实测报告](<quality-reports/2026-12-16-community-m1a2-fixed-mesh-views.md>)。
5. **固定镜头与光**：保持同一投影类型、尺度、注视点、材质及世界光；不按每张bbox独立放满画布。相机与逐图设置由[view records](<../../artifacts/community-tank-render-20261215/view-records.json>)记录；样本数、分辨率与引擎参数由冻结场景及报告记录，本页不维护另一份数值表。
6. **验证而非凭观感**：渲染前后对网格顶点、面索引和世界矩阵哈希；另起Blender独立导入FBX比较。用Blender投影函数对照导出的正交矩阵，检查alpha主体／边距，保留未裁切原图。
7. **记录限制**：导入统计不代表合批优化；许可、Godot、LOD、碰撞、真实尺寸、动作均待验证。

## 相机数据

- 右手FLU：+X前、+Y车辆左、+Z上；相机位置az从+X向+Y，el向上。
- Blender相机局部+X右、+Y上、-Z朝前；图像u右、v下、整数坐标为像素中心。
- 正交记录ortho_scale、c2w、w2c、camera-to-pixel；**perspective_K=null**。
- 投影交叉验是实现格式检查，不是母图配准精度；原母图没有精确相机标定，具体检查结果由[原场景审计](<../../artifacts/community-tank-render-20261215/final-scene-audit.json>)记录。

## 复跑

使用[隔离准备工具](<../../tools/art/README.md>)把原包与原样脚本恢复到新scratch；不要直接在归档目录运行会写文件的历史脚本。源ZIP保持外部依赖，并由精确SHA验证。只需查看或核验现有14张图时不需要ZIP、Blender、模型权重或远端服务。
