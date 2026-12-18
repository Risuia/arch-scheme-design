> 历史研究归档。所述本地程序、第三方包及附件只按本次公开目录提供，命令示例需要另备上游环境。

# 上游直接调用工具｜DXF读图/版面检查
本目录只收录现有成熟工具原件及调用方式，不自研引擎。上游ezdxf命令：[官方文档](https://ezdxf.readthedocs.io/en/stable/launcher.html)。示例文件 simple_page_setup.py 直接从 mozman/ezdxf master/examples/simple_page_setup.py 取回，Git blob bf6342aa7a1efa9a002c931480cf1851b5be621a，原版权 Manfred Moitzi，MIT。与本轮容器实际执行字节一致。
## 已运行
在独立空目录执行（避免覆盖已有文件）：
```sh
python simple_page_setup.py
python -m ezdxf audit simple_page_setup.dxf
python -m ezdxf info -s simple_page_setup.dxf
python -m ezdxf draw -l Layout1 -o Layout1.svg simple_page_setup.dxf
python -m ezdxf draw -l Layout2 -o Layout2.png simple_page_setup.dxf
```
沙箱 Python 3.13.5、ezdxf 1.4.4。脚本生成R2013 DXF，Model、Layout1、Layout2；A0横版1189×841mm、竖版841×1189mm，各2条线。audit无错误；SVG XML解析成功，PNG Pillow解码1200×1696。源DXF在审查及导出前后SHA256均为4ce24f302a4cf0e194321775aff51764549dea3903dbc922a44f3fd39061c5fe。样本仅布局验证，不是建筑设计或成套施工图；未做打印比例、字体、实际CAD打开、图纸内容验收。源脚本若本机已有 ~/Desktop/Outbox 会写入该位置，运行前核工作目录和已有文件。
## 实际图纸的非破坏性操作
把授权原件复制到新目录，用已有CAD导出普通DXF，保留原DWG及天正对象。命令：`python -m ezdxf info -s input.dxf`；`python -m ezdxf audit input.dxf`；从实际布局名选择 `python -m ezdxf draw -l 布局名称 -o preview.svg input.dxf`。不要使用覆盖参数或修复保存，除非另存并获得授权。DXF结构审查无错误不等于规范、标高、图签、详图或施工质量合格。天正代理、外参、字体和CAD绘图精度须回原软件验证。
## 外部图纸探针
jscad/sample-files master/dxf/dxf-parser/floorplan.dxf：GitHub取得base64内容，blob 1c9fc5a4951f24b77b3414ef960d64886a050d86，编码长度1514350，文本解码失败后用base64成功。未复制到容器，故未运行。来源 [building-plan-viewer](https://github.com/CCWI/building-plan-viewer) 将其标为MIT示例。另有 dk001-ui/interior-design-3d-to-2d samples/sample_floor_plan.dxf 样本，blob c7e48507dfad65c8c834abfb23ffe60f09b81aee，返回编码内容长度84804，未运行；仓库README标MIT但独立许可文件未核。仅保留引用，不纳入生产工具或真实工程。
## 尚未执行的上游CLI
官方 IfcTester 命令：`python -m ifctester example.ids example.ifc -r Html -o report.html`，见 https://docs.ifcopenshell.org/ifctester.html 。需项目明确IDS及IFC。当前沙箱缺包，pip安装返回 No matching distribution found，直接curl公共DXF返回DNS解析失败；不重复无新条件安装。当前未发现FreeCAD/Blender/QGIS/能耗引擎命令。下一次在用户合法桌面宿主或可联网环境用官方安装方式，先跑上游标准样本，再测试授权实际工程，不创建替代模拟器。
