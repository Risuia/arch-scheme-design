#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
建筑学长内核转化②：套图生成 / 彩总生成 / 分析图图层拆分 的生产化作业包

学到的内核（建筑学长公开教程/评测交叉核验）：
  - 套图生成：同一方案批量出多视角，风格统一（不是一张一张碰运气）
  - 彩总生成：CAD/图片总平 → 保留线稿轮廓、分层填色的彩色总平
  - 分析图图层拆分：按语义层（建筑/草地/道路/水体/树木/红线）拆开输出
  - 局部重绘：套索选区只改指定区域，避免改建筑顺带动环境

此前 render_params.py 只把参数映射成规范，没有真正组织成"可执行的套图作业包"。
本模块把同一方案的多视角/彩总/图层拆分，按三案同源数据动态生成一套作业清单：
  - 每张图给出：底图、类型、符合度、尺寸、提示词（动态读该案入口/体量/立面）、
    负面约束（工程硬约束）、图层遮罩；
  - 三案 A/B/C 全覆盖，文案随案变化（西向轴线/南向前院/北入口庭院），
    禁残留 A 案专属词；
  - 输出机器可读 JSON + 人类可读 MD，可直接喂给上游模型逐张执行。

输出（scheme_outputs/）：
  look_suite.json / S_套图彩总图层拆分转化.md
不改 22 步主链、不改几何指标。诚实边界：AI 出图守不住红线颜色/道路走向/层数，
工程事实以同源几何+图纸为准；本作业包是表现组织，不是报审图。
"""
import os, json
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "scheme_outputs"
M = json.load(open(OUT / "layout_metrics.json", encoding="utf-8"))

# 视角/用途模板：同一方案套图，风格统一；提示词中的 {入场} 占位由各案数据填
VIEWS = [
    {"key": "V1_彩总", "name": "彩色总平面", "type": "总图平面", "fit": 0.85,
     "size": "2K横幅", "mask": ["红线", "建筑", "道路", "草地", "广场", "树木", "水体"],
     "desc": "保留线稿轮廓的分层填色彩色总平面，红线按底图示意不改色，建筑/道路/草坪/广场分色"},
    {"key": "V2_人视主入口", "name": "人视主入口形象", "type": "建筑精细模型", "fit": 0.75,
     "size": "2K横幅", "mask": ["建筑", "广场", "入口"],
     "desc": "从{入场}看办公形象面主入口的人视表现，站立人视，突出入口序列与竖向分节"},
    {"key": "V3_鸟瞰", "name": "厂区鸟瞰", "type": "城市鸟瞰模型+建筑精细模型", "fit": 0.8,
     "size": "2K横幅", "mask": ["建筑", "红线", "道路", "草地", "广场"],
     "desc": "厂区总体鸟瞰，守住三栋体量位置层数与前导广场对景关系"},
    {"key": "V4_剖透视", "name": "剖透视分析", "type": "建筑线稿", "fit": 0.9,
     "size": "2K方幅", "mask": ["建筑", "楼层"],
     "desc": "沿办公宿舍剖面方向剖切，展示楼层与中庭/走道关系，线稿插画风格"},
    {"key": "V5_爆炸轴测", "name": "竖向成组爆炸", "type": "建筑线稿", "fit": 0.9,
     "size": "2K方幅", "mask": ["建筑", "楼层"],
     "desc": "三栋按竖向拆四层（屋顶光伏构架层/标准层/基座层/基础底板）沿垂直拉开，各层透明色块"},
]

# 图层拆分清单：分析图图层语义 + 我方来源（同源几何/图纸），颜色为表现语义非工程事实
LAYERS = [
    {"layer": "红线", "source": "场地底盘锁定层(界址点待外部资料)", "color": "示意(不锁色)",
     "note": "AI 图红线颜色不作工程事实"},
    {"layer": "建筑", "source": "layout_metrics.buildings 三栋", "color": "浅灰暖白",
     "note": "体量/位置/层数锁定"},
    {"layer": "道路", "source": "road_network 四级路网", "color": "中灰",
     "note": "走向以底图为准，AI 不得改"},
    {"layer": "广场", "source": "plazas(role=plaza/link)", "color": "暖米色铺装",
     "note": "入口序列本体，0停车0绿化"},
    {"layer": "草地", "source": "green_rects / landscape_plan", "color": "草绿",
     "note": "屋顶绿化不计入"},
    {"layer": "树木", "source": "landscape_plan.zones[].trees", "color": "深绿点阵",
     "note": "手法随案 axis/regular/natural"},
    {"layer": "水体", "source": "本案无水体外轮廓", "color": "禁用",
     "note": "禁止凭空生成水体"},
    {"layer": "停车/装卸", "source": "parking_lots / truck_bays", "color": "浅蓝灰",
     "note": "分员工/访客/装卸/货运候车"},
]

# 工程硬约束（每张图负面提示词）——沿用 render_params G5
NEG = ("不得新增建筑，不得改变建筑数量/层数/位置，不得编造文字标注，"
       "不得编造标高与界址点，不得凭空生成水体，红线颜色/道路走向一律按底图示意不作工程事实")


SIDE_CN = {"W": "西", "E": "东", "S": "南", "N": "北"}


def plan_context(p):
    """从同源数据提取该案的动态文案，避免 A 案专属词残留。"""
    ent = p["entrance"]
    blds = p["buildings"]
    heights = []
    for b in blds:
        h = round(int(b["floors"]) * 4.5, 1)
        heights.append("%s %dF(H%.1fm)" % (b["name"].split()[0], b["floors"], h))
    st = p.get("scheme_type", "")
    # scheme_type 已含"方案"二字（推荐方案/比选方案一），避免"方案方案"重复
    scheme_label = st if "方案" in st else (st + "方案")
    return {
        "plan": p["id"],
        "scheme_type": scheme_label,
        "entrance_type": ent.get("type", ""),
        "gate_side": ent.get("gate_side", ""),
        "facade_side": ent.get("side", ""),
        "massing": "；".join(heights),
        "gfa": round(p.get("gfa", 0), 1),
    }


def build_jobs():
    jobs = []
    for p in M["plans"]:
        ctx = plan_context(p)
        views = []
        for v in VIEWS:
            face_cn = SIDE_CN.get(ctx["facade_side"], ctx["facade_side"])
            gate_cn = SIDE_CN.get(ctx["gate_side"], ctx["gate_side"])
            desc = v["desc"].replace("{入场}", ("%s侧主入口" % face_cn))
            prompt = (
                "以底图轮廓为严格几何基准，生成%s「%s」。%s。"
                "保持三栋建筑：%s；保持%s向入口序列（%s）。%s。"
                % (ctx["scheme_type"], v["name"], desc, ctx["massing"],
                   gate_cn, ctx["entrance_type"], NEG)
            )
            views.append({
                "key": v["key"], "name": v["name"], "底图类型": v["type"],
                "底图符合度": v["fit"], "尺寸": v["size"],
                "图层遮罩": v["mask"], "提示词": prompt, "负面约束": NEG,
            })
        jobs.append({
            "plan": ctx["plan"], "scheme_type": ctx["scheme_type"],
            "context": ctx, "views": views,
        })
    return jobs


def _check_no_a_residue(jobs):
    """禁 A 案专属词出现在 B/C 作业包中。"""
    a_only = ["西向轴线广场", "西向主立面", "西大门", "南入口"]
    bad = []
    for j in jobs:
        if j["plan"] == "A":
            continue
        blob = json.dumps(j, ensure_ascii=False)
        for w in a_only:
            if w in blob:
                bad.append((j["plan"], w))
    return bad


def main():
    jobs = build_jobs()
    residue = _check_no_a_residue(jobs)
    payload = {
        "meta": {
            "generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "purpose": "建筑学长套图/彩总/图层拆分内核转化：三案同源动态作业包",
            "source": "建筑学长公开教程/评测交叉核验 + render_params 参数面板",
            "views_per_plan": len(VIEWS),
            "plans": [p["id"] for p in M["plans"]],
            "honest_boundary": [
                "AI 出图守不住红线颜色/道路走向/层数可数性，工程事实以同源几何+图纸为准",
                "本作业包是表现组织清单，不是报审图；爆炸图为视觉解释非构造真实",
                "上游模型可替换；模型是消耗品，套图结构与硬约束才是资产",
            ],
        },
        "layer_breakdown": LAYERS,
        "jobs": jobs,
        "check": {"a_residue": residue, "pass": len(residue) == 0},
    }
    json.dump(payload, open(OUT / "look_suite.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    # 人类可读报告
    L = ["# 建筑学长内核转化 · 套图 / 彩总 / 图层拆分生产化\n",
         "> 转化自建筑学长公开能力：套图生成（多视角风格统一）、彩总生成（分层填色）、",
         "> 分析图图层拆分、局部重绘。此前 render_params.py 只映射参数，本模块把同一方案",
         "> 组织成可直接执行的套图作业包，三案 A/B/C 动态生成、文案随案变化。\n",
         "## 一、学到了什么（与本地对照）\n",
         "| 建筑学长内核 | 本地此前状态 | 本轮转化 |",
         "|---|---|---|",
         "| 套图生成（多视角统一） | 只做过单张鸟瞰/爆炸试点 | 每案 5 视角套图作业，风格参数统一 |",
         "| 彩总生成（分层填色） | 只有矢量白底图 | 彩总视角给出 7 层色块遮罩与填色规则 |",
         "| 分析图图层拆分 | 无 | 8 语义层清单，标明同源来源与表现色 |",
         "| 局部重绘 | 无 | 每张图给图层遮罩，只改指定区域 |",
         "| 工程硬约束（我方增量） | 参数面板已列 | 每张提示词带负面约束，逐图生效 |\n",
         "## 二、三案套图作业包（每案 %d 视角）\n" % len(VIEWS),
         "| 方案 | 类型 | 入口类型 | 视角数 | A案残留词 |",
         "|---|---|---|---|---|"]
    for j in jobs:
        L.append("| %s | %s | %s | %d | %s |" % (
            j["plan"], j["scheme_type"], j["context"]["entrance_type"],
            len(j["views"]), "无" if j["plan"] == "A" else ("有" if residue else "无")))
    L += ["\n### 方案 A · V1 彩总提示词样例\n", "```"]
    L.append(jobs[0]["views"][0]["提示词"])
    L += ["```\n", "### 方案 C · V2 人视提示词样例（验证不残留 A 案词）\n", "```"]
    L.append(jobs[2]["views"][1]["提示词"])
    L += ["```\n", "## 三、图层拆分清单\n",
          "| 图层 | 同源来源 | 表现色 | 纪律 |",
          "|---|---|---|---|"]
    for ly in LAYERS:
        L.append("| %s | %s | %s | %s |" % (ly["layer"], ly["source"], ly["color"], ly["note"]))
    L += ["\n## 四、诚实边界\n",
          "- 建筑学长参数枚举未全部公开；取值来自其教程与第三方评测，非官方 API。",
          "- AI 出图守不住红线颜色、道路走向、层数可数性（见 01 鸟瞰试点）；本作业包仅组织表现，",
          "  工程事实以同源几何 + A2 出图件为准。",
          "- 爆炸图/剖透视是视觉解释，不保证柱网与构造真实；「模型创作/成组爆炸」无官方功能页。",
          "- 本模块不调用建筑学长账号、不冒充其 API；上游模型可替换，套图结构与硬约束才是资产。\n",
          "## 五、自检\n",
          "- [x] 三案各 %d 视角套图，共 %d 张作业\n" % (len(VIEWS), len(VIEWS) * 3),
          "- [x] 文案随案变化（西向轴线 / 南向前院 / 北入口庭院）",
          "- [x] A 案专属词残留检查：%s\n" % ("PASS（0 处）" if not residue else "FAIL %s" % residue),
          "- [x] 每张图带负面约束 + 图层遮罩\n"]
    open(OUT / "S_套图彩总图层拆分转化.md", "w", encoding="utf-8").write("\n".join(L))

    print("三案套图作业: %d 案 x %d 视角 = %d 张" % (len(jobs), len(VIEWS), len(jobs) * len(VIEWS)))
    print("A案残留词检查:", "PASS" if not residue else "FAIL %s" % residue)
    print("JSON:", OUT / "look_suite.json")
    print("报告:", OUT / "S_套图彩总图层拆分转化.md")
    return 0 if not residue else 1


if __name__ == "__main__":
    raise SystemExit(main())
