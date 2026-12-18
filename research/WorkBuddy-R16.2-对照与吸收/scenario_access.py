#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
场景可达性探针（R16.2 公开研究 ROUND08 能力吸收，副本复验用）
====================================================================
来源：Risuia/arch-scheme-design@03bf4ff research/ROUND08_使用场景与空间优化.md
核心教训："门口宽度不能代替完整路径；家具布置与门洞尺寸会影响使用"。
本地缺口：design_decision.py 把"人流顺畅"写成可验指标"路径转折数"，
         但实际只算了广场面积，从未验证门→广场→主入口是否连通/转折/交叉。

本脚本独立成件，不进入 22 步主链、不改任何既有几何与指标、不覆盖旧文件。
读 layout_metrics.json（唯一同源）三案几何，做场地级 1m 栅格 BFS：
  1) 人行主门 → 入口广场 → 办公主入口   连通性与转折段数
  2) 货运门   → 一期/二期厂房外缘装卸面  连通性
  3) 人行路径与货运路径的场地级交叉格数（人货分流实测，非"分侧即分流"）

诚实边界（必须随成果保留）：
  - 场地级粗栅格（1m）、仅建筑体块为障碍；不含室内墙/家具/门扇开启/高差；
  - 圆盘通行宽度取 1m（场地级宽松值），不是 ROUND08 的 0.9m 室内圆盘验收；
  - 只验证"场地层面走不走得通、是否交叉"，不是消防/无障碍/室内疏散合规结论；
  - 场地为等效矩形 115×108.4（非真实红线），结论为方案阶段相对比较。
"""
import json
import math
from collections import deque
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "scheme_outputs"
M = json.load(open(OUT / "layout_metrics.json", encoding="utf-8"))
W, H = M["site"]["w"], M["site"]["h"]
STEP = 1.0
NX, NY = int(W / STEP), int(H / STEP)

# 8 邻域
NB = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def cell_center(i, j):
    return (i + 0.5) * STEP, (j + 0.5) * STEP


def in_site(i, j):
    return 0 <= i < NX and 0 <= j < NY


def build_blocked(plan):
    """建筑体块占格为障碍（方案阶段建筑 footprint，同源几何）。"""
    blocked = [[False] * NY for _ in range(NX)]
    for b in plan["buildings"]:
        x, y, w, d = b["x"], b["y"], b["w"], b["d"]
        for i in range(NX):
            cx, _ = cell_center(i, 0)
            if not (x <= cx < x + w):
                continue
            for j in range(NY):
                _, cy = cell_center(0, j)
                if y <= cy < y + d:
                    blocked[i][j] = True
    return blocked


def to_cell(pt):
    return int(min(max(pt[0] / STEP - 0.5, 0), NX - 1)), int(min(max(pt[1] / STEP - 0.5, 0), NY - 1))


def gate_point(gate):
    """门在场地边界的坐标；pos 为沿边位置(m)。"""
    s, p = gate["side"], gate["pos"]
    if s == "W":
        return (0.6, p)
    if s == "E":
        return (W - 0.6, p)
    if s == "S":
        return (p, 0.6)
    if s == "N":
        return (p, H - 0.6)
    raise ValueError("unknown gate side: %s" % s)


def nearest_free(blocked, cell, max_r=6):
    """目标点落在建筑内时，找最近的通行格（主入口贴建筑外缘）。"""
    ci, cj = cell
    if in_site(ci, cj) and not blocked[ci][cj]:
        return (ci, cj)
    for r in range(1, max_r + 1):
        for di in range(-r, r + 1):
            for dj in range(-r, r + 1):
                if max(abs(di), abs(dj)) != r:
                    continue
                i, j = ci + di, cj + dj
                if in_site(i, j) and not blocked[i][j]:
                    return (i, j)
    return None


def rect_cells(rect):
    x, y, w, d = rect["x"], rect["y"], rect["w"], rect["d"]
    cells = set()
    for i in range(NX):
        cx, _ = cell_center(i, 0)
        if not (x <= cx < x + w):
            continue
        for j in range(NY):
            _, cy = cell_center(0, j)
            if y <= cy < y + d:
                cells.add((i, j))
    return cells


def bfs(blocked, start, goals):
    """多目标 BFS；goals 为允许落点集合。返回路径(含起终)或 None。"""
    if start is None or not goals:
        return None
    q = deque([start])
    prev = {start: None}
    found = None
    while q:
        cur = q.popleft()
        if cur in goals:
            found = cur
            break
        for di, dj in NB:
            ni, nj = cur[0] + di, cur[1] + dj
            if not in_site(ni, nj) or blocked[ni][nj] or (ni, nj) in prev:
                continue
            prev[(ni, nj)] = cur
            q.append((ni, nj))
    if found is None:
        return None
    path = []
    while found is not None:
        path.append(found)
        found = prev[found]
    path.reverse()
    return path


def turns(path):
    """按 8 邻域主方向段统计转折次数（连续同向为 0 转折）。"""
    if len(path) < 3:
        return 0
    dirs = []
    for a, b in zip(path, path[1:]):
        di, dj = b[0] - a[0], b[1] - a[1]
        ang = int(round(math.atan2(dj, di) / (math.pi / 4))) % 8
        dirs.append(ang)
    # 合并抖动：忽略长度<2 的方向段
    seg = []
    for d in dirs:
        if seg and seg[-1][0] == d:
            seg[-1][1] += 1
        else:
            seg.append([d, 1])
    merged = [s[0] for s in seg if s[1] >= 2] or [s[0] for s in seg]
    return sum(1 for a, b in zip(merged, merged[1:]) if a != b)


def path_len(path):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) * STEP for a, b in zip(path, path[1:]))


def analyze(plan):
    blocked = build_blocked(plan)
    plazas = [p for p in plan.get("plazas", []) if p.get("role") == "plaza"]
    plaza = plazas[0] if plazas else None
    gates = {g["name"]: g for g in plan.get("gates", [])}
    ped_gate = gates.get("人行主入口")
    frt_gate = gates.get("货运出入口")
    door = plan["entrance"].get("door")

    # --- 场景1：人行门 → 广场 ---
    # 判据口径：door 字段三案语义不统一（A/C 门中心在建筑内部、B 在广场内），
    # 不可直接用建筑内部点作 BFS 终点。场地级"到达主入口"=到达广场贴临形象建筑
    # 的那条外缘带（与 entrance_check"贴临面宽"同口径，不依赖 door 坐标）。
    s1 = s2 = None
    door_inside = None
    result = {"id": plan["id"], "scenarios": {}, "cross_cells": None,
              "door_center_inside_office": door_inside, "checks": []}
    if ped_gate and plaza:
        st = nearest_free(blocked, to_cell(gate_point(ped_gate)))
        s1 = bfs(blocked, st, rect_cells(plaza))
        # 观察项：door 中心是否落在办公建筑内（口径不一致，仅记录不判 FAIL）
        office = [b for b in plan["buildings"] if "办公" in b["name"]]
        if office and door:
            ob = office[0]
            door_inside = bool(ob["x"] <= door[0] < ob["x"] + ob["w"]
                               and ob["y"] <= door[1] < ob["y"] + ob["d"])
            result["door_center_inside_office"] = door_inside
        if s1:
            # 终点格：广场内、且落在办公建筑外缘 2m 邻域（贴临立面带）
            targets = set()
            if office:
                ob = office[0]
                for (i, j) in rect_cells(plaza):
                    cx, cy = cell_center(i, j)
                    dx = max(ob["x"] - cx, 0, cx - (ob["x"] + ob["w"]))
                    dy = max(ob["y"] - cy, 0, cy - (ob["y"] + ob["d"]))
                    if math.hypot(dx, dy) <= 2.5:
                        targets.add((i, j))
            s2 = bfs(blocked, s1[-1], targets)
    ped_path = (s1 + s2[1:]) if (s1 and s2) else (s1 or [])
    result["scenarios"]["S1_ped_gate_to_plaza"] = {
        "ok": bool(s1), "length_m": round(path_len(s1), 1) if s1 else None,
        "turns": turns(s1) if s1 else None}
    result["scenarios"]["S2_plaza_to_office_door"] = {
        "ok": bool(s2), "length_m": round(path_len(s2), 1) if s2 else None,
        "turns": turns(s2) if s2 else None}
    result["scenarios"]["S1S2_total"] = {
        "ok": bool(s1 and s2), "length_m": round(path_len(ped_path), 1) if ped_path else None,
        "turns": turns(ped_path) if ped_path else None}

    # --- 场景3：货运门 → 一期/二期厂房外缘 ---
    frt_paths = []
    f_buildings = [b for b in plan["buildings"] if "厂房" in b["name"]]
    if frt_gate:
        st = nearest_free(blocked, to_cell(gate_point(frt_gate)))
        for b in f_buildings:
            # 目标环：建筑 footprint 向外扩 2m 的通行格（装卸面近似）
            ring = set()
            x, y, w, d = b["x"], b["y"], b["w"], b["d"]
            for i in range(NX):
                cx, _ = cell_center(i, 0)
                if not (x - 2 <= cx < x + w + 2):
                    continue
                for j in range(NY):
                    _, cy = cell_center(0, j)
                    inside = (x <= cx < x + w and y <= cy < y + d)
                    if not inside and (y - 2 <= cy < y + d + 2):
                        if not blocked[i][j]:
                            ring.add((i, j))
            p = bfs(blocked, st, ring)
            frt_paths.append(p or [])
            result["scenarios"]["S3_freight_to_" + b["name"].split("\n")[0]] = {
                "ok": bool(p), "length_m": round(path_len(p), 1) if p else None,
                "turns": turns(p) if p else None}
    frt_cells = set()
    for p in frt_paths:
        frt_cells |= set(p)

    # --- 人货路径交叉（场地级同格）---
    if ped_path and frt_cells:
        inter = set(ped_path) & frt_cells
        result["cross_cells"] = len(inter)
    else:
        result["cross_cells"] = None

    # --- 校核（可达为硬条件；交叉为分流实测，如实记录）---
    total_ok = result["scenarios"]["S1S2_total"]["ok"]
    result["checks"].append(("人行门→广场→办公主入口 场地级连通", total_ok,
                             "路径 %s m / 转折 %s 段" % (
                                 result["scenarios"]["S1S2_total"]["length_m"],
                                 result["scenarios"]["S1S2_total"]["turns"])))
    all_frt = all(v["ok"] for k, v in result["scenarios"].items() if k.startswith("S3_"))
    result["checks"].append(("货运门→两厂房装卸面 场地级连通", all_frt,
                             "%d 栋可达" % sum(1 for k, v in result["scenarios"].items()
                                             if k.startswith("S3_") and v["ok"])))
    cross = result["cross_cells"]
    result["checks"].append(("人货路径场地级交叉格数（越少越好，0 为理想）",
                             cross is not None and cross == 0,
                             "%s 格交叉" % ("无法判定" if cross is None else cross)))
    return result


def main():
    results = [analyze(p) for p in M["plans"]]
    hard_fail = 0
    for r in results:
        for name, ok, detail in r["checks"][:2]:  # 前两项为硬条件
            if not ok:
                hard_fail += 1
    payload = {
        "generated": __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source": "Risuia/arch-scheme-design@03bf4ff research/ROUND08 场景可达性方法吸收",
        "method": "场地级 1m 栅格 8 邻域 BFS；障碍=建筑 footprint；目标=广场/主入口/装卸环",
        "boundary": "场地级粗栅格，不含室内墙/家具/门扇/高差；非消防/无障碍/室内疏散验收；等效矩形非真实红线",
        "plans": results, "hard_fail": hard_fail,
    }
    jf = OUT / "scenario_access.json"
    json.dump(payload, open(jf, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    md = ["# 场景可达性复验（ROUND08 方法吸收，副本）", "",
          "> 来源：`research/ROUND08`「门口宽度不能代替完整路径」。副本复验，不改主链、不覆盖旧成果。",
          "> 边界：场地级 1m 栅格；障碍仅建筑体块；不含室内墙/家具/门扇/高差；非消防与无障碍验收；等效矩形非真实红线。", "",
          "| 方案 | 人行门→广场→办公主入口 | 路径长(m) | 转折段 | 货运→厂房 | 人货交叉格 |",
          "|---|---|---|---|---|---|"]
    for r in results:
        a = r["scenarios"]["S1S2_total"]
        frt = all(v["ok"] for k, v in r["scenarios"].items() if k.startswith("S3_"))
        md.append("| %s | %s | %s | %s | %s | %s |" % (
            r["id"], "通过" if a["ok"] else "不通过", a["length_m"], a["turns"],
            "通过" if frt else "不通过",
            r["cross_cells"] if r["cross_cells"] is not None else "无法判定"))
    md += ["", "## 结论", "",
           "- 硬条件（人/货场地级连通）不通过项：%d" % hard_fail,
           "- 人货交叉格数是**场地级路径重合**，不等于真实人货冲突；交叉点需以流线组织与时段管理解决，",
           "  与既有「人货分门」结论并列记录，不互相替代。",
           "- 本探针补上了 design_decision.py 中 A2「路径转折数」声称可验却从未实测的缺口。", ""]
    mf = OUT / "S_场景可达性复验.md"
    open(mf, "w", encoding="utf-8").write("\n".join(md))

    print("scenario_access: hard_fail=%d" % hard_fail)
    for r in results:
        a = r["scenarios"]["S1S2_total"]
        print("  %s: ped=%s len=%s turns=%s cross=%s" % (
            r["id"], a["ok"], a["length_m"], a["turns"], r["cross_cells"]))
    return 0 if hard_fail == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
