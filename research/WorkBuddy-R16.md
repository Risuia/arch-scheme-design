# C-建筑方案 · R16.2 公开接续版
2026-12-18 · 保留 R16.1 产品调查与验证用例。项目原始任务书和可识别场地信息留在本地。以下工具状态是调研时的记录。
## A 设计输入
逐项核对红线、坐标与单位、规划条件、各期建筑面积和用途、屋顶附属空间计容、货运与洁污分离。只从本次任务书和原图确定项目参数。测试中的尺寸仅供回归。
## B 广联达 CONCETTO · 官方资料，未本机实测
[场地](https://www.concetto.cn/site/) 搜索位置取建筑、道路、水体、绿地、地形。约3公里见方的场地复原用于周边理解，项目边界仍核对测绘资料。
[官方案例](https://www.glodon.com/news/1655.html) 卫星图圈红线，汇总前策，草图或意向图转可编辑体量。车库车位用规则及强化学习。日照、采光、视野、风、人流、隐含碳、投资可随设计反馈。估算依赖厂商称超过两万真实项目的数据，本地无这套数据库。不要搬用其误差承诺。
[方案平台](https://www.glodon.com/news/1630.html) 总图与功能分区批量比选、体量渲染、氛围与局部调整、规范问答、汇报文本。未证明能自动完成工业工艺设计或施工图。
[版本记录](https://www.fwxgx.com/softwares/1317.html) 平面规划与三维视口联动，智绘立面同步SU，CAD实时日照，外部模型、自由体、CAD出彩总。未证明每个结果双向同步。
## C 建筑学长 · 官方资料，未本机实测
[强排](https://www.jianzhuxuezhang.com/tutorial/319fe32d570b4339b3b8a27ca71dd5f7) 单条闭合CAD红线，选m/mm。查阅时仅商业，匹配目标密度与容积率，不能据此承诺厂房排布。
[云建模](https://www.jianzhuxuezhang.com/tutorial/ccc75538e25b4c2fa0c58fd02e7a5242) 文字给尺度、数量、位置关系，草图补充背面遮挡，线框、剖切、视角、连续对话修改，下载SKP/GLB。测试只改挑檐且柱位不动，检查构件层级和坐标。
[户型](https://www.jianzhuxuezhang.com/ai/plane_3d/operate) DWG输入，层高、窗顶距板、家具厨卫选项。核墙柱梁板门窗家具，不能由户型能力推定工业适用。
[立面](https://www.jianzhuxuezhang.com/tutorial/3f1cc18db8b6416d869b85c258f223be) SKP/3DM非水平面，含斜面。Rhino曲面受限。标准幕墙、镂空、单元与整体表皮，曲线距离或灰度控制孔洞，明隐框、横竖梃、间距、旋转、缩放。锁定窗洞和柱网比较三种材料成本。
[性能](https://www.jianzhuxuezhang.com/tutorial/8b0d4932d5e047609344049e131d06cc) 气候EPW，模型SKP/3DM。室内光分析building必需，window推荐，door/shade/roof可选。记录经纬度、节气、时段、步长、网格、气象、遮挡。风热、视野、室内采光、规范日照分别验收。
[工具目录](https://www.jianzhuxuezhang.com/tools) 地形下载、CAD等高线建地形、体块创作、立面迁移、多角度、爆炸分析图、展板和视频。爆炸图不能证明可逆三维分组。解除群组会改变层级，展示爆炸应保存对象ID与原始变换，副本位移、加引线、还原对比。整体网格语义拆分另测。
[图转CAD](https://www.jianzhuxuezhang.com/tutorial/c59e12f18bbe481ca80849828d74f20b) 线条矢量化后需核断线、比例、闭合、图层和转角。PSD像素分层、CAD实体、三维构件三类输出分别验收。
[渲染](https://www.jianzhuxuezhang.com/tutorial/cc8ed1f912ea4e1daafaf66decc8fcc5) Banana Pro、GPT-Image2、Seedream 5.0 Pro。[视频](https://www.jianzhuxuezhang.com/tutorial/1a8f885596704af889546c4e677f795d) Seedance、Veo、Kling、万相。服务商接入路径未公开。
## D 复用候选，非厂商依赖清单
先查本地版本、授权、样例和依赖，跑通原件后再接入。地图 QGIS/GDAL/OSMnx/BlenderGIS。几何 Shapely/Clipper2/Trimesh。求解 OR-Tools/pymoo/NetworkX。SU Ruby add_group、transform!、explode。Rhino.Compute/Grasshopper、COMPAS、CadQuery、IfcOpenShell。CAD ezdxf、AutoCAD .NET。模拟 Ladybug/Honeybee/Radiance/EnergyPlus/OpenFOAM。图像 Qwen-Image-Layered、ag-psd、SAM2、rembg、IOPaint、Real-ESRGAN、PaddleOCR、VTracer、OpenCV、ComfyUI。网格 Hunyuan3D/TRELLIS/PartField。逐项留输入、版本、输出和回读，不计入已安装能力。
## E 历史证据
R15为办公室合成A/B，6与4座，DXF审计零错误仅代表历史记录。R14停车88/84/64/88，连通分量历史2/2/3/2，角度标签未真实旋转。停车米，7个图块毫米，未验证ParkSolver原生运行。不得把图块当净尺寸、历史图当本次成果。
## F 单模型可执行
记录当前分支和提交、已读文件、尺寸与单位、证据、未核内容及本次变更。对照本地旧方案，不覆盖旧文件。若有第二份独立运行结果，先核对输入版本再比较。缺少其他模型或历史日志时继续可执行任务，不填模拟回执。
T1 比较生产效率、分期建设、办公展示三策略，检验货运转弯、出入口、装卸、洁污与人员流线，给出冲突位置。
T2 仅在测试副本把99m缩至90m，三层6480㎡，差额648㎡。核轴网、面积表、体量、立面与图号。另从原版东移办公楼6m，锁一期，重算停车、通达、日照。无现场数据标未算。
T3 停车依次检查障碍、车道、单双排、出入口、扫掠轨迹、无效位、连通性。T4 分层分构件可逆爆炸，核还原坐标与对象数。T5 平立剖、总图、模型、指标、估算、分析及A3同版本回读，成本列工程量、单价来源、地区与日期。效果图不得反写尺寸。未做项明列。
