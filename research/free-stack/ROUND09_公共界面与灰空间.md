# ROUND09｜建筑公共界面：从门到可使用的灰空间
2026-12-15。继承 [[ROUND08_使用场景与空间优化]] 的A2，不重画室内平面。当前目标是建筑形态与运营场景互相约束，而非单纯增加造型或重复生成效果图。

## 已读真实案例及迁移边界
- 阿科米星，古北社区两个公共服务站，2024年建成，设计方项目说明：https://www.gooood.cn/two-public-service-station-in-gubei-community-by-atelier-archmixing.htm 。服务站通过通透界面、东/北侧2.3m和3.5m廊下空间承接日常停留与活动；原文还提供平面、剖面图片入口。本轮实际读正文，未测绘图片。迁移：依据公共功能和朝向安排停留界面，不把案例尺寸照搬。
- Sam Crawford Architects，Hurlstone Memorial Reserve Community Centre，2023年，143㎡：https://www.archdaily.com/1013543/hurlstone-memorial-reserve-community-centre-sam-crawford-architects 。设计说明将室内活动室和有顶室外空间设为可独立或联动，形态回应公园多方向到达；耐维护材料、耐家具撞击的墙裙来自具体运营需求。迁移：灰空间应有独立功能；材料优先考虑触碰、维护与地方语境，非纯色彩模板。两案均为设计方自述，非独立使用后评价。
- 西格林社区中心的不同雨棚对应不同入口功能（https://www.architectsjournal.co.uk/specification/case-study-west-green-place-nursery-and-community-centre-by-dyvik-kahlen-architects ）仅搜索摘要，正文访问失败，不列为已读实测。

## 实际设计与比较
仍为假设240㎡社区服务中心，南墙y=7、假设南退界y=4。A2原入口前场15㎡；A3在原前场增5×3m局部门廊，保留另一扇窗的原0.6m遮阳板；A4沿全20m南立面增3m共享廊、替换原两块遮阳板。A3两根、A4五根0.16m方形柱和坐凳仅为几何占位，板厚0.15m、廊底2.6/2.85m、铺装与色彩均为助手设定研究参数，非施工规格。使用Trimesh、Shapely、Swiss Ephemeris、VTK、ezdxf及原版Gaia plan_to_dxf.py，实际输出三个独立GLB、DXF、PNG及对比图。三个模型均回读，所有未替换原部件外包范围和体积保持，室内rooms/walls数据不变，DXF审计均0；未检查每顶点相等或建筑合规。无新增安装或付费API。

[实测数据表](round09/comparison.csv)（结果的精简转录）。A3/A4均使原路线8.825m的室外段中有3m处于屋盖垂直投影下，较A2的0.6m增加2.4m；柱凳离原路线最近1.305/1.715m，未阻断此前0.9m圆盘研究路线。不是全路线或无障碍验收。A3覆盖完整15㎡原前场，屋盖总水平投影17.04㎡（含保留原窗小板）；A4覆盖60㎡，坐凳总长6m，但对该特定到达路径没有更多覆盖。几何板体积2.495 vs 9.000m³，不是材料清单或价格；A4的几何体积约3.61倍。夏至8—18时、半小时中点，原15㎡前场仅雨棚投影平均遮阴A2 0.37/A3 7.46/A4 11.79㎡。冬至该投影为0。未计周边、原建筑、柱、实际气象、风雨、玻璃及热舒适，不能视为日照或能耗结果。
当前优先研究A3：在仅需到达和小规模等候的假设下，使用同样3m有顶到达长度且几何投入较低。若真实运营需要全天候沿街活动、更多停留，A4有独立价值，不默认越大越好。渲染仍是简化体块和颜色，不能算建筑审美、立面构成或材料定案。下一阶段应脱离同一合成小样，找具有完整真实场地、原任务书、图纸及建成反馈的独立项目验证迁移；同时继续找可直接线上运行的完整方案引擎。不把重复局部测试当全流程能力增长。

## 可复现与保存
实际脚本压缩文本（历史附件，公开版未附），Git blob 9f9949e08ebf59945071901fdd8d7ad08d2613da，与本地文件相同。解码：python -c "import base64,gzip,pathlib; pathlib.Path('threshold.py').write_bytes(gzip.decompress(base64.b64decode(pathlib.Path('source-recovery.b64').read_text())))" 。解码后原脚本SHA256 63aea216fd113bb488493655745345747da217cdab3573927d57d4ec7c3d3000，Git blob d92d80a1649836f8987756d4b9c8a393b2a19080。与ROUND08下载包output中的a2-plan.json、a2-workshop.glb、route-details.json配合，复制至新目录input/，Gaia原件及许可复制至upstream/，运行python threshold.py。实际输入SHA256分别0a2d5935a76e2d9af3db4cd6af952abc323eba1cd56ae1cc71a05730c824313f、a917e86c56080400f4163ffdfd633f1de782253994217da65ea48d1428e3be30、772b07250501652ffda857958f95386ed9b982e190e3f241c28ba1e5df5f5882。VTK离屏运行有X server警告，图片成功生成并目视核验。聊天完整ZIP 34文件、503463字节、SHA256 df41a65a7c7498416a7132a7c277a08596c5e0a1c8dd0b3284290646ba394bc5，CRC通过。远端同步记录、数据及压缩执行源码，完整原输入和二进制成果仍在聊天包；本地Obsidian客户端不在验证范围。原历史成果不覆盖。