# -*- coding: utf-8 -*-
"""PPTX → HTML 镜像（前端目检用）。

从成品 PPTX 反向读取每个形状的位置/字号/颜色/图片，按同比例还原成 HTML，
不重录任何内容——保证前端看到的就是 PPT 的真实版面，不是另写一份。
本机无 LibreOffice/PowerPoint COM，无法直接渲染 PPT，故用此镜像做观感目检。
"""
import base64
import io
from pathlib import Path

from pptx import Presentation

EMU_PER_INCH = 914400

ROOT = Path(__file__).resolve().parents[1]
PPTX = ROOT / "scheme_outputs" / "整份方案文本_复刻.pptx"
MIRROR = ROOT / "scheme_outputs" / "设计过程" / "03_整份方案文本_PPT镜像.html"

SW_IN, SH_IN = 13.333, 7.5
PX = 96.0  # 1 inch = 96px in preview


def emu_px(v):
    return (v or 0) / EMU_PER_INCH * PX


def rgb(color):
    try:
        if color and color.type is not None and color.rgb:
            return "#%s" % color.rgb
    except Exception:
        pass
    return None


def shape_html(sh):
    x, y = emu_px(sh.left), emu_px(sh.top)
    w, h = emu_px(sh.width), emu_px(sh.height)
    pos = "position:absolute;left:%.1fpx;top:%.1fpx;width:%.1fpx;height:%.1fpx;" % (x, y, w, h)
    # 图片
    if sh.shape_type == 13:
        try:
            blob = sh.image.blob
            ext = sh.image.ext
            b64 = base64.b64encode(blob).decode("ascii")
            return '<img src="data:image/%s;base64,%s" style="%sobject-fit:contain;">' % (
                ext if ext != "jpg" else "jpeg", b64, pos)
        except Exception:
            return ""
    # 文本
    if not sh.has_text_frame:
        # 形状填充（色块）
        fill = None
        try:
            if sh.fill.type is not None and sh.fill.fore_color.type is not None:
                fill = rgb(sh.fill.fore_color)
        except Exception:
            pass
        if fill:
            return '<div style="%sbackground:%s;">' % (pos, fill)
        return ""
    parts = []
    tf = sh.text_frame
    for p in tf.paragraphs:
        runs = []
        for r in p.runs:
            sz = r.font.size.pt if r.font.size else 13
            col = rgb(r.font.color) or "#1C2A3A"
            weight = "600" if r.font.bold else "400"
            italic = " italic" if r.font.italic else ""
            esc = (r.text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
            runs.append('<span style="font-size:%.1fpx;color:%s;font-weight:%s%s;">%s</span>' % (
                sz * 96 / 72, col, weight, italic, esc))
        if runs:
            align = {1: "center", 2: "right", 3: "justify"}.get(int(p.alignment or 0), "left")
            parts.append('<div style="text-align:%s;line-height:1.18;">%s</div>' % (
                align, "".join(runs)))
    return '<div style="%soverflow:hidden;">%s</div>' % (pos, "".join(parts))


def build():
    prs = Presentation(str(PPTX))
    W = emu_px(prs.slide_width)
    H = emu_px(prs.slide_height)
    pages = []
    for i, sl in enumerate(prs.slides, 1):
        shapes = "".join(shape_html(sh) for sh in sl.shapes)
        pages.append(
            '<div class="pg"><div class="scale">'
            '<div class="canvas" style="width:%.1fpx;height:%.1fpx;">%s</div>'
            '</div><div class="pgnum">%02d / %02d</div></div>' % (
                W, H, shapes, i, len(prs.slides)))
    css = """
    *{box-sizing:border-box}body{margin:0;background:#E9E9E7;font-family:'Microsoft YaHei','Segoe UI',sans-serif;}
    .wrap{padding:24px;max-width:1400px;margin:0 auto}
    .hd{background:#1C2A3A;color:#fff;padding:20px 28px;margin-bottom:24px;border-radius:4px}
    .hd h1{margin:0 0 6px;font-size:22px;font-weight:600}
    .hd p{margin:0;font-size:13px;color:#C9D3DD}
    .pg{margin-bottom:26px;background:#fff;padding:16px;border-radius:3px;box-shadow:0 1px 4px rgba(0,0,0,.12)}
    .scale{overflow:hidden}.canvas{position:relative;transform-origin:top left;}
    .pgnum{text-align:right;font-size:12px;color:#8A9198;padding-top:8px}
    @media(max-width:1100px){.canvas{transform:scale(.66)}}
    @media(max-width:760px){.canvas{transform:scale(.46)}}
    """
    html = ("<!DOCTYPE html><html lang='zh-CN'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<title>整份方案文本 · PPT 镜像</title><style>%s</style></head><body>"
            "<div class='wrap'><div class='hd'><h1>整份方案文本 · 24 页方案册（PPT 镜像）</h1>"
            "<p>直接从成品 PPTX 反向读取生成，位置/字号/颜色/图片与 PPT 一致；供前端观感目检。PDF 因本机无转换工具暂缺。</p>"
            "</div>%s</div></body></html>" % (css, "".join(pages)))
    MIRROR.parent.mkdir(parents=True, exist_ok=True)
    MIRROR.write_text(html, encoding="utf-8")
    return {"file": str(MIRROR.relative_to(ROOT)), "bytes": MIRROR.stat().st_size,
            "pages": len(prs.slides), "canvas_px": (W, H)}


if __name__ == "__main__":
    r = build()
    print("MIRROR:", r["file"], r["bytes"], "bytes |", r["pages"], "pages | canvas", r["canvas_px"])
