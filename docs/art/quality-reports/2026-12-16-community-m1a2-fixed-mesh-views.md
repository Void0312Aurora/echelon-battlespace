# 社区M1A2 SEP v2：固定网格多视图渲染试验

> [美术研究总索引](<../README.md>) · [文档与证据约定](<../../../CONTRIBUTING.md>)

## 目标与方法

本试验承接[SEVA官方对照与车辆几何重审](<2026-12-15-seva-calibrated-controls-geometry-audit.md>)之后的独立方法验证，不表示SEVA车辆路线已通过。

用户提供本地社区模型压缩包`m1a2-sep-v2.zip`（个人下载路径不公开，身份哈希见下文），本次从此前SEVA路线切换到**直接渲染同一3D网格**。车辆保持静止，只有相机换位置；不调用SEVA、扩散模型或图像补全。原始下载只读保留，未安装／下载软件依赖，未调整已有服务，实验当时未提交或推送。

这里区分两个问题：

1. 社区模型在不同角度是否保持同一套几何和姿态。
2. 这个社区M1A2是否就是此前的沙色母车。两者分别验收，不以第1项代替第2项。

## 输入和导入

- 原包46,466,834bytes，SHA256 `b271f08468b9949e9d97c1e03e8df461e0a2da9b99ac8909f681bde743a8cfcc`。
- 外层18张PNG＋嵌套ZIP；内层FBX7400＋22张BMP。两层ZIP CRC检查通过，路径验证后解压至独立工作副本。
- PNG与对应BMP的18份RGB像素逐一相同；实际渲染沿用FBX引用的BMP。
- 原包未附作者、下载页面或许可文本。因此本次证据包只含渲染结果、参数和脚本，不附FBX、源贴图或含几何的Blend。商业使用／再分发之前应补齐来源页及许可信息。
- 本机现有Steam Blender5.3.1，build `6dba84d904e6`；HEI本轮SSH代理转发连接失败，没有修改远端配置。
- 导入473个场景对象，其中287个网格，25,122顶点、17,272三角面、17材质。导入清单见[import-inventory.json](<../../../artifacts/community-tank-render-20261215/import-inventory.json>)。
- 原始坐标已是`+X前、+Y车辆左、+Z上`，由炮管端点、车体与轮组验证；保留原始坐标、尺寸和零件姿态。网格包围盒约9.823×4.232×4.580原生单位，包含炮管和天线；没有据此认证真实物理尺寸。

## 材质兼容处理

工作副本中的必要处理记录于[固定场景参数](<../../../artifacts/community-tank-render-20261215/fixed-scene-template.json>)：

- FBX导入器把若干颜色贴图RGB接到Principled Alpha，且部分Alpha默认0；源BMP均为RGB无透明通道，逐像素核验后统一改为不透明。
- 基色图设sRGB、法线图设Non-Color，保留原始UV和已有Normal Map链。
- 调试导入期间曾暴露内部Principled Weight插槽，脚本做了存在时归一到1的兼容处理；保存并独立重开后该插槽不存在，审计值记null。它不是已证实的缺件／变亮原因。Specular IOR Level从导入值1归一到0.5。
- 没有源roughness／metalness图；将履带／轮组粗糙度设0.78，其余0.58，metallic0。这是预览假设，不是资产自带PBR参数。原色贴图未重绘，也未改成沙色母车。
- `_13`两处发射器支架没有原生基色贴图，保留其常量材质；这项不是“贴图全部完整”的结论。

先完成512px Eevee样片，再完成768px Cycles CPU64samples去噪样片后，才开始完整批量。渲染脚本有过导入命名／Blender5.3引擎枚举／初始化顺序修正；最终命令使用`--python-exit-code 2`，避免Blender默认吞掉Python异常后仍返回0。早期材质审计前的批次中断，最终14张全部由修正后的同一次批次覆盖并单独验哈希。

## 固定相机和灯光

- Cycles CPU，12线程、64samples、denoising、6bounces；AgX Medium High Contrast，透明RGBA PNG，768×768。
- 相机：正交、ortho_scale12.2、半径22、固定注视点`(0.675,-0.036,2.28)`，禁止逐图自动缩放或裁切；像素比例约62.95px／原生单位。
- 六面：前az0°、左az90°、后az180°、右az270°，el0°；顶el90°、底el-90°。上下图的滚转由相机矩阵明确给出，非人工翻转。
- 八方向：az0°至315°，每45°一张；统一el30°。车辆与灯光不动。
- 固定三盏面积灯＋中性世界环境，底视也沿用同一套灯光，因此底盘较暗，不为底面单独补光。
- 14张逐帧渲染累计125.05秒，另有启动／样片／导入和校验开销。
- 每张输出记录c2w、w2c及正交camera-to-pixel矩阵，**透视K为null**，不拿正交图套SEVA透视内参。记录见[view-records.json](<../../../artifacts/community-tank-render-20261215/view-records.json>)。
- 2026-12-17整理时删除可再生Blend及解压源副本；最终14张原图、相机／灯光、独立场景审计和原始脚本均保留。复跑由[隔离准备入口](<../../../tools/art/README.md>)校验外部原ZIP后重建，不在归档内覆盖结果。

## 图像交付

### 六面视图

![六面视图](<../../../artifacts/community-tank-render-20261215/six-views.png>)

### 八方向、仰角30°

![八方向视图](<../../../artifacts/community-tank-render-20261215/eight-directions.png>)

[八方向循环GIF](<../../../artifacts/community-tank-render-20261215/eight-direction-turntable.gif>) · [14张透明原图、参数和脚本证据包](<../../../artifacts/community-tank-render-20261215/community-tank-render-results.zip>)。

### 母车对比

![原母图与社区资产](<../../../artifacts/community-tank-render-20261215/mother-vs-community.png>)

这是外观／身份对照，不是精确相机配准；母图透视、光照与背景不同，不计算PSNR／SSIM作为身份结论。

## QA判据与结论

**方法试验：SHIP WITH NOTES；作为原母车替身／正式游戏资产：NO-SHIP。**

已自动检查的内容及逐图数值以[delivery-verification.json](<../../../artifacts/community-tank-render-20261215/delivery-verification.json>)和[final-scene-audit.json](<../../../artifacts/community-tank-render-20261215/final-scene-audit.json>)为准：

- 14张768×768透明RGBA独立图，非空主体；alpha包围盒与图像边界分离，最小边距73px。
- 每次渲染前后对所有网格顶点、面索引及世界矩阵做哈希；14视图共用同一哈希。另起Blender从原始FBX独立导入，再与最终场景比对，同一网格与姿态验收。
- 每张相机投影矩阵与Blender `world_to_camera_view`对照，抽取4个3D点、共56次投影校验，最大误差0.000246px；该项验证记录格式／实现一致，不是母图标定残差。
- 全部网格有UV；场景17张已引用图像的路径存在、颜色空间读回通过；所有材质alpha读回为1，内部BSDF weight重开后为不存在。单侧7个115顶点低位负重轮网格，由对象几何与中心位置分组核验并排除抬高的前导轮，而非从遮挡图强行数轮。

已知限制：

1. 社区模型是绿迷彩、侧面附加装甲覆盖较多的低模；母车是沙色、不同的侧裙与炮塔装甲布局。只做换色不足以变成同一辆车。
2. 母图的独立多面紫色全景瞄具、遥控武器站、外露后向小机枪、尾篮形态均应分别比较；社区模型的屋顶武器／瞄具配置不同。母图小机枪原本即朝后，后向本身不是错误。
3. 资产天线呈偏粗的片状／棱柱低模外观；近距离质量弱于原母图。转角不会凭空长出新天线，但原模型的简化也会在所有视角保留。
4. 底部是原生简化底盘，炮管的车头外伸投影真实保留；没有为底部捏造细节。原模型中各种挂件／可选件默认全部可见，未擅自选SEP变型配置。
5. 贴图是传统diffuse＋弱法线，而非完整现代PBR；贴图自带明暗与预览灯光叠加。17材质／287网格也未做合批优化。
6. 未做Godot导入、LOD／碰撞、实际单位认证、动作与炮塔独立旋转、引擎内精灵性能或美术最终定稿验收。

**下一步推荐**：若接受社区模型本身的外观，可直接用这一固定相机模板批量产出精灵；若仍要求原母车身份，先把该网格作为可编辑底盘，按母图修整炮塔、屋顶系统、侧裙和尾篮，再重跑相同相机模板。几何对齐完成后才决定是否只做不改轮廓的风格化后处理。

## 复跑

> 下列命令保留为当时的历史布局。现行入口见[隔离复跑说明](<../../../tools/art/README.md>)：先创建scratch历史目录，再在其工作目录执行；源ZIP、Blender和Python图像依赖不包含在结果包中。

在准备工具给出的scratch工作目录运行（下列保留历史相对布局；Blender可执行文件以环境占位替代本机安装路径，无安装步骤）：

```powershell
$blender = 'PATH/TO/blender.exe'
& $blender `
  --background --factory-startup --disable-autoexec --python-exit-code 2 `
  --python tmp/community-tank-render-20261215/render_views.py -- --sample --pathtrace

& $blender `
  --background --factory-startup --disable-autoexec --python-exit-code 2 `
  --python tmp/community-tank-render-20261215/render_views.py -- --pathtrace

& $blender `
  --background --factory-startup --disable-autoexec --python-exit-code 2 `
  --python tmp/community-tank-render-20261215/audit_final_scene.py

python tmp/community-tank-render-20261215/build_delivery.py
```

需要显式提供SHA256匹配的原始ZIP；整理时已验证该原包仍在用户下载目录且未更动。证据包有意不附源网格与纹理。
