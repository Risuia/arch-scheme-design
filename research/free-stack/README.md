> 历史研究归档。所述本地程序、第三方包及附件只按本次公开目录提供，命令示例需要另备上游环境。

# FREE STACK V0.1 — 免费开源建筑工作接入包
固定上游 OpenConstructionDesign v1.7.6（AGPL-3.0-only），不自研几何、BIM或审图引擎。原样本、schema、许可证均与上游Git blob一致。仅新增薄调用脚本。
## 实际使用
Windows：从 https://github.com/datadrivenconstruction/OpenConstructionDesign/releases/tag/v1.7.6 核验并取得官方包，或显式运行 setup.ps1（仅下载、校验发行SHA256、解压；不执行二进制）。发布包未签名，摘要不证明安全，不绕过系统安全策略。确认可信后运行 run-brief.ps1。默认用上游住宅样本，目标输出 candidate.ddc、candidate.ifc、candidate.pdf、candidate.xlsx 和日志；真实任务传 -Brief 与新 -Out，已有结果不覆盖。Linux/macOS（Mac为beta）使用上游命令：
```sh
ddc gen --brief upstream/brief.de-residential.json --out candidate.ddc --json
ddc info candidate.ddc --verify --json
ddc open candidate.ddc --auto-sheets --export ifc4 candidate.ifc --export pdf candidate.pdf --export xlsx candidate.xlsx --json
ddc check candidate.ddc --json
```
上述无AI、无付费API。自动图纸为各层平面，不是成套施工图。一次投料代理读AGENTS.md及input/，按原schema整理brief，直接调用上游CLI；现有本地代理或Ollama可选，模型硬件与工具能力另核。原件不上传。CLI源码已核四模板（住宅、集合住宅、办公、学校），地块多边形、退界、地下层不直接实现，需看unsupported/derived报告；不能把这些字段写入JSON就当解决。GUI MCP要求Apply，不能承诺无人值守。
## 后续接入的现成免费能力
- Blender+Bonsai+IfcOpenShell：https://bonsaibim.org/ 与 https://github.com/IfcOpenShell/IfcOpenShell ，独立IFC编辑、详细出图、数量和检查。
- Show2Instruct/bonsai-mcp：https://github.com/Show2Instruct/bonsai-mcp ，MIT，本地桥，实际查询、截图、编辑、保存；需Blender/Bonsai/uv，任意Python权限不可暴露公网。
- ProfRino/bonsai-bim-skills：https://github.com/ProfRino/bonsai-bim-skills ，7组构件、轴网、图纸经验；实际README已读，许可及安装待核。
- FreeCAD BIM agent：https://github.com/ascriba/freecad-bim-agent ，备选，未实测及核许可。FloorPlanner：https://github.com/pjm4github/FloorPlanner ，MIT，住宅平面与宏，英制偏向。
- QGIS、ezdxf、Ollama：免费场地/底图/本地推理，不假设自动理解原图或中国规范。
## 证据
上游 v1.7.6 的 args.rs、gen.rs、export.rs、ai.rs、ai_profile.rs、app/link/gen.rs 与发行工作流已读取；样本blob 0b7a8dba34224c8d64ea22de1833c37c3297a018、schema 343ce90423cfae8080372737d7b7634c5aff40ea、许可证 be3f7b28e564e7dd05eaf59d64adba1a4065ac0e 均已回读一致。本轮Linux容器git ls-remote实际DNS失败，无PowerShell/FreeCAD/Blender/IfcOpenShell，尚未下载运行二进制；未买软件、未调用付费API、未触发计费不明的Actions。实际模型尚未生成。首个验收是官方样本在合法本地环境产生非空四文件、真实重开、查看图纸与日志，再验证参数修改联动；真实三输入贯通及中国专业审查另行验证。不把脚本存在冒充成功。


## 优先读取真实经验（2026-12-15）
[上游实战与避错](上游实战与避错.md)：已取得实际发布/CI日志、作者踩坑记录、上游原版构件与出图helper、两套例程和许可证，均保留原件。生成器CI有0项漏洞；先原样本，后MCP，避免重复试错。

## ROUND03｜当前首选工作入口
[生产衔接与新上游证据](ROUND03_生产衔接.md) · [IfcSheet原生命令](ifcsheet-command.md)。重新分流：已有IFC直接出图、已有底图走Bonsai、新建先场地；DDC不再是所有项目的前置。已实际核对上游出图CI、IFC样本静态实体及WASM声明一致性，未独立运行。PlanX土耳其规划默认值和CAD识别研究样本不能冒充中国真实工程。

## 当前优先：直接采用现成整套产品
[现成整套优先](现成整套优先.md) 覆盖此前默认逐模块安装的顺序。先BimDown原版样本及agent skill（本目录upstream/bimdown/），国内住宅深化另核AI-CAD；Massing待安全版本通过后使用。先实际成果，只有明确缺口才接已有模块，不再扩大工具清单或自研。

## ROUND04—06｜线上已验证的连续生产链（最新）
[原版工具实测](ROUND04_线上原版实测.md) · [两种方案比选](ROUND05_方案比选实测.md) · [平立剖与三维关联](ROUND06_平立剖三维关联实测.md) · [全链路项目雷达](建筑方案全链路项目雷达.md)。现有线上工具已实际生成平面、两案模型、四立面和截面，完成高度变化及GLB/DXF回读；非专业BIM或完整工程。当前可复跑源位于 round06/，历史本地部署和冻结成果不覆盖。

## ROUND07｜设计质量研究进展
[环境反馈与立面推敲](ROUND07_环境反馈与立面推敲.md)：两案太阳几何、南向遮阳与东西向失败反例、模型及数量回读均已在线实测，源码逐字节保存。尚缺真实环境和专业仿真。

## ROUND08｜真实使用场景与空间优化（最新）
[使用场景与空间优化](ROUND08_使用场景与空间优化.md)：从大郊亭和徐田村真实案例提取分时运营、独立入口机制；继承A/B两案，按16座活动、晚间权限与家具通行分析生成A2，实际DXF/GLB及路线复验。路线表及敏感性数据已同步，完整程序和模型在聊天成果包；非消防或无障碍认证。

## ROUND09｜公共界面与灰空间（最新）
[公共界面与灰空间](ROUND09_公共界面与灰空间.md) · [实测数据](round09/comparison.csv) · 可恢复实际源码（历史附件，公开版未附）。A2基础上比较A3门廊与A4共享廊，均实际生成、回读GLB/DXF。完整输入与模型留聊天ZIP，远端同步源码及数据。下一阶段转向真实独立项目迁移验证，不再无限深化假设小样。

## ROUND10｜真实项目迁移与专业接口（最新）
[真实档案及运行记录](ROUND10_真实项目迁移与专业接口.md) · 场地和灯具数据（历史附件，公开版未附） · IES核验（历史附件，公开版未附）。原场景、配置、实际运行适配已逐字节核验。首次以真实项目多阶段交接、用途版本与专业数据为验证对象；原完整场地/图纸及Radiance未能运行。