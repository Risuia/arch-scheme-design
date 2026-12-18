# ROUND03｜以真实交付倒推生产衔接（2026-12-15）
继承上游实战与避错及FREE STACK。免费、可商用许可核验、原生工具优先；不重写建筑引擎。改为分段可独立验收，而不是所有项目强制通过一个生成器。此轮没有原生软件运行条件，证据来自真实上游日志、源码及实际读取的IFC原件。没有生成本机施工图。

## A. 先打通已有模型到图纸（主线，减少最大重复劳动）
IfcSheet 原作者项目 https://github.com/BIMvoice/ifc-sheet ，固定提交 8f44fd45dc5278212d8dca863e302c04925a579b，MPL-2.0。它不负责建筑设计或结构建模。可由Bonsai原生IFC直接输入，DDC仅在确实需要模板且通过独立测试时采用，不作为必要前置。源文档：
- docs/guide/ifcsheet-cli.md blob 5704833494cccd8eed532e03954d7e4b027aef12
- docs/guide/ifcsheet-mcp.md blob 4d16cb087c2b1937b49d537d022c8b6a13d406e9
- docs/guide/offline.md blob 60be4748ab111c2d64e6057084b3a08b2f9b7550
上游CI https://github.com/BIMvoice/ifc-sheet/actions/runs/48584288798 ，job 149286595316：实际回读日志，2342 passed /114 skipped（该测试汇总块，并非所有软件功能均通过）；打包独立安装及出图10/10，无跳过。实际测试在空目录安装一个tarball，CLI写PDF和每张DXF，库接口一调用出图；非当前环境运行。上游现成测试入口 scripts/pack-ifcsheet.install.test.mjs（CI命令已核）。本次查询Actions artifacts返回空，不能声称已取得可执行包。
已实际通过GitHub读取上游固定样本 apps/viewer/src/test/__fixtures__/AC20-FZK-Haus.ifc，blob 7eb648fcf82dde9d5cc0a2fa1b5dcbbb7985cda7，文本2526544字符，IFC4且有结束标记。逐行实体声明计数44249，包括2层、7空间、13 IFCWALLSTANDARDCASE、5门、11窗、4板、17开洞关系、16填充关系。此为静态读取而非IFC几何/规范解析；不上传样本副本（单独样本许可未核）。原作者示例预期4张图、每层平面+四立面+两剖面、4个DXF及原IFC组成6文件交付ZIP。不能预设任何建筑必然4张图或房间数量与所有统计口径一致。
使用原作者的Windows友好WASM预编译路线，不装Rust：Node >=22.13，pnpm 10.8.1，原锁文件。预编译分支当前固定提交048e92d6ca089e5142d50d21863174db76f80a1f 的manifest指向源码 b3286d5e90076e8a9458360d2be2eb1cd82f32da；它与固定CLI提交的 ifc-lite.d.ts Git blob均 e3bea8c34551e9f9ce35be25a6b376423762b7d3，类型声明相同但非同一源码提交，不能保证二进制行为完全相同。使用官方脚本校验摘要与接口；不强制绕过其不匹配检查。参考[原生执行命令](ifcsheet-command.md)。
验收：先check（材料缺项等可降级输出，不能把1一律判软件崩溃），后build（新目录），check-drawings --annotate --fail-on error（否则即使有错也返回0）。PDF/DXF/ZIP真实生成后核页面比例、文字、线宽、图签、楼层视图及原IFC未变；不把零排版错误当建筑合规。--fix只能用于有项目副本的非--annotate调用，安全修复类型有限；未消除的错误须保留。CLI没有自动调用中国标准，不能用罗马尼亚PAC或德国制图模板代替；模板规则可复用，中文字体、线型、图签、图集及详图需验证。先验证现有IFC再衔接AI，避免生成器故障挡住出图模块。

## B. 真实场地、既有图纸：按输入分流
PlanX Settlement v0.5.16，GitHub固定 b9cd03bf033b276fdc586c03f7dfcd45ac026408，GPL-3.0-or-later，QGIS 3.28+（优先核3.40/3.44 LTR），作者已迁移维护至 https://gitlab.com/geophilo1/planx_yerlesim_plani_arac_seti 。官方插件 https://plugins.qgis.org/plugins/planx_yerlesim_plani_arac_seti/ 。已实读metadata、provider、FAR、detached、optimizer、parking源码；真实provider id=planx_yerlesim，FAR算法name=3_1_emsal_ada。Processing可用原生模型设计器/批处理，先由qgis_process plugins/list/help核目标环境实际可用算法及字段，不猜全套参数。输入必须是有合法尺度的投影坐标（米），而不是经纬度直接buffer。已批准红线不走强制重新分地块。源FAR有默认退界5m、层高3.1m、最小宽9m等；源detached有平均退界fallback，停车默认尺寸也仅软件参数。必须以实际项目条件替换并做独立边界核验，严禁把土耳其参数视作中国法定值。源图层输出是GIS geometry，不是IFC建筑、不是消防车道/竖向/人防校核。尚未运行QGIS或实际转Bonsai。
SiteForm固定 be9b797345e695630318c66b5245657738767b9b，AGPLv3，依赖Hermes 0.22.7+。适合已经有可量测规划PDF的概念模型；作者要求标定尺度、确认轮廓和高度，不能自动确定这些信息。保留为特殊输入备选，不再为此新增Hermes依赖。
既有图纸翻模：
- 优先原生DXF图层和真实尺寸，已有ezdxf只读审计；天正代理和DWG不强行解析。单图不可推断真实楼高、结构。
- https://github.com/ZOdiaKTN/dwg2ifc 固定3d3f2f59c41c2db2a9202a9fb81f01c4f02c8be2；明确单层直角墙、需映射图层，95%为目标未在实际数据达成，README许可占位；不纳入免费生产。
- https://github.com/pj1840/floorplan2ifc 固定71592528e7be3a4c1069ebe94e7b8bc79ed74186；作者报告90张住宅样本约96%几何匹配，但使用神经网络及门宽标定，未证明中国图纸、真实绝对尺度或复杂楼层；研究候选，许可、权重与运行尚未核。
- NativeBIM https://featureboard.ai/nativebim/licensing/ 商业需付费，排除主线，不能因为免费教育密钥而纳入。
- Graph2Plan原README要求MATLAB运行后处理、旧依赖；非零成本优先。EBA及ModelMaker未取得独立许可证，不直接复制。PlanScript仅2D/JSON且未验可进IFC，保留线索而不是立即接入。
实际既有建筑任务先确认原始底图与轴网，使用Bonsai原构件helpers按确认坐标生成原生IFC，再与原图叠合检查。暂不存在本轮已验证的自动CAD识别→语义BIM路径，明确留为缺口。

## C. 方案到初设：避免反复建模
Bonsai原作者已验证的4×6房间、10×20办公、原helper仍是建模入口，见上游实战与避错。新查到OpenAEC Delft工作坊 https://github.com/OpenAEC-Foundation/Computational-Design-Day-Delft-March-2026 固定1fed963d204e4a8666b50ee18008e9a6b178c745，README声称61项技能；实读SETUP.md和bonsai-impl-drawing/SKILL.md；许可文件访问404，暂只链接，不复制。尤其其出图operator示例与ProfRino在参数及数据类型上有差异（例如add_drawing设置属性再调用与直接传参，DIMENSION Curve vs Mesh），不得将不同版本示例拼接执行；以实际Bonsai版本API和已验证helper为准。先原例程、再有目标尺寸的办公室、再场地约束，最后才接MCP。主模型 IFC、图纸生成只读IFC，保存阶段版本；不同时让DDC和Bonsai改同一文件。

## D. 一次投料任务的现实顺序
现有IFC直接走A；已有真实CAD/改造先核底图走B+C+A；新建先B（实际红线与条件）→可验证方案布局→C→A。可独立出图或调查的工作先执行。结构、消防、无障碍、机电、材料与详图依据及签发是尚未解决的工程问题，不假装自动化。CAD识别失败不反复让模型猜；使用明确坐标及原构件库，缺事实标待提资。每段通过后才验证文件衔接，最终以真实改动后图模表重新输出及人工总时长比较验收。
本轮新建原生CLI调用说明及本地复用入口，未安装软件/付费/触发Actions。容器Node22.16，已有ezdxf、Shapely、PyMuPDF，无QGIS/Blender/IfcOpenShell、pnpm；DNS查github/npm/PyPI失败；另一下载工具实际拒绝未能访问的DDC发布资产。不能承诺本机运行已通过。无需重复本轮网络失败，改在合法联网本地环境执行原版步骤。