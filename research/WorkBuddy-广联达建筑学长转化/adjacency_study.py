#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
开源逻辑转化③（生成逻辑）：功能关系图 / 相邻性推演（bubble diagram）

学到的开源原件：Gaia architect 的 skills/design-diagram/scripts/adjacency_diagram.py
（固定提交 f76127b8…；来源 remote_research/free-stack/upstream/gaia-architect/adjacency_diagram.py）。
其核心逻辑（不是抄代码，是学方法）：
  1. spaces = 房间（名称 + 面积 + 分区），气泡半径 ∝ √面积 → 相对大小诚实；
  2. adjacencies = 三档关系 required / desired / avoid，每对给目标距离；
  3. 力导向布局（原件用 Kamada-Kawai）→ 相同输入+种子得到相同图；
  4. **诚实报告**：哪些 required 对最终离得远、哪些 avoid 对离得近——
     因为一个布局无法同时满足所有约束。这是本模块最该学的精神。

本地此前缺口：functional_fit.py 只做面积闭合 + 疏散距离，没有"功能关系推演"这一前期环节；
design_decision 也没验证过工艺流线（原料→预处理→加工→包装→成品）的相邻合理性。

本模块用纯 Python 实现（不装 networkx/scipy，遵守"不擅自安装"约束）：
  - 弹簧-斥力迭代布局（Kamada-Kawai 思想的轻量替代），确定性种子；
  - 数据来自 functional_fit.PROGRAM 的真实房间（一期厂房 1F 为例）；
  - 相邻关系按食品加工工艺与洁净分区推导（原料→预处理 required、清洁↔一般 avoid 等）；
  - 输出 SVG（气泡图）+ JSON（约束满足度审计）+ MD（诚实报告）。

不改 22 步主链。诚实边界：方案阶段功能关系示意，非平面排布、非施工图；
相邻关系为工艺推断（GB 14881 / GB/T 44142-2024 经验），待甲方工艺确认。
"""
import os, json, math, random
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "scheme_outputs"

# 从 functional_fit 引入真实房间数据（不重复定义）
import importlib.util
_spec = importlib.util.spec_from_file_location("ff", BASE / "workflow" / "functional_fit.py")
ff = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ff)

PALETTE = ["#d9d4c7", "#b9c4c9", "#c9b9a6", "#a9b8a0", "#c4b4c4", "#e0c9a6", "#b0b0b0", "#a6bcd0"]
EDGE = {"required": ("#111", 3.0, ""), "desired": ("#555", 1.5, "6 4"), "avoid": ("#b3261e", 1.5, "2 4")}
EXTRA = {"required": 10, "desired": 70, None: 160, "avoid": 420}

# 从一期厂房 1F PROGRAM 取真实房间；按名称关键字映射工艺节点
ROOMS_1F = ff.PROGRAM["一期厂房"]["floors"][0][2]   # (名称, 面积, 分区)
SPACES = [{"name": nm, "area": ar, "zone": zn} for nm, ar, zn in ROOMS_1F]

# 相邻关系：按食品加工工艺流线 + 洁净分区推导（required/desired/avoid）
# 用名称关键字匹配，避免硬编码面积
def _find(kw):
    return [s["name"] for s in SPACES if kw in s["name"]]

ADJ = []
def _add(a_kw, b_kw, strength):
    a = _find(a_kw); b = _find(b_kw)
    if a and b:
        ADJ.append({"a": a[0], "b": b[0], "strength": strength})

_add("原料验收", "预处理", "required")          # 物流主线
_add("预处理", "加工", "desired")                # 跨层，desired
_add("原料冷藏", "预处理", "required")
_add("成品冷藏", "发货暂存", "required")
_add("成品发货", "制冷机房", "desired")
_add("更衣", "预处理", "required")               # 人员净化后入区
_add("清洗", "消毒", "required")                 # 工器具
_add("原料验收", "成品发货", "avoid")            # 洁污分流
_add("冷冻库", "更衣", "avoid")                  # 物流不穿人净
_add("配电", "成品冷藏", "avoid")                # 防火分隔

# ---- 纯 Python 弹簧-斥力布局（确定性） ----
def layout(spaces, adj, seed=7, iters=600, W=900, H=620):
    names = [s["name"] for s in spaces]
    area = {s["name"]: float(s["area"]) for s in spaces}
    total = sum(area.values())
    k = 300 / math.sqrt(total / math.pi)
    r = {n: math.sqrt(area[n] / math.pi) * k for n in names}
    strength = {}
    for a in adj:
        strength[frozenset((a["a"], a["b"]))] = a["strength"]
    # 目标中心距
    dist = {}
    for m in names:
        for n in names:
            if m != n:
                dist[(m, n)] = r[m] + r[n] + EXTRA.get(strength.get(frozenset((m, n))), 160)
    # 确定性初始圆环
    rng = random.Random(seed)
    order = sorted(names, key=lambda n: (sum(ord(c) for c in n) * seed) % 100003)
    pos = {}
    for i, n in enumerate(order):
        ang = 2 * math.pi * i / len(order)
        pos[n] = [W / 2 + 260 * math.cos(ang), H / 2 + 180 * math.sin(ang)]
    # 迭代：弹簧向目标距 + 全局斥力防重叠
    for it in range(iters):
        fx = {n: 0.0 for n in names}; fy = {n: 0.0 for n in names}
        for i, m in enumerate(names):
            for n in names[i + 1:]:
                dx = pos[n][0] - pos[m][0]; dy = pos[n][1] - pos[m][1]
                d = math.hypot(dx, dy) or 1e-6
                ux, uy = dx / d, dy / d
                target = dist[(m, n)]
                f = 0.02 * (d - target)  # 弹簧：拉向目标距
                # 重叠强斥力
                need = r[m] + r[n] + 8
                if d < need:
                    f -= 0.6 * (need - d)
                fx[m] += f * ux; fy[m] += f * uy
                fx[n] -= f * ux; fy[n] -= f * uy
        for n in names:
            pos[n][0] += max(-20, min(20, fx[n]))
            pos[n][1] += max(-20, min(20, fy[n]))
            pos[n][0] = max(r[n] + 5, min(W - r[n] - 5, pos[n][0]))
            pos[n][1] = max(r[n] + 5, min(H - r[n] - 5, pos[n][1]))
    return r, pos, strength, dist


def audit(r, pos, strength, dist):
    """诚实报告：required 对是否过远、avoid 对是否过近。"""
    near_far = []
    for a in ADJ:
        m, n, st = a["a"], a["b"], a["strength"]
        d_center = math.hypot(pos[m][0] - pos[n][0], pos[m][1] - pos[n][1])
        edge_gap = d_center - r[m] - r[n]
        target_gap = EXTRA.get(st, 160)
        ok = (edge_gap <= target_gap * 1.6) if st in ("required", "desired") else (edge_gap >= 60)
        near_far.append({"a": m, "b": n, "strength": st,
                         "边距px": round(edge_gap, 1), "目标边距px": target_gap,
                         "satisfied": ok})
    return near_far


def write_svg(r, pos, spaces, near_far, path):
    zone_color = {}
    zones = sorted({s["zone"] for s in spaces})
    for i, z in enumerate(zones):
        zone_color[z] = PALETTE[i % len(PALETTE)]
    L = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 620" width="900" height="620">',
         '<rect width="900" height="620" fill="#ffffff"/>',
         '<text x="20" y="30" font-size="18" fill="#111">一期厂房 1F · 功能关系图（方案阶段示意）</text>',
         '<text x="20" y="50" font-size="12" fill="#555">气泡面积 ∝ 房间面积；实线=required 虚线=desired 红虚线=avoid</text>']
    # 边
    sat = {(x["a"], x["b"]): x["satisfied"] for x in near_far}
    for a in ADJ:
        m, n, st = a["a"], a["b"], a["strength"]
        col, w, dash = EDGE[st]
        x1, y1 = pos[m]; x2, y2 = pos[n]
        da = f' stroke-dasharray="{dash}"' if dash else ""
        L.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                 f'stroke="{col}" stroke-width="{w}" opacity="0.7"{da}/>')
    # 气泡
    for s in spaces:
        n = s["name"]; x, y = pos[n]; rr = r[n]
        col = zone_color[s["zone"]]
        L.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr:.1f}" fill="{col}" '
                 f'stroke="#333" stroke-width="1" opacity="0.85"/>')
        fs = max(7, min(12, rr / 3.2))
        label = n.replace("（", "\n（").split("\n")[0]
        L.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{fs:.0f}" fill="#111" '
                 f'text-anchor="middle" dominant-baseline="middle">{label}</text>')
    # 图例
    L.append('<text x="20" y="600" font-size="11" fill="#555">分区：' +
             "  ".join(f"{z}={zone_color[z]}" for z in zones) + '</text>')
    L.append('</svg>')
    open(path, "w", encoding="utf-8").write("\n".join(L))


def main():
    r, pos, strength, dist = layout(SPACES, ADJ)
    near_far = audit(r, pos, strength, dist)
    svg = OUT / "功能关系图_一期1F.svg"
    write_svg(r, pos, SPACES, near_far, svg)

    unsat = [x for x in near_far if not x["satisfied"]]
    payload = {
        "source": "Gaia architect adjacency_diagram.py 逻辑（纯 Python 重写，未装 networkx/scipy）",
        "method": "弹簧-斥力布局（Kamada-Kawai 思想轻量替代），确定性 seed=7",
        "spaces": SPACES, "adjacencies": ADJ,
        "audit": near_far,
        "honest_report": {
            "total": len(near_far), "satisfied": len(near_far) - len(unsat),
            "unsatisfied": unsat,
            "note": "布局无法同时满足所有约束：required 对过远 / avoid 对过近须在平面深化时人工调整，"
                    "本图只作前期关系推演，不是平面排布",
        },
        "boundary": "功能关系为工艺推断（GB 14881 / GB/T 44142-2024 经验），待甲方工艺确认；"
                    "非施工图、非洁净等级核定",
    }
    json.dump(payload, open(OUT / "功能关系图_一期1F.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    L = ["# 生成逻辑转化 · 功能关系图（相邻性推演）\n",
         "> 转化自 Gaia architect 的 `adjacency_diagram.py`（原件见公开研究）。",
         "> 学到三条：①气泡面积∝√面积（相对大小诚实）；②required/desired/avoid 三档关系；",
         "> ③**诚实报告未满足的约束**——一个布局无法同时满足所有相邻要求。",
         "> 本地此前缺这一前期环节（functional_fit 只做面积闭合与疏散）。纯 Python 实现，未装依赖。\n",
         "## 一、学到的开源逻辑 → 本地转化\n",
         "| Gaia 原件逻辑 | 本地此前 | 本轮转化 |",
         "|---|---|---|",
         "| 气泡∝√面积 | 无功能关系图 | 一期1F 15 房间按真实面积画气泡 |",
         "| 三档相邻关系 | 工艺流线只在说明文字 | 原料→预处理 required、洁污 avoid 等 10 条 |",
         "| 力导向确定性布局 | 无 | 弹簧-斥力迭代、seed=7 可复现 |",
         "| 诚实报告未满足约束 | 无 | required 过远/avoid 过近逐条列出 |\n",
         "## 二、约束满足度审计\n",
         "| 关系对 | 档位 | 边距px | 目标px | 满足 |",
         "|---|---|---|---|---|"]
    for x in near_far:
        L.append("| %s ↔ %s | %s | %.1f | %d | %s |" % (
            x["a"], x["b"], x["strength"], x["边距px"], x["目标边距px"],
            "是" if x["satisfied"] else "**否**"))
    L += ["\n> " + payload["honest_report"]["note"] + "\n",
          "**满足 %d / %d，未满足 %d 对**（未满足项须在平面深化时人工调整）。\n" % (
              len(near_far) - len(unsat), len(near_far), len(unsat)),
          "## 三、诚实边界\n",
          "- " + payload["boundary"] + "。",
          "- 原件用 networkx/scipy 的 Kamada-Kawai；本机未装，按'不擅自安装'约束改用纯 Python 弹簧模型，",
          "  布局结果不同但三档关系与诚实报告逻辑一致。",
          "- 本图是关系推演不是平面排布；房间真实位置由 functional_fit + 建筑平面决定。\n"]
    open(OUT / "S_功能关系图转化.md", "w", encoding="utf-8").write("\n".join(L))

    print("功能关系图: %d 房间 / %d 关系 / 满足 %d 未满足 %d" % (
        len(SPACES), len(ADJ), len(near_far) - len(unsat), len(unsat)))
    print("SVG:", svg)
    print("JSON:", OUT / "功能关系图_一期1F.json")
    print("报告:", OUT / "S_功能关系图转化.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
