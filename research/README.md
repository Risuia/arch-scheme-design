# 方案研究与复验 · 2026-12-18
[当前接续](WorkBuddy-R16.md) · [主库流程](../docs/02-执行流程.md)

本批公开建筑研究文本、自有几何脚本及部分合成数据。文中“已生成”“已入库”等记录对应当时的研究环境，原工程、完整模型、第三方代码及其本地安装包未随本次发布。引用项目沿用各自许可。历史工具状态、版本、法规和服务能力须按本次环境复核。
## 按问题取用
- 先核任务与反证，再读阶段交付与可用宿主。无真实场地时仅做合成验证。
- 从仓库根目录在有 Shapely 2.x 的环境运行 `python research/massing_probe.py`。本次使用 2.2.0 复验，占地均为 2400 平方米，保留区相交依次为 600、240、0 平方米。三组反例通过。没有重新运行其他专业软件。
- 比选请结合 ROUND08 与 ROUND09。A3 和 A4 覆盖前场都为 15 平方米，但屋盖投影分别为 17.04 和 60 平方米。进一步比较夏季遮阴、投入和座椅需求，勿按覆盖面积单独排序。
## 公开资料清单
- [ROUND01.md](ROUND01.md)
- [WorkBuddy-R16.md](WorkBuddy-R16.md)
- [free-stack/README.md](free-stack/README.md)
- [free-stack/ROUND03_生产衔接.md](free-stack/ROUND03_生产衔接.md)
- [free-stack/ROUND04_线上原版实测.md](free-stack/ROUND04_线上原版实测.md)
- [free-stack/ROUND05_方案比选实测.md](free-stack/ROUND05_方案比选实测.md)
- [free-stack/ROUND06_平立剖三维关联实测.md](free-stack/ROUND06_平立剖三维关联实测.md)
- [free-stack/ROUND07_环境反馈与立面推敲.md](free-stack/ROUND07_环境反馈与立面推敲.md)
- [free-stack/ROUND08_使用场景与空间优化.md](free-stack/ROUND08_使用场景与空间优化.md)
- [free-stack/ROUND09_公共界面与灰空间.md](free-stack/ROUND09_公共界面与灰空间.md)
- [free-stack/ROUND10_真实项目迁移与专业接口.md](free-stack/ROUND10_真实项目迁移与专业接口.md)
- [free-stack/ifcsheet-command.md](free-stack/ifcsheet-command.md)
- [free-stack/round06/independent-check.json](free-stack/round06/independent-check.json)
- [free-stack/round08/route-comparison.csv](free-stack/round08/route-comparison.csv)
- [free-stack/round08/sensitivity.csv](free-stack/round08/sensitivity.csv)
- [free-stack/round09/comparison.csv](free-stack/round09/comparison.csv)
- [free-stack/上游实战与避错.md](free-stack/上游实战与避错.md)
- [free-stack/建筑方案全链路项目雷达.md](free-stack/建筑方案全链路项目雷达.md)
- [free-stack/现成整套优先.md](free-stack/现成整套优先.md)
- [massing_probe.py](massing_probe.py)
- [massing_probe_result.md](massing_probe_result.md)
- [tools/README.md](tools/README.md)
- [一次投料自动执行.md](一次投料自动执行.md)
- [三输入到工程交付.md](三输入到工程交付.md)
- [三阶段生产工具链.md](三阶段生产工具链.md)
- [启动任务.txt](启动任务.txt)
