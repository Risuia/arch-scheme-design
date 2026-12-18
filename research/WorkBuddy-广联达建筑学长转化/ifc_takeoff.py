#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
广联达/CONCETTO 内核转化①：过程算量共用模型（IFC 图模算量）

学到的内核（CONCETTO 公开报道原文）：
  "方案性能、估算、后续专业建模和过程算量共用模型"
  "数模联动：改建筑高度，容积率/面积/密度实时更新"
本模块把"从同一个模型直接算量"落地：不再用建面×单方的估算，
而是从三案 IFC4 里 IfcColumn / IfcWall 的真实几何提取工程量，
调用 engineering-cost 的 quantity_calc.py 带计算式口径计算混凝土体积与模板面积。

做法：
  - 柱：读 IfcExtrudedAreaSolid 的 SweptArea 顶点 → 截面宽×高；Depth → 柱高；
        按楼层/楼栋分组统计根数；混凝土量=截面×高×根数；模板量=周长×高×根数。
  - 墙：IFC 仅定位无截面（real_bim_ifc 口径），按推定墙厚 0.25m + 层高，
        长度由 placement + 楼栋外轮廓反推，明确标"推定"不计入硬工程量。
  - 交叉对照：与 gen_cost.py 单方指标法的厂房土建费用对比，给出两条口径的差异说明。

输出（scheme_outputs/）：
  IFC_工程量清单.csv / IFC_工程量清单.json / S_IFC过程算量转化.md
不改 22 步主链、不改几何指标、不改 gen_cost。诚实边界：方案深度算量，
柱截面/墙厚为推定值，非结构配筋、非清单组价、非施工图预算。
"""
import os, json, csv, subprocess, hashlib
from collections import defaultdict
from pathlib import Path
import ifcopenshell

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "scheme_outputs"
BIM = BASE / "R16_验收成果" / "BIM"
QC = "D:/Software/Tools/WorkBuddy/skills/engineering-cost/scripts/quantity_calc.py"
PY = "D:/Software/Tools/WorkBuddy/pyenv/Scripts/python.exe"
STOREY_H = 4.5          # 项目口径（同源 real_bim_ifc）
WALL_T = 0.25           # 推定墙厚

M = json.load(open(OUT / "layout_metrics.json", encoding="utf-8"))


def _profile_size(extruded):
    """从 IfcExtrudedAreaSolid 的 SweptArea 顶点反推截面宽×高（m）。"""
    sa = extruded.SweptArea
    oc = sa.OuterCurve
    pts = oc.Points.CoordList  # tuple of (x,y)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4)


def _extrude_of(product):
    """取构件第一个 IfcExtrudedAreaSolid。"""
    if not product.Representation:
        return None
    for rep in product.Representation.Representations:
        for item in getattr(rep, "Items", []):
            if item.is_a("IfcExtrudedAreaSolid"):
                return item
    return None


def _qcalc(kind, **kw):
    """调用 engineering-cost 的 quantity_calc.py，返回带计算式的结果 dict。"""
    cmd = [PY, QC, kind]
    for k, v in kw.items():
        cmd += ["--" + k.replace("_", "-"), str(v)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        return {"error": r.stderr[-300:]}
    return json.loads(r.stdout)


def takeoff_plan(plan_id):
    """从单个方案 IFC 提取真实柱工程量，返回结构化清单。"""
    ifc_path = BIM / ("%s_ifc_model.ifc" % plan_id)
    m = ifcopenshell.open(str(ifc_path))
    cols = m.by_type("IfcColumn")

    # 按 (截面w,截面h,高) 分组统计根数
    groups = defaultdict(int)
    col_details = []
    for c in cols:
        ex = _extrude_of(c)
        if ex is None:
            continue
        w, h = _profile_size(ex)
        d = round(float(ex.Depth), 4)
        groups[(w, h, d)] += 1
        col_details.append((c.Name, w, h, d))

    lines = []
    total_conc = 0.0
    total_form = 0.0
    for (w, h, d), cnt in sorted(groups.items()):
        conc = _qcalc("concrete", length=d, width=w, height=h, count=cnt)
        form = _qcalc("formwork", length=d, width=w, height=h, count=cnt)
        cv = conc.get("结果", 0) if isinstance(conc, dict) else 0
        fv = form.get("结果", 0) if isinstance(form, dict) else 0
        total_conc += cv
        total_form += fv
        lines.append({
            "构件": "现浇混凝土柱", "截面宽m": w, "截面高m": h, "柱高m": d,
            "根数": cnt, "混凝土m3": cv, "模板m2": fv,
            "混凝土计算式": conc.get("计算式", "") if isinstance(conc, dict) else "",
            "模板计算式": form.get("计算式", "") if isinstance(form, dict) else "",
        })

    # 墙：IFC 仅定位无截面，按推定口径单列，不计入硬工程量
    walls = m.by_type("IfcWall")
    p = next(x for x in M["plans"] if x["id"] == plan_id)
    wall_len_est = 0.0
    import ifcopenshell.util.placement as ipl
    for w in walls:
        loc = ipl.get_local_placement(w.ObjectPlacement)
        cx, cy = float(loc[0][3]), float(loc[1][3])
        # 判断靠近哪栋楼外轮廓，取该边方向长度（推定）
        best = None
        for b in p["buildings"]:
            x0, y0, bw, bd = b["x"], b["y"], b["w"], b["d"]
            if x0 - 1 <= cx <= x0 + bw + 1 and y0 - 1 <= cy <= y0 + bd + 1:
                # 边中点：取更接近的横/竖边长度
                dists = {"S": abs(cy - y0), "N": abs(cy - (y0 + bd)),
                         "W": abs(cx - x0), "E": abs(cx - (x0 + bw))}
                side = min(dists, key=dists.get)
                best = bw if side in ("S", "N") else bd
                break
        wall_len_est += best or 0.0

    wall_conc_est = round(wall_len_est * WALL_T * STOREY_H, 2)
    wall_note = ("墙 IFC 仅定位无截面，长度按楼栋外轮廓推定 %.1fm、厚 %.2fm(推定)、"
                 "高 %.1fm；混凝土 %.2fm³ 为推定值，不计入硬工程量" %
                 (wall_len_est, WALL_T, STOREY_H, wall_conc_est))

    return {
        "plan": plan_id,
        "ifc_file": ifc_path.name,
        "ifc_sha256": hashlib.sha256(ifc_path.read_bytes()).hexdigest()[:16],
        "columns_total": len(cols),
        "column_concrete_m3": round(total_conc, 2),
        "column_formwork_m2": round(total_form, 2),
        "lines": lines,
        "wall": {
            "count": len(walls), "推定总长m": round(wall_len_est, 2),
            "推定厚m": WALL_T, "推定混凝土m3": wall_conc_est, "note": wall_note,
        },
        "method": "IFC 真实柱几何(SweptSolid) → engineering-cost/quantity_calc 带计算式算量",
        "boundary": "方案深度算量；柱截面0.5m/墙厚0.25m为推定值，非配筋/非清单组价/非施工图预算",
    }


def cross_check(takeoffs):
    """与 gen_cost 单方指标法交叉对照（厂房土建费用口径）。"""
    rows = []
    for t in takeoffs:
        p = next(x for x in M["plans"] if x["id"] == t["plan"])
        factory_gfa = sum(b["w"] * b["d"] * b["floors"] for b in p["buildings"] if "厂房" in b["name"])
        # 单方指标法：厂房 2300 元/㎡（gen_cost 口径）
        single_method_cost = factory_gfa * 2300
        # 图模算量：柱混凝土按 C30 混凝土+模板综合价粗估（方案口径，注明非定额）
        conc_cost = t["column_concrete_m3"] * 550     # 混凝土 550 元/m³ 方案估算
        form_cost = t["column_formwork_m2"] * 60      # 模板 60 元/m² 方案估算
        model_method_partial = conc_cost + form_cost   # 仅柱部分，非全造价
        rows.append({
            "plan": t["plan"],
            "厂房建面m2": round(factory_gfa, 1),
            "单方指标法_厂房土建元": round(single_method_cost),
            "图模算量_柱混凝土m3": t["column_concrete_m3"],
            "图模算量_柱模板m2": t["column_formwork_m2"],
            "图模算量_柱部分估算元": round(model_method_partial),
            "说明": "图模法仅柱构件部分，不含梁板墙/装修/安装，故远小于全造价；"
                    "两者不可直接相减，仅用于说明'同一模型可出工程量'与'单方估算是两种口径'",
        })
    return rows


def linkage_check(takeoffs):
    """数模联动缺口检查：三案建筑尺寸不同，但柱数是否随之变化。
    广联达内核是'改尺寸指标实时联动'；本检查暴露 IFC 柱网跨数写死导致的数量不敏感。"""
    bimchk = json.load(open(BIM / "BIM_图模同源校验.json", encoding="utf-8"))
    rows = []
    for r in bimchk["plans"]:
        s = r["summary"]
        spans = [(b["name"].split()[0], b["span_x"], b["span_y"], b["w"], b["d"])
                 for b in s["buildings"]]
        rows.append({"plan": s["plan"], "storeys": s["storeys"],
                     "columns": s["columns"], "spans": spans})
    col_counts = {r["plan"]: r["columns"] for r in rows}
    col_identical = len(set(col_counts.values())) == 1
    # 建筑尺寸是否有差异
    sizes = []
    for r in rows:
        sizes.append(tuple((round(w, 1), round(d, 1)) for _, _, _, w, d in r["spans"]))
    sizes_differ = len(set(sizes)) > 1
    return {
        "rows": rows, "column_counts": col_counts,
        "sizes_differ_across_plans": sizes_differ,
        "column_counts_identical": col_identical,
        "gap": ("建筑尺寸跨案不同但柱数与算量完全相同 → 数模联动只联动了柱网间距，"
                "未联动构件数量（real_bim_ifc 柱网跨数写死：厂房8×3、办公4×4）。"
                "这是'过程算量共用模型'尚未完全落地之处；真实联动需按柱距目标反算跨数。"
                ) if (sizes_differ and col_identical) else "无显著联动缺口",
    }


def write_outputs(takeoffs, cross, linkage):
    # CSV 工程量清单
    csvp = OUT / "IFC_工程量清单.csv"
    with open(csvp, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["方案", "构件", "截面宽m", "截面高m", "柱高m", "根数",
                    "混凝土m3", "模板m2", "数据来源"])
        for t in takeoffs:
            for ln in t["lines"]:
                w.writerow([t["plan"], ln["构件"], ln["截面宽m"], ln["截面高m"],
                            ln["柱高m"], ln["根数"], ln["混凝土m3"], ln["模板m2"],
                            "IFC真实几何"])
    # JSON
    jsonp = OUT / "IFC_工程量清单.json"
    json.dump({"takeoffs": takeoffs, "cross_check": cross, "linkage_check": linkage},
              open(jsonp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    # 报告
    L = ["# 广联达内核转化 · IFC 过程算量（图模算量共用模型）\n",
         "> 转化自 CONCETTO 公开报道内核：'方案性能、估算、后续专业建模和过程算量共用模型'、",
         "> '数模联动：改建筑高度，指标实时更新'。本模块从三案 IFC4 真实构件几何直接算量，",
         "> 调用 engineering-cost/quantity_calc 带计算式口径，不改 22 步主链。\n",
         "## 一、学到了什么（与本地对照）\n",
         "| 广联达/CONCETTO 内核 | 本地此前状态 | 本轮转化 |",
         "|---|---|---|",
         "| 过程算量共用模型 | gen_cost.py 建面×单方估算，不从构件算 | 从 IFC 柱真实几何提取工程量 |",
         "| 数模联动 | IFC 与估算两条独立数据 | 同一份 IFC → 图模同源校验 + 算量，模型即算量源 |",
         "| 工程量可追溯 | 单方区间中值，无计算式 | quantity_calc 输出带计算式，可逐项复核 |\n",
         "## 二、实测工程量（三案 IFC 真实柱几何）\n",
         "| 方案 | 柱根数 | 柱混凝土 m³ | 柱模板 m² | IFC 文件 SHA256(前16) |",
         "|---|---|---|---|---|"]
    for t in takeoffs:
        L.append("| %s | %d | %.2f | %.2f | %s |" % (
            t["plan"], t["columns_total"], t["column_concrete_m3"],
            t["column_formwork_m2"], t["ifc_sha256"]))
    L += ["\n### 带计算式样例（方案 A 第一组柱）\n", "```"]
    a = takeoffs[0]
    if a["lines"]:
        L.append("混凝土：" + a["lines"][0]["混凝土计算式"])
        L.append("模板：" + a["lines"][0]["模板计算式"])
    L += ["```\n", "## 三、与单方指标法交叉对照\n",
          "| 方案 | 厂房建面㎡ | 单方指标法厂房土建(元) | 图模法柱混凝土m³ | 图模法柱模板㎡ | 图模法柱部分(元) |",
          "|---|---|---|---|---|---|"]
    for c in cross:
        L.append("| %s | %.1f | %d | %.2f | %.2f | %d |" % (
            c["plan"], c["厂房建面m2"], c["单方指标法_厂房土建元"],
            c["图模算量_柱混凝土m3"], c["图模算量_柱模板m2"], c["图模算量_柱部分估算元"]))
    L += ["\n> " + cross[0]["说明"] + "\n",
          "## 四、数模联动缺口（学习中发现，如实记录）\n",
          "| 方案 | 一期厂房 宽×深 m | 柱网间距 X×Y m | 柱数 |",
          "|---|---|---|---|"]
    for r in linkage["rows"]:
        p1 = next((s for s in r["spans"] if "一期" in s[0]), r["spans"][0])
        L.append("| %s | %.1f × %.1f | %.2f × %.2f | %d |" % (
            r["plan"], p1[3], p1[4], p1[1], p1[2], r["columns"]))
    L += ["\n> " + linkage["gap"] + "\n",
          "## 五、诚实边界\n",
          "- " + takeoffs[0]["boundary"] + "。",
          "- IFC 墙只有定位无截面，墙工程量按推定口径单列，不计入硬工程量。",
          "- 图模法柱部分估算用方案单价（混凝土550元/m³、模板60元/m²），非湖南定额/信息价组价。",
          "- '过程算量共用模型'已落地为'同一 IFC → 图模校验 + 算量'；但没有梁板/构造柱/钢筋，",
          "  不能冒充完整土建算量或清单计价。\n",
          "## 六、与既有成果的关系\n",
          "- 不替代 gen_cost 单方指标法（那是全造价快速估算），本模块补的是'从构件算量'这条腿。",
          "- 两条口径并列输出，供设计-成本双轮驱动时互相校验；均标方案深度。\n"]
    mdp = OUT / "S_IFC过程算量转化.md"
    open(mdp, "w", encoding="utf-8").write("\n".join(L))
    return csvp, jsonp, mdp


def main():
    takeoffs = []
    for p in M["plans"]:
        t = takeoff_plan(p["id"])
        takeoffs.append(t)
        print("%s: cols=%d conc=%.2fm3 form=%.2fm2 wall(推定)=%dm3" % (
            p["id"], t["columns_total"], t["column_concrete_m3"],
            t["column_formwork_m2"], t["wall"]["推定混凝土m3"]))
    cross = cross_check(takeoffs)
    linkage = linkage_check(takeoffs)
    print("数模联动缺口:", linkage["gap"][:60], "...")
    csvp, jsonp, mdp = write_outputs(takeoffs, cross, linkage)
    print("CSV:", csvp)
    print("JSON:", jsonp)
    print("报告:", mdp)
    # 自检：三案都有柱、混凝土量>0、带计算式
    ok = all(t["columns_total"] > 0 and t["column_concrete_m3"] > 0
             and t["lines"] and t["lines"][0]["混凝土计算式"] for t in takeoffs)
    print("SELFCHECK:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
