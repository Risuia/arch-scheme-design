# ROUND07｜环境反馈驱动立面推敲（2026-12-15）
继承 [[ROUND06_平立剖三维关联实测]] 两个240㎡假设社区服务中心，不重新画平面、不安排本地部署。新增的是环境几何指标→遮阳设计→回读模型→重新比较，不是新的完整专业仿真引擎。
## 依据与实际执行
- 青岛参考坐标36.08N、120.38E取自UNGEGN https://ungegn.un.org/dashboard/cities/details?crM49=156&id=2297 ，仅假设研究背景，不是项目真实地址或气象站。x东y北，平坦34×26m场地，无周边建筑。
- 复用已安装pyswisseph 2.10.3.2（Swiss Ephemeris 2.10.03，Moshier），API https://www.astro.com/swisseph/swephprg.htm ；azalt从南向西的方位已转为真北顺时针。Gaia原sun-study脚本依赖缺失的pvlib，未实际运行，不安装新包。采用成熟太阳位置库而非自己写天文算法；借鉴ASHRAE SI Fenestration外遮阳投影法 https://handbook.ashrae.org/Handbooks/F21/SI/F21_Ch15_si.aspx 与Cornell https://es.aap.cornell.edu/ESCourseReader/sun-paths-shading.html 。Shapely2.1.2求有限板宽的投影相交，Trimesh4.11.1读取/生成模型，numpy2.3.5、matplotlib3.10.8。未付费、未新增Actions；Swiss Ephemeris库自身许可需在商业分发前核，不分发库二进制。
- 春分近似日、夏至、冬至08:00–18:00 CST，半小时中点；指标为未遮蔽开口面积×太阳方向法向分量的时间积分(m²·h)。它不是辐照量、日照时长、室内照度、制冷负荷或节能率。没有EPW、玻璃光热参数、周边遮挡、散射、反射、洞口侧壁或实测地形。
## 真实比较与设计修正
原模型A南窗9㎡、北12.45㎡、东西0，总21.45㎡；B南5.25、北9.75、东6.75、西8.25，总30㎡。外墙毛面积230.4/223.2㎡，玻璃开口占比9.31%/13.44%，不判断采光规范。
设研究目标（非规范）：目标朝向夏至积分降低≥65%、冬至保留≥75%。固定遮阳板超窗两侧各0.2m、底距窗顶0.2m，板厚0.12m只是模型表达。试0/0.6/0.9/1.2m，两案南窗0.6m均为最小通过的离散测试深度。南窗A夏至9.24→0.55、冬至57.83→54.24；B夏至5.39→0.55、冬至33.73→31.67。B东西向0.6/0.9/1.2m固定水平板均未达到自定双季目标，最深1.2m夏至东西积分40.76→15.42（降低约62.2%）；0.9m为未通过的研究副本，不当推荐。下一步应复用垂直、可调遮阳或改变功能/开窗的成熟方法，不一味加深板。
| 整栋开口积分 m²·h | 夏至 | 冬至 |
|---|---:|---:|
| A原案 |14.05|57.83|
| A南向0.6m|5.36|54.24|
| B原案|49.91|63.52|
| B南向0.6m|45.07|61.45|
| B另加东西0.9m试验|24.85|56.83|
冬至12:00平地矩形包络在场地内的室外阴影A130.42㎡、B89.62㎡，未计新遮阳板。B此时室外阴影更少，A夏至直射开口指标更低；不是谁整体更优的证明，室内日光、使用体验、构造与造价仍需比选。
## 回读与交付
实际生成三个GLB修改副本；A85→87、B93→95部件，原有部件世界坐标外包范围和体积逐项一致，非逐顶点/拓扑检查。新板体积计算与GLB回读一致：A4.08㎡×0.12=0.4896m³、B2.58㎡×0.12=0.3096m³；B东西另加4块，总10.44㎡×0.12m³。所有尺寸为概念几何，非连接、排水或结构构造设计；未更新正式立剖施工图。
原版模型哈希 A 74de2a902e4fca612d8a3916bc2016ea009e578f4535bc50dcdf33cf63420ec1；B 5f7ce58c097f30c1c03521ba9b6a0a12239b4d466b18b05de73ce1479e8e0624。
实际脚本 study.py（历史附件，公开版未附） blob 8b6dffd536b9406de51c40aeec3be35670a74906；verify_and_compare.py（历史附件，公开版未附） blob 540713b572207b17d59f3b5db3d7c1a7624714ae，均远端回读逐字节与沙箱一致。仓库没有重复存上轮输入：复跑时从round06复制 input/model-source.json 到 round07/input/，并从round06实际运行的output/a、b分别复制 components.json/building.glb 为 a-components.json/a-building.glb 和 b-components.json/b-building.glb；在新研究副本运行 python verify_and_compare.py（会导入study并生成/覆盖该副本output）。不覆盖已交付原件。输出的完整源数据、逐时CSV、图表、三个GLB、日志、manifest保存在本次聊天 ZIP arch-online-round07.zip：20文件、225577字节、SHA256 c7cec8ec5bb71adb2e6e6bd654bc24cb4175d6c4b50bed70b41043fb35c10f68，ZIP CRC校验通过；二进制及完整逐时数据未上传仓库。此页及源码在GitHub的线上Obsidian目录；不宣称本地Obsidian客户端同步。
