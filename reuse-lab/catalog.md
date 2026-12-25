# 复用索引 · 2026-12-25

前两列为检索标签和上游，第三列是本库拟做的验证，不代表上游保证。R 为读取 README 开头（最多40行）及 blob 摘要前缀，M 为仓库元数据。许可链接仅发现文件及抽看开头，未判定可分发。所有条目默认候选，包括软件、数据、研究和反例。

领域 | 来源 | 用途与反例 | 证据 | 许可线索
---|---|---|---|---
底图 | [mozman/ezdxf](https://github.com/mozman/ezdxf) | DXF块旋转与坐标往返｜嵌套块和非等比缩放另测 | [R bddd26af7d](https://github.com/mozman/ezdxf/blob/master/README.md) | [查原件](https://github.com/mozman/ezdxf/blob/master/LICENSE)
底图 | [pyproj4/pyproj](https://github.com/pyproj4/pyproj) | 坐标转换｜控制点复核轴序 | [R 9f9e44cbfa](https://github.com/pyproj4/pyproj/blob/main/README.md) | 待查
底图 | [libgeos/geos](https://github.com/libgeos/geos) | 多边形距离相交｜贴边和穿插分开 | [R f50da27601](https://github.com/libgeos/geos/blob/main/README.md) | 待查
底图 | [shapely/shapely](https://github.com/shapely/shapely) | 建筑间距红线停车｜同测面积与距离 | [R 2b0a7fe531](https://github.com/shapely/shapely/blob/main/README.rst) | [查原件](https://github.com/shapely/shapely/blob/main/LICENSE.txt)
底图 | [OSGeo/gdal](https://github.com/OSGeo/gdal) | GIS场地底图｜核坐标系及单位 | [R b76a3c4f35](https://github.com/OSGeo/gdal/blob/master/README.md) | 待查
方案 | [networkx/networkx](https://github.com/networkx/networkx) | 道路连通和工艺路径｜有路径不保证车能转弯 | [R 44048ec5f9](https://github.com/networkx/networkx/blob/main/README.rst) | 待查
底图 | [geopandas/geopandas](https://github.com/geopandas/geopandas) | 用地批量空间连接｜交叠面积去重 | [R 2c9c83bdaf](https://github.com/geopandas/geopandas/blob/main/README.md) | 待查
方案 | [google/or-tools](https://github.com/google/or-tools) | 停车候选与冲突对选择｜先建冲突表再求解 | [R 37cab24c9a](https://github.com/google/or-tools/blob/main/README.md) | [查原件](https://github.com/google/or-tools/blob/main/LICENSE)
方案 | [the-dual-space/pymoo](https://github.com/the-dual-space/pymoo) | 多目标方案比较｜不允许硬约束被分数抵消 | [R e07ce9dc99](https://github.com/the-dual-space/pymoo/blob/main/README.rst) | 待查
交通 | [theoruigrok/vehicle-swepth-path-expert](https://github.com/theoruigrok/vehicle-swepth-path-expert) | 车辆扫掠检索噪声｜说明偏服务介绍，暂不引入 | [R 597f287b90](https://github.com/theoruigrok/vehicle-swepth-path-expert/blob/main/README.md) | 待查
交通 | [CommonRoad/commonroad-drivability-checker](https://github.com/CommonRoad/commonroad-drivability-checker) | 车辆轨迹碰撞｜注意弃用通知和车型 | [R 99cc727546](https://github.com/CommonRoad/commonroad-drivability-checker/blob/master/README.md) | 待查
交通 | [AtsushiSakai/PythonRobotics](https://github.com/AtsushiSakai/PythonRobotics) | 运动规划倒车｜用实际轴距校准 | [R 1a5c07f290](https://github.com/AtsushiSakai/PythonRobotics/blob/master/README.md) | 待查
交通 | [CS-Twain/truck-turning-study](https://github.com/CS-Twain/truck-turning-study) | 货车直角转弯研究｜借宽度扫描法，勿照搬车型 | [R 8a4a65d27e](https://github.com/CS-Twain/truck-turning-study/blob/main/README.md) | 待查
方案 | [scipy/scipy](https://github.com/scipy/scipy) | 优化与空间索引｜与小规模穷举比较 | [R dc9b6d920f](https://github.com/scipy/scipy/blob/main/README.rst) | 待查
交通 | [tengj19870521-cell/vehicle-path-cn](https://github.com/tengj19870521-cell/vehicle-path-cn) | SketchUp车辆扫掠｜先核授权与独立轨迹再装插件 | [R 64a4180d76](https://github.com/tengj19870521-cell/vehicle-path-cn/blob/main/README.md) | 待查
平面 | [DrZiji/VecFloorSeg](https://github.com/DrZiji/VecFloorSeg) | 矢量平面分割｜厂房样本单测 | [R 0355bdada1](https://github.com/DrZiji/VecFloorSeg/blob/master/README.md) | 待查
交通 | [eclipse-sumo/sumo](https://github.com/eclipse-sumo/sumo) | 园区车流仿真｜不代替月台倒车 | [R 3b5ba37727](https://github.com/eclipse-sumo/sumo/blob/main/README.md) | 待查
模型 | [xBimTeam/XbimEssentials](https://github.com/xBimTeam/XbimEssentials) | .NET IFC交换｜重开检查属性 | [R a8d4d6dcde](https://github.com/xBimTeam/XbimEssentials/blob/master/README.md) | 待查
平面 | [art-programmer/FloorNet](https://github.com/art-programmer/FloorNet) | 点云平面重建｜遮挡区域设未知 | [R f1a8b2dfb8](https://github.com/art-programmer/FloorNet/blob/master/README.md) | 待查
模型 | [IfcOpenShell/IfcOpenShell](https://github.com/IfcOpenShell/IfcOpenShell) | IFC实体和属性审查｜先做单层往返 | [R e21f8f9a3d](https://github.com/IfcOpenShell/IfcOpenShell/blob/v0.9.0/README.md) | 待查
模型 | [buildingSMART/IDS](https://github.com/buildingSMART/IDS) | IDS交付信息要求｜信息齐全不证明几何通过 | [R a2927365a0](https://github.com/buildingSMART/IDS/blob/development/README.md) | [查原件](https://github.com/buildingSMART/IDS/blob/development/LICENSE.md)
平面 | [CubiCasa/CubiCasa5k](https://github.com/CubiCasa/CubiCasa5k) | 平面数据与识别｜住宅数据迁移风险 | [R 0635c48a1a](https://github.com/CubiCasa/CubiCasa5k/blob/master/README.md) | 待查
模型 | [CadQuery/cadquery](https://github.com/CadQuery/cadquery) | 参数化构件建模｜改参后核拓扑 | [R 090c351451](https://github.com/CadQuery/cadquery/blob/master/README.md) | 待查
模型 | [SketchUp/htmldialog-examples](https://github.com/SketchUp/htmldialog-examples) | SketchUp对话框交互｜预览取消不改原件 | [R 97d9f0bb46](https://github.com/SketchUp/htmldialog-examples/blob/main/README.md) | 待查
模型 | [FreeCAD/FreeCAD](https://github.com/FreeCAD/FreeCAD) | 参数化实体编辑｜换尺寸后检查引用 | [R 243cb03cb7](https://github.com/FreeCAD/FreeCAD/blob/main/README.md) | 待查
模型 | [SketchUp/sketchup-ruby-api-tutorials](https://github.com/SketchUp/sketchup-ruby-api-tutorials) | SketchUp成组爆炸｜保世界变换与实例 | [R 63206267c4](https://github.com/SketchUp/sketchup-ruby-api-tutorials/blob/main/README.md) | 待查
立面 | [wbw520/RTFP](https://github.com/wbw520/RTFP) | 立面分割与线约束｜遮挡窗不补成事实 | [R ec413f2b54](https://github.com/wbw520/RTFP/blob/master/README.md) | 待查
模型 | [specklesystems/speckle-sharp](https://github.com/specklesystems/speckle-sharp) | 模型同步旧连接器｜Legacy仅研究接口 | [R a43d2fafa0](https://github.com/specklesystems/speckle-sharp/blob/main/README.md) | 待查
立面 | [liuhantang/DeepFacade](https://github.com/liuhantang/DeepFacade) | 立面对称分割｜不对称入口单测 | [R 4e1eb8154b](https://github.com/liuhantang/DeepFacade/blob/master/README.md) | 待查
立面 | [facebookresearch/sam2](https://github.com/facebookresearch/sam2) | 实例分割和遮挡｜掩膜没有构件语义 | [R 85a7eb958b](https://github.com/facebookresearch/sam2/blob/main/README.md) | [查原件](https://github.com/facebookresearch/sam2/blob/main/LICENSE)
立面 | [cartosquare/FacadeParsing](https://github.com/cartosquare/FacadeParsing) | 立面解析线索｜未读取说明 | M | 待查
立面 | [open-mmlab/mmsegmentation](https://github.com/open-mmlab/mmsegmentation) | 语义分割基线｜保留未知类别 | [R 79ecdb7111](https://github.com/open-mmlab/mmsegmentation/blob/main/README.md) | 待查
环境 | [ladybug-tools/ladybug](https://github.com/ladybug-tools/ladybug) | 日照气象｜核地点时区 | [R d74e9d8fe9](https://github.com/ladybug-tools/ladybug/blob/master/README.md) | 待查
立面 | [colmap/colmap](https://github.com/colmap/colmap) | 多视图重建｜相机覆盖与尺度 | [R a57e8a6224](https://github.com/colmap/colmap/blob/main/README.md) | 待查
立面 | [opencv/opencv](https://github.com/opencv/opencv) | 透视纠正和线检测｜斜拍基准对照 | [R c8ed8b32e0](https://github.com/opencv/opencv/blob/5.x/README.md) | 待查
立面 | [DepthAnything/Depth-Anything-V2](https://github.com/DepthAnything/Depth-Anything-V2) | 单目深度｜检查权重许可与尺度 | [R c3bb68dd1b](https://github.com/DepthAnything/Depth-Anything-V2/blob/main/README.md) | [查原件](https://github.com/DepthAnything/Depth-Anything-V2/blob/main/LICENSE)
环境 | [ladybug-tools/honeybee-radiance](https://github.com/ladybug-tools/honeybee-radiance) | 采光模拟｜固定天空与传感网格 | [R 9962379309](https://github.com/ladybug-tools/honeybee-radiance/blob/master/README.md) | 待查
环境 | [ladybug-tools/honeybee](https://github.com/ladybug-tools/honeybee) | 环境模型｜房间闭合与边界核验 | [R af2c342a55](https://github.com/ladybug-tools/honeybee/blob/master/README.md) | 待查
工程 | [pydantic/pydantic](https://github.com/pydantic/pydantic) | 模型结构化输入｜单位与类型严格校验 | [R 2c2b16fcce](https://github.com/pydantic/pydantic/blob/main/README.md) | 待查
工程 | [python-jsonschema/jsonschema](https://github.com/python-jsonschema/jsonschema) | JSON契约｜空集合字段缺失拦截 | [R 29381f41ee](https://github.com/python-jsonschema/jsonschema/blob/main/README.rst) | 待查
环境 | [NatLabRockies/EnergyPlus](https://github.com/NatLabRockies/EnergyPlus) | 能耗模拟｜缺运行表不出结论 | [R a50cfbed57](https://github.com/NatLabRockies/EnergyPlus/blob/develop/README.md) | 待查
工程 | [pre-commit/pre-commit](https://github.com/pre-commit/pre-commit) | 提交前检查｜服务端仍需独立复测 | [R 0c81a78903](https://github.com/pre-commit/pre-commit/blob/main/README.md) | 待查
工程 | [pydoit/doit](https://github.com/pydoit/doit) | 增量构建缓存｜输入输出和规则变化触发 | [R 6f5848f9d4](https://github.com/pydoit/doit/blob/master/README.rst) | [查原件](https://github.com/pydoit/doit/blob/master/LICENSE)
工程 | [HypothesisWorks/hypothesis](https://github.com/HypothesisWorks/hypothesis) | 性质测试｜随机旋转与平移不变性 | [R d59d279189](https://github.com/HypothesisWorks/hypothesis/blob/master/README.md) | [查原件](https://github.com/HypothesisWorks/hypothesis/blob/master/LICENSE.txt)
工程 | [pytest-dev/pytest](https://github.com/pytest-dev/pytest) | 回归测试｜失败样本参数化 | [R ae990f45cc](https://github.com/pytest-dev/pytest/blob/main/README.rst) | 待查
工程 | [treeverse/dvc](https://github.com/treeverse/dvc) | 数据版本与缓存｜外部存储权限另核 | [R 76cb7a5738](https://github.com/treeverse/dvc/blob/main/README.rst) | 待查
工程 | [open-policy-agent/opa](https://github.com/open-policy-agent/opa) | 策略规则｜无规则时禁止默认通过 | [R 860399b5b7](https://github.com/open-policy-agent/opa/blob/main/README.md) | 待查
工程 | [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) | 跨模型提示词评测｜同输入换模型盲测 | [R 2a56017c26](https://github.com/promptfoo/promptfoo/blob/main/README.md) | [查原件](https://github.com/promptfoo/promptfoo/blob/main/LICENSE)
跨域 | [Breakthrough/PySceneDetect](https://github.com/Breakthrough/PySceneDetect) | 视频切镜｜淡入淡出人工抽验 | [R 496afba8e5](https://github.com/Breakthrough/PySceneDetect/blob/main/README.md) | 待查
跨域 | [FFmpeg/FFmpeg](https://github.com/FFmpeg/FFmpeg) | 音视频转码｜音画时基回读 | [R 969e9ae2ae](https://github.com/FFmpeg/FFmpeg/blob/master/README.md) | 待查
跨域 | [pymupdf/PyMuPDF](https://github.com/pymupdf/PyMuPDF) | PDF解析｜扫描件分流与许可检查 | [R c0eafc5a84](https://github.com/pymupdf/PyMuPDF/blob/main/README.md) | 待查
跨域 | [microsoft/playwright](https://github.com/microsoft/playwright) | 网页交互回归｜移动端撤销与复位 | [R 004d25f337](https://github.com/microsoft/playwright/blob/main/README.md) | [查原件](https://github.com/microsoft/playwright/blob/main/LICENSE)
模型 | [mikedh/trimesh](https://github.com/mikedh/trimesh) | 网格构件检查｜单位及非封闭面 | [R 36f5bc874c](https://github.com/mikedh/trimesh/blob/main/README.md) | 待查
环境 | [ladybug-tools/lbt-grasshopper](https://github.com/ladybug-tools/lbt-grasshopper) | Grasshopper环境接口｜与相同输入交叉对照 | [R 1e80a09314](https://github.com/ladybug-tools/lbt-grasshopper/blob/master/README.md) | 待查
工程 | [mlflow/mlflow](https://github.com/mlflow/mlflow) | 实验记录｜记录模型版本耗时与费用 | [R af43ac46e5](https://github.com/mlflow/mlflow/blob/master/README.md) | 待查
模型 | [blender/blender](https://github.com/blender/blender) | 场景渲染爆炸图｜原模型变换复位 | [R b84e8622c8](https://github.com/blender/blender/blob/main/README.md) | 待查
模型 | [PixarAnimationStudios/OpenUSD](https://github.com/PixarAnimationStudios/OpenUSD) | 场景分层协作｜核引用路径 | [R c7e68ca9c4](https://github.com/PixarAnimationStudios/OpenUSD/blob/dev/README.md) | 待查
工程 | [astral-sh/uv](https://github.com/astral-sh/uv) | Python环境锁定｜干净机器重装 | [R 66caaf9ccc](https://github.com/astral-sh/uv/blob/main/README.md) | 待查

## 跨平台选题与复现实验

检索到的课程、视频和帖子为检索线索，未逐课观看。第三列是我们的实验设计，技术判定回到官方资料和实测。旧课程不作为现行条文依据。

平台 | 线索 | 复现切口 | 证据 | 权利
---|---|---|---|---
知乎 | [如何利用 rhino 插件 grasshopper 做出住宅规划强排？](https://www.zhihu.com/tardis/bd/ans/367778888) | 强排策略对照同一红线 | 线索 | 仅索引
B站 | [grasshopper生成随机排孔插件使用教程及介绍。参数化控制。_哔哩哔哩_bilibili](https://www.bilibili.com/video/BV1hz4y1T7bD/) | 排孔密度与边缘留量 | 线索 | 仅索引
B站 | [11.7_Grasshopper_参数化折面板设计_哔哩哔哩_bilibili](https://www.bilibili.com/video/BV1qMrBYjExo/) | 折板转角与展开 | 线索 | 仅索引
YouTube | [Daylighting in LBTools: Point-in-Time Grid Based Analysis - YouTu](https://www.youtube.com/watch?v=2a8JJbgXOYs) | 采光固定网格对照 | 线索 | 仅索引
YouTube | [Daylighting in LBTools: Custom Materials - YouTube](https://www.youtube.com/watch?v=n3x9cK2kxsA) | 材质反射参数单变量 | 线索 | 仅索引
官方文档 | [IfcTester - IfcOpenShell 0.9.0post1 documentation](https://docs.ifcopenshell.org/ifctester.html) | IFC缺属性反例 | 线索 | 仅索引
MIT | [Introduction to Shape Grammars I · Architecture · MIT OpenCourseW](https://ocw.mit.edu/courses/4-540-introduction-to-shape-grammars-i-fall-2018/) | 立面形状语法与替换次序 | 线索 | 仅索引
学堂在线 | [Grasshopper参数化设计与建模（2018秋）-学堂在线-精品中文慕课(mooc)平台](https://v1-www.xuetangx.com/courses/course-v1%3ATsinghuaX%2BGrasshopper101%2BT3/about) | 参数化依赖树 | 线索 | 仅索引
中国大学MOOC | [BIM技术创新设计_南京工业大学_中国大学MOOC(慕课)](https://www.icourse163.org/course/NJTECH-1449478163?tid=1449915443) | BIM对象交接 | 线索 | 仅索引
McNeel | [Parking and Building Massing Generative Design Graph - Grasshoppe](https://discourse.mcneel.com/t/parking-and-building-massing-generative-design-graph/146488) | 体量变化联动停车数量 | 线索 | 仅索引
McNeel | [Parking Lots Generator 2.0 - Gallery - McNeel Forum](https://discourse.mcneel.com/t/parking-lots-generator-2-0/148270) | 异形停车区排布基准 | 线索 | 仅索引
McNeel | [Parking Solver and simulation for the turning radius of a bus - G](https://discourse.mcneel.com/t/parking-solver-and-simulation-for-the-turning-radius-of-a-bus/202733) | 公交转弯反例 | 线索 | 仅索引
OSArch | [IfcTester - Error on IDS with classification system — OSArch](https://community.osarch.org/discussion/1503/ifctester-error-on-ids-with-classification-system) | 分类系统缺失的规则误判 | 线索 | 仅索引
SketchUp | [Exploding question - Ruby API - SketchUp Community](https://forums.sketchup.com/t/exploding-question/106108) | 嵌套组件爆炸复位 | 线索 | 仅索引
OSArch | [Continuous Integration in IFC Git repositories using IDS and vali](https://community.osarch.org/discussion/3175/continuous-integration-in-ifc-git-repositories-using-ids-and-validation) | IFC提交时校验信息完整度 | 线索 | 仅索引
AutodeskUniversity | [Vehicle Tracking—Fully Understand What Is Possible · Autodesk Uni](https://www.autodesk.com/autodesk-university/class/Vehicle-Tracking-Fully-Understand-What-Possible-2015) | 路口车辆扫掠 | 线索 | 仅索引
AutodeskUniversity | [Integrate Vehicle Tracking into Your Workflow · Autodesk Universi](https://www.autodesk.com/autodesk-university/class/Integrate-Vehicle-Tracking-Your-Workflow-2016) | 车辆轨迹嵌入改图流程 | 线索 | 仅索引
GitHub讨论 | [Flattening Nested Blocks: A Simple Guide · mozman ezdxf · Discuss](https://github.com/mozman/ezdxf/discussions/914) | 嵌套块坐标复现 | 线索 | 仅索引
官方文档 | [shapely.intersects — Shapely 2.2.0 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.intersects.html) | 相交包含触边需附加面积测试 | 线索 | 仅索引

## 第二批 · 本地执行、模型接口、项目反馈

领域 | 来源 | 用途与反例 | 证据 | 许可线索
---|---|---|---|---
增量任务 | [snakemake/snakemake](https://github.com/snakemake/snakemake) | DAG缺产物重跑 | R 0a47a192bf | 待查
任务编排 | [dagster-io/dagster](https://github.com/dagster-io/dagster) | 资产依赖与局部重算 | R cfde4bc118 | 待查
AI审核 | [pydantic/pydantic-ai](https://github.com/pydantic/pydantic-ai) | 结构化工具返回 | R 785c5e91fa | 待查
结构化输出 | [dottxt-ai/outlines](https://github.com/dottxt-ai/outlines) | 本地模型约束JSON | R ff9a075f31 | 待查
输入验证 | [guardrails-ai/guardrails](https://github.com/guardrails-ai/guardrails) | 错误参数拒收 | R ad2b492d82 | 待查
成本追踪 | [langfuse/langfuse](https://github.com/langfuse/langfuse) | 样本脱敏及自托管 | R 69740e1cd8 | 待查
模型切换 | [simonw/llm](https://github.com/simonw/llm) | 同请求跨模型复核 | R 5f246f21fd | 待查
本地模型 | [ollama/ollama](https://github.com/ollama/ollama) | 离线审核与资源占用 | R 2a7dd787dc | 待查
工具调用 | [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) | 只开放白名单接口 | R dfabb81b6f | 待查
BIM问题 | [buildingSMART/BCF-XML](https://github.com/buildingSMART/BCF-XML) | 视点与问题单关联 | R 4aede18ed5 | 待查
模型交换 | [specklesystems/specklepy](https://github.com/specklesystems/specklepy) | 核对构件身份 | R 06bcc212bc | 待查
参数化几何 | [compas-dev/compas](https://github.com/compas-dev/compas) | 坐标系往返 | R 472eb8da11 | 待查
场地 | [OSMBuildings/OSMBuildings](https://github.com/OSMBuildings/OSMBuildings) | 周边体量与实测偏差 | R 3f29e97b46 | 待查
园区 | [ladybug-tools/dragonfly-core](https://github.com/ladybug-tools/dragonfly-core) | 街区体量到环境模型 | R ab465564f0 | 待查
场地 | [QGIS/QGIS](https://github.com/QGIS/QGIS) | 坐标和用地叠合 | R 6b31e11f09 | 待查
