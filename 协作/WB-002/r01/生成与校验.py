from pathlib import Path
import copy
import csv
import hashlib
import json
import math
import re
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "R01数据.json").read_text(encoding="utf-8"))
BG = "#F5F3EE"
INK = "#24312F"
MUTED = "#64716C"
TEAL = "#176B63"
TEAL_BG = "#DDEDE8"
BLUE = "#35647C"
BLUE_BG = "#E1EBF0"
AMBER = "#A76A22"
AMBER_BG = "#F4E9D7"
RED = "#A34B43"
RED_BG = "#F3E1DE"
PURPLE = "#70569D"
PURPLE_BG = "#ECE6F2"
WHITE = "#FFFFFF"
LINE = "#C8CEC8"
PALE = "#ECE9E2"


def fmt(value):
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def txt(x, y, value, size=18, color=INK, weight=400, anchor="start", extra=""):
    return f'<text x="{fmt(x)}" y="{fmt(y)}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}" {extra}>{escape(str(value))}</text>'


def rect(x, y, w, h, fill=WHITE, stroke=LINE, rx=12, sw=1.4, dash=None):
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash_attr}/>'


def line(x1, y1, x2, y2, color=LINE, sw=1.6, dash=None, arrow=None):
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    marker = ""
    if arrow in ("end", "both"):
        marker += ' marker-end="url(#arrow)"'
    if arrow in ("start", "both"):
        marker += ' marker-start="url(#arrowStart)"'
    return f'<line x1="{fmt(x1)}" y1="{fmt(y1)}" x2="{fmt(x2)}" y2="{fmt(y2)}" stroke="{color}" stroke-width="{sw}"{dash_attr}{marker}/>'


def circle(cx, cy, r, fill=WHITE, stroke=TEAL, sw=1.8, dash=None):
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash_attr}/>'


def path(d, color=INK, sw=1.6, fill="none", dash=None, arrow=False):
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    marker = ' marker-end="url(#arrow)"' if arrow else ""
    return f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{sw}"{dash_attr}{marker}/>'


def group(oid, content, extra=""):
    return f'<g data-object="{escape(oid)}" {extra}>{content}</g>'


def tag(x, y, value, color=TEAL, bg=TEAL_BG, width=None):
    width = width or max(90, len(value) * 18 + 26)
    return rect(x, y - 25, width, 36, bg, bg, 18, 0) + txt(x + 13, y, value, 16, color, 700)


def card(x, y, w, h, title, lines, accent=TEAL, fill=WHITE, title_size=21, text_size=16):
    out = rect(x, y, w, h, fill, accent, 14, 1.4)
    out += rect(x, y, 7, h, accent, accent, 3, 0)
    out += txt(x + 22, y + 34, title, title_size, accent, 700)
    for idx, value in enumerate(lines):
        out += txt(x + 22, y + 65 + idx * 27, value, text_size, INK if idx == 0 else MUTED)
    return out


def header(title, subtitle, number, width=1400):
    out = txt(48, 50, "WB-002-R01  /  万科金色梦想2103", 17, TEAL, 700)
    out += txt(48, 94, title, 32, INK, 700)
    out += txt(48, 127, subtitle, 17, MUTED)
    out += tag(width - 160, 55, number, TEAL, TEAL_BG, 110)
    out += line(48, 151, width - 48, 151, LINE, 1.4)
    return out


def footer(height, value="返修核对图，非施工放线图；正式V4、V7和三维模型未修改。未确认项不得据此下单或施工。"):
    return line(48, height - 52, 1352, height - 52, LINE, 1.2) + txt(48, height - 22, value, 15, MUTED)


def document(meta, height, body):
    defs = f'''<defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="{TEAL}"/></marker>
    <marker id="arrowStart" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M10 0L0 5L10 10Z" fill="{TEAL}"/></marker>
    </defs>'''
    style = '<style>text{font-family:"PingFang SC","Microsoft YaHei",Arial,sans-serif;}</style>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="{height}" viewBox="0 0 1400 {height}">{defs}{style}{rect(0,0,1400,height,BG,BG,0,0)}{header(meta["title"],meta.get("subtitle","数据、图面与控制关系交叉核对"),meta["file"][:2])}{body}{footer(height)}</svg>'


def dim_h(x1, x2, y, source_y, label, color=TEAL):
    out = line(x1, source_y, x1, y, color, 1.1, "3 3")
    out += line(x2, source_y, x2, y, color, 1.1, "3 3")
    out += line(x1, y, x2, y, color, 1.5, arrow="both")
    out += txt((x1 + x2) / 2, y - 8, label, 15, color, 700, "middle")
    return out


def dim_v(x, y1, y2, source_x, label, color=TEAL, label_side=1):
    out = line(source_x, y1, x, y1, color, 1.1, "3 3")
    out += line(source_x, y2, x, y2, color, 1.1, "3 3")
    out += line(x, y1, x, y2, color, 1.5, arrow="both")
    out += txt(x + label_side * 10, (y1 + y2) / 2, label, 15, color, 700, "start" if label_side > 0 else "end")
    return out


def lamp_symbol(x, y, oid, label, color=AMBER, cancelled=False, radius=13):
    out = circle(x, y, radius, RED_BG if cancelled else AMBER_BG, RED if cancelled else color, 2)
    out += line(x - 7, y, x + 7, y, RED if cancelled else color, 1.5)
    out += line(x, y - 7, x, y + 7, RED if cancelled else color, 1.5)
    if cancelled:
        out += line(x - 9, y - 9, x + 9, y + 9, RED, 2)
        out += line(x + 9, y - 9, x - 9, y + 9, RED, 2)
    out += txt(x + 18, y - 3, label, 16, RED if cancelled else color, 700)
    return group(oid, out)


def switch_symbol(x, y, oid, label, sub=None, color=BLUE):
    out = rect(x - 12, y - 12, 24, 24, BLUE_BG, color, 4, 1.8)
    out += txt(x + 18, y + 2, label, 16, color, 700)
    if sub:
        out += txt(x + 18, y + 22, sub, 13, MUTED)
    return group(oid, out)


def write_csv_files(data):
    with (ROOT / "灯控关系.csv").open("w", encoding="utf-8", newline="") as f:
        fields = ["id", "kind", "targets", "state", "drawing"]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in data["controls"]:
            writer.writerow({"id": row["id"], "kind": row["kind"], "targets": "|".join(row["targets"]), "state": row["state"], "drawing": row["drawing"]})
    with (ROOT / "12场景差异表.csv").open("w", encoding="utf-8", newline="") as f:
        fields = ["id", "name", "trigger", "old_on", "old_off", "new_on", "new_off", "delayed_off", "remind", "optional", "pending", "condition"]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for scene in data["scenes"]:
            row = {k: scene[k] for k in ["id", "name", "trigger", "condition"]}
            for key in ["old_on", "old_off", "new_on", "new_off", "remind", "optional", "pending"]:
                row[key] = "|".join(scene[key])
            row["delayed_off"] = "|".join(f"{k}:{v}s" for k, v in scene["delayed_off"].items())
            writer.writerow(row)
    with (ROOT / "图面对象索引.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["drawing", "object_id"])
        for drawing in data["drawings"]:
            for oid in drawing["objects"]:
                writer.writerow([drawing["file"], oid])


def drawing_01(data):
    g = data["geometry"]
    scale = 0.36
    ox, oy = 75, 180
    def p(x, y):
        return ox + (x - 3900) * scale, oy + (y - 550) * scale
    out = tag(48, 188, "A  平面：盆轴、拟吊点与04筒灯")
    out += rect(55, 205, 665, 650, WHITE, LINE, 12, 1)
    x1, y1 = p(4010, 600)
    x2, y2 = p(4710, 1950)
    out += rect(x1, y1, x2 - x1, y2 - y1, "#E7DAC8", "#9A7656", 2, 1.6)
    out += txt(x1 + 8, y1 + 23, "西墙台面 700深 × 1350长", 14, MUTED)
    bx1, by1 = p(g["basin"]["min_x"], g["basin"]["min_y"])
    bx2, by2 = p(g["basin"]["max_x"], g["basin"]["max_y"])
    basin = rect(bx1, by1, bx2 - bx1, by2 - by1, "#CFE0E3", BLUE, 18, 2)
    basin += txt((bx1 + bx2) / 2, (by1 + by2) / 2, "台中盆", 17, BLUE, 700, "middle")
    basin += txt((bx1 + bx2) / 2, (by1 + by2) / 2 + 23, "830 × 490", 14, BLUE, 400, "middle")
    basin += txt((bx1 + bx2) / 2, (by1 + by2) / 2 + 44, "中心(4360,1425)*", 13, MUTED, 400, "middle")
    out += group("BASIN", basin)
    axis_x, axis_y = p(4360, 1425)
    out += line(axis_x, by1 - 18, axis_x, by2 + 20, BLUE, 1.2, "5 4")
    out += txt(axis_x - 8, by1 - 23, "盆轴 X4360*", 14, BLUE, 700, "end")
    px, py = p(4560, 1150)
    pendant = circle(px, py, 15, AMBER_BG, AMBER, 2.4, "4 3")
    pendant += line(px - 9, py, px + 9, py, AMBER, 1.6)
    pendant += line(px, py - 9, px, py + 9, AMBER, 1.6)
    pendant += txt(px + 21, py - 8, "30 水槽吊灯", 16, AMBER, 700)
    pendant += txt(px + 21, py + 13, "Ø待选；圆不表示灯径", 12, MUTED)
    out += group("30", pendant)
    for dl in g["downlights"]:
        x, y = p(dl["x"], dl["y"])
        out += lamp_symbol(x, y, dl["id"], dl["id"] + " 原筒灯", TEAL)
    fx, fy = p(4060, 1425)
    faucet = path(f"M{fx-12},{fy+10} L{fx-12},{fy-15} Q{fx-12},{fy-28} {fx+2},{fy-28} L{fx+15},{fy-28} L{fx+15},{fy-17}", BLUE, 3)
    faucet += txt(fx + 24, fy - 70, "龙头仅靠背墙侧示意", 13, BLUE, 700)
    faucet += txt(fx + 24, fy - 50, "中心/伸出/高度待选", 12, MUTED)
    out += group("FAUCET", faucet)
    op1, _ = p(4710, 900)
    op2, _ = p(5350, 900)
    _, opy1 = p(4710, 900)
    _, opy2 = p(4710, 1770)
    operation = rect(op1, opy1, op2 - op1, opy2 - opy1, "none", MUTED, 8, 1.2, "6 4")
    operation += txt((op1 + op2) / 2, (opy1 + opy2) / 2, "操作站位", 15, MUTED, 700, "middle")
    operation += txt((op1 + op2) / 2, (opy1 + opy2) / 2 + 23, "弯腰/龙头包络待试站", 12, MUTED, 400, "middle")
    out += group("OPERATION", operation)
    out += dim_h(axis_x, px, py - 60, py, "X差 200*")
    ya = p(4560, 750)[1]
    yb = p(4560, 1550)[1]
    out += dim_v(px + 72, ya, py, px, "400*")
    out += dim_v(px + 72, py, yb, px, "400*")
    out += dim_v(bx1 - 32, by1, by2, bx1, "盆长830*", BLUE, -1)
    out += dim_h(bx1, bx2, by2 + 48, by2, "盆深490*", BLUE)
    key1 = card(760, 205, 285, 120, "S02.1 → 30", ["水槽吊灯独立键", "吊点不是盆中心"], AMBER, AMBER_BG)
    out += group("S02.1", key1)
    key2 = card(1065, 205, 285, 120, "S02.2 → 03+04", ["03a/03b与04a/04b", "合并为一键"], TEAL, TEAL_BG)
    out += group("S02.2", key2)
    out += card(760, 350, 590, 178, "定位纠偏", ["30=(4560,1150)*，为04a/04b的Y中点", "盆中心推算=(4360,1425)*，不是(4560,1150)", "30相对盆轴：X+200、Y-275", "带*均为V3参数推算，不是现场实测"], RED, RED_BG, 21, 16)
    out += card(760, 550, 590, 142, "尚需选样与现场核对", ["吊灯外径/重量/下缘/基层：待确认", "龙头中心/高度/伸出及操作包络：待确认", "站立与弯腰范围：待试站，不填模拟净宽"], AMBER, WHITE, 21, 16)
    out += txt(760, 735, "俯视只表达已知的平面关系；不可从图上量取吊灯直径。", 15, MUTED)
    out += txt(760, 762, "04a/04b保留并与03组同键；30独立由S02.1控制。", 15, MUTED)
    return document(next(d for d in data["drawings"] if d["file"].startswith("01")) | {"subtitle": "纠偏：30是两盏04筒灯的中点，不是盆中心；*为V3推算"}, 920, out)


def elevation_base(data, orientation):
    g = data["geometry"]
    floor_y = 790
    zscale = 0.225
    def z(v):
        return floor_y - v * zscale
    out = line(70, floor_y, 1030, floor_y, INK, 2)
    out += txt(75, floor_y + 28, "厨房完成面 ±0*", 14, MUTED)
    out += line(70, z(2330), 1030, z(2330), MUTED, 1.4, "6 4")
    out += txt(75, z(2330) - 12, "顶面协调线 H2330*（V4暂取）", 14, MUTED)
    return out, floor_y, zscale, z


def drawing_02(data):
    out, floor_y, zs, z = elevation_base(data, "front")
    scale = 0.36
    ox = 250
    def py(y):
        return ox + (y - 600) * scale
    out += tag(48, 188, "A  正立面：沿西墙看，水平轴=Y")
    out += rect(py(600), z(900), 1350 * scale, 900 * zs, "#D7C3AB", "#8B6A4D", 2, 1.6)
    out += txt(py(600) + 12, z(900) + 28, "台面 H900*", 15, MUTED)
    basin_x = py(1425)
    basin = rect(py(1010), z(900) - 8, 830 * scale, 16, "#CFE0E3", BLUE, 7, 1.5)
    basin += txt(basin_x, z(900) + 48, "盆轴 Y1425*", 14, BLUE, 700, "middle")
    out += group("BASIN", basin)
    fx = basin_x
    faucet = path(f"M{fx-28},{z(900)} L{fx-28},{z(1140)} Q{fx-28},{z(1260)} {fx+5},{z(1260)} L{fx+38},{z(1260)} L{fx+38},{z(1190)}", BLUE, 4)
    faucet += txt(fx + 55, z(1210), "龙头高度/伸出待选", 14, BLUE, 700)
    out += group("FAUCET", faucet)
    for dl in data["geometry"]["downlights"]:
        x = py(dl["y"])
        symbol = circle(x, z(2330), 10, TEAL_BG, TEAL, 2)
        symbol += txt(x, z(2330) - 22, dl["id"], 15, TEAL, 700, "middle")
        out += group(dl["id"], symbol)
    px = py(1150)
    pendant = line(px, z(2330), px, z(1540), AMBER, 2, "5 4")
    pendant += path(f"M{px-45},{z(1430)} Q{px},{z(1600)} {px+45},{z(1430)} Z", AMBER, 2, AMBER_BG)
    pendant += txt(px + 58, z(1490), "30 水槽吊灯", 16, AMBER, 700)
    pendant += txt(px + 58, z(1490) + 24, "外径Ø待选；下缘H待选", 13, MUTED)
    out += group("30", pendant)
    out += dim_h(px, basin_x, z(720), z(900), "Y差 275*")
    out += dim_h(py(750), px, z(2050), z(2330), "400*")
    out += dim_h(px, py(1550), z(2050), z(2330), "400*")
    out += dim_v(120, z(0), z(900), py(600), "900*", TEAL)
    out += card(1060, 215, 290, 210, "正立面读法", ["30与盆轴沿台面方向", "相差275（推算）", "两盏04与30各距400", "灯罩下缘不得从图量取"], TEAL, WHITE, 20, 15)
    out += card(1060, 450, 290, 190, "待确认", ["龙头与灯罩操作包络", "坐姿/站姿眩光与防溅", "吊点基层和承重", "实际净高与台面复尺"], AMBER, AMBER_BG, 20, 15)
    out += txt(75, 855, "正立面不表示龙头真实型号、灯罩真实直径或安装高度；这些尺寸均待选样。", 15, MUTED)
    return document(next(d for d in data["drawings"] if d["file"].startswith("02")) | {"subtitle": "水槽台长度方向的关系；H900与H2330为原资料值，其余未知项不补假尺寸"}, 920, out)


def drawing_03(data):
    out, floor_y, zs, z = elevation_base(data, "side")
    scale = 0.32
    ox = 190
    def px(x):
        return ox + (x - 4010) * scale
    out += tag(48, 188, "B  侧视：从台面南端看，水平轴=X")
    out += rect(px(4010), z(900), 700 * scale, 900 * zs, "#D7C3AB", "#8B6A4D", 2, 1.6)
    out += txt(px(4010) + 10, z(900) + 28, "台面深700 / H900*", 14, MUTED)
    basin_x = px(4360)
    basin = rect(px(4115), z(900) - 8, 490 * scale, 16, "#CFE0E3", BLUE, 7, 1.5)
    basin += txt(basin_x, z(900) + 50, "盆轴 X4360*", 14, BLUE, 700, "middle")
    out += group("BASIN", basin)
    fx = px(4060)
    faucet = path(f"M{fx},{z(900)} L{fx},{z(1200)} Q{fx},{z(1290)} {fx+30},{z(1290)} L{fx+70},{z(1290)} L{fx+70},{z(1220)}", BLUE, 4)
    faucet += txt(fx + 85, z(1250), "龙头仅靠墙侧示意", 14, BLUE, 700)
    faucet += txt(fx + 85, z(1250) + 23, "真实中心/伸出待选", 13, MUTED)
    out += group("FAUCET", faucet)
    px30 = px(4560)
    pendant = line(px30, z(2330), px30, z(1540), AMBER, 2, "5 4")
    pendant += path(f"M{px30-45},{z(1430)} Q{px30},{z(1600)} {px30+45},{z(1430)} Z", AMBER, 2, AMBER_BG)
    pendant += txt(px30 + 58, z(1490), "30：Ø/下缘待选", 15, AMBER, 700)
    out += group("30", pendant)
    for dl in data["geometry"]["downlights"]:
        symbol = circle(px30, z(2330), 10, TEAL_BG, TEAL, 2)
        symbol += txt(px30 + 18, z(2330) - 18, "04a/04b侧视重叠 X4560", 14, TEAL, 700)
        out += group(dl["id"], symbol)
    out += dim_h(basin_x, px30, z(1050), z(900), "X差 200*")
    op_x1 = px(4710)
    op_x2 = px(5350)
    operation = rect(op_x1, z(2050), op_x2 - op_x1, 2050 * zs, "#F2EEE7", MUTED, 8, 1.2, "6 4")
    operation += txt((op_x1 + op_x2) / 2, z(1050), "操作范围", 16, MUTED, 700, "middle")
    operation += txt((op_x1 + op_x2) / 2, z(1050) + 28, "待现场试站", 14, MUTED, 400, "middle")
    operation += txt((op_x1 + op_x2) / 2, z(1050) + 51, "不填模拟净宽", 13, MUTED, 400, "middle")
    out += group("OPERATION", operation)
    out += line(px30 + 45, z(1430), px30 + 140, z(1430), AMBER, 1.3, "4 3")
    out += txt(px30 + 150, z(1430), "灯下缘—台面/头部净距", 14, AMBER, 700)
    out += txt(px30 + 150, z(1430) + 23, "待选样 + 现场试站", 13, MUTED)
    out += card(1000, 215, 350, 180, "侧视重点", ["30比盆轴向操作侧偏200*", "04a/04b在侧视投影重叠", "龙头与灯罩可能进入同一操作包络"], TEAL, WHITE, 20, 15)
    out += card(1000, 425, 350, 190, "未闭合前不得施工", ["吊灯外径与下缘未定", "龙头型号与伸出未定", "站立、弯腰、开门与通行未试", "吊点基层未核实"], RED, RED_BG, 20, 15)
    out += txt(75, 855, "侧视中的龙头位置与操作框只作协调范围，不是点位或通道尺寸。", 15, MUTED)
    return document(next(d for d in data["drawings"] if d["file"].startswith("03")) | {"subtitle": "台面进深方向的关系；重点检查吊灯、龙头与操作者是否互相冲突"}, 920, out)


def mini_switch_plan(data, origin_x, origin_y, new):
    scale = 0.125
    def p(x, y):
        return origin_x + (x - 4000) * scale, origin_y + (y - 1800) * scale
    out = rect(origin_x - 20, origin_y - 15, 535, 535, WHITE, LINE, 10, 1)
    xw1, yw1 = p(4010, 1800)
    xw2, yw2 = p(7670, 1800)
    out += line(xw1, yw1, xw1, p(4010, 5500)[1], INK, 2)
    out += line(xw2, yw1, xw2, p(7670, 5500)[1], INK, 2)
    out += line(*p(4010, 2200), *p(7670, 2200), MUTED, 1.2, "5 4")
    out += txt(*p(4850, 2160), "厨房南分界 Y2200", 12, MUTED)
    out += txt(*p(5300, 2000), "厨房", 15, MUTED, 700)
    out += txt(*p(5750, 2750), "餐厅", 15, MUTED, 700)
    out += txt(*p(5750, 5000), "客厅", 15, MUTED, 700)
    ix1, iy1 = p(5960, 1800)
    ix2, iy2 = p(6560, 2350)
    out += rect(ix1, iy1, ix2 - ix1, iy2 - iy1, "#E7DAC8", "#9A7656", 2, 1)
    out += txt((ix1 + ix2) / 2, (iy1 + iy2) / 2, "岛台南端", 11, MUTED, 400, "middle")
    tx, ty = p(6035, 2900)
    out += circle(tx, ty, 54, "#F0E6D8", AMBER, 1.2)
    out += txt(tx, ty + 5, "圆桌", 13, MUTED, 400, "middle")
    out += lamp_symbol(tx, ty - 65, "07", "07 餐吊", AMBER, False, 10)
    wx, wy = p(4395, 3755)
    out += rect(wx - 36, wy - 42, 72, 84, "#E1E3DF", MUTED, 2, 1)
    out += txt(wx - 32, wy + 4, "洗烘", 12, MUTED)
    s02 = p(4720, 2075)
    out += switch_symbol(*s02, "S02", "S02 原位", "位置未变", BLUE)
    s03 = p(7670, 2500)
    out += switch_symbol(*s03, "S03", "S03 餐厅东墙", "位置未变", BLUE)
    s04 = p(4310, 4110)
    out += switch_symbol(*s04, "S04", "S04 洗烘柜南端", "位置未变", BLUE)
    x08, y08 = p(6035, 4500)
    out += lamp_symbol(x08, y08, "08", "08 过渡灯", AMBER, new, 10)
    if new:
        out += path(f"M{s03[0]-12},{s03[1]} L{tx+40},{ty-55}", PURPLE, 1.8, dash="5 4", arrow=True)
        out += path(f"M{s04[0]+12},{s04[1]} L{tx-20},{ty-45}", PURPLE, 1.8, dash="5 4", arrow=True)
    else:
        out += path(f"M{s03[0]-12},{s03[1]} L{tx+40},{ty-55}", PURPLE, 1.5, dash="5 4", arrow=True)
    return out


def drawing_04(data):
    out = tag(48, 188, "A  同一坐标对照：本轮改按键功能，不改S02/S03/S04位置")
    out += txt(70, 222, "旧方案", 20, MUTED, 700)
    out += mini_switch_plan(data, 80, 250, False)
    out += txt(760, 222, "R01新方案", 20, TEAL, 700)
    out += mini_switch_plan(data, 760, 250, True)
    out += card(55, 805, 410, 105, "S02 位置未变 (4720,2075)", ["旧03/04/05 → 新30/(03+04)/(05+31)", "S02.3岛台上下同键：待确认"], BLUE, WHITE, 18, 14)
    out += group("S02.3", txt(80, 932, "S02.3 → 05+31", 14, AMBER, 700))
    out += card(495, 805, 410, 105, "S03 位置未变 (7670,2500)", ["餐厅东墙；厨房南分界向南300", "不是厨房内面板；厨房内另设=待确认"], BLUE, WHITE, 18, 14)
    out += card(935, 805, 415, 105, "S04 位置未变 (4310,4110)", ["洗烘柜南端靠客厅；三键拟升四键", "断外网/停网关/状态同步：待测"], BLUE, WHITE, 18, 14)
    key_y = 620
    key_specs = [
        ("S03.1", "S03.1 → 07 主控"), ("S03.2", "S03.2 → 留空"),
        ("S03.3", "S03.3 → 28 保留"), ("S03.4", "S03.4 → 10 保留"),
        ("S04.1", "S04.1 → 10"), ("S04.2", "S04.2 → 11"),
        ("S04.3", "S04.3 → 12"), ("S04.4", "S04.4 → 07 副控")
    ]
    for idx, (oid, label) in enumerate(key_specs):
        x = 70 + (idx % 4) * 320
        y = key_y + (idx // 4) * 54
        out += group(oid, rect(x, y, 295, 40, PURPLE_BG if oid.endswith("4") else TEAL_BG, PURPLE if oid.endswith("4") else TEAL, 8, 1) + txt(x + 12, y + 26, label, 14, PURPLE if oid.endswith("4") else TEAL, 700))
    return document(next(d for d in data["drawings"] if d["file"].startswith("04")) | {"subtitle": "实际双控站位：餐厅东墙S03 + 洗烘柜南端靠客厅S04；两点均非厨房内部新增面板"}, 1000, out)


def drawing_05(data):
    b = data["balcony"]
    out = tag(48, 188, "A  阳台S05：平面移位 + 两种完成面标高")
    out += rect(50, 210, 650, 420, WHITE, LINE, 12, 1)
    xwall = 155
    y0 = 250
    sy = 0.105
    def yy(y):
        return y0 + (y - 9160) * sy
    out += line(xwall, yy(9160), xwall, yy(11510), INK, 4)
    out += txt(xwall - 12, yy(11600), "阳台左墙 X4830", 14, INK, 700, "end")
    out += line(xwall, yy(9545), 590, yy(9545), AMBER, 3)
    out += txt(300, yy(9545) - 12, "地台前沿 Y9545", 14, AMBER, 700)
    out += line(xwall, yy(9160), 590, yy(9160), PURPLE, 2, "6 4")
    out += txt(270, yy(9160) - 12, "内帘轨道协调线 Y9160；帘堆待实测", 13, PURPLE, 700)
    new = switch_symbol(xwall + 12, yy(9750), "S05", "S05新预排 Y9750", "双键：13 / 14", BLUE)
    out += new
    e19 = rect(xwall - 7, yy(10260) - 7, 14, 14, AMBER_BG, AMBER, 2, 1.5)
    e19 += txt(xwall + 20, yy(10260) + 4, "E19B 同墙插座 Y10260", 14, AMBER, 700)
    out += group("E19B", e19)
    out += dim_v(505, yy(9750), yy(10260), xwall + 80, "510*", TEAL)
    out += dim_v(555, yy(9545), yy(9750), 500, "205*", TEAL)
    out += dim_v(605, yy(9160), yy(9750), 500, "590*", PURPLE)
    out += txt(65, 605, "旧S05：客厅沙发旁 (7670,8800,H1300)，不在本局部图比例范围内。", 13, MUTED)
    out += card(50, 655, 650, 230, "标高不能混用", ["客厅完成面 ±0；阳台地台完成面 +120", "新S05：地台上1300 = 客厅完成面上1420", "E19B：地台上350 = 客厅完成面上470", "S05可安装墙段、帘堆、底盒与门扇避让待确认"], BLUE, BLUE_BG, 20, 16)
    out += tag(760, 188, "B  800库S13：原点位明确，目标面待确认")
    out += rect(750, 210, 600, 420, WHITE, LINE, 12, 1)
    out += rect(825, 275, 420, 250, "#F4F1EB", INK, 2, 1.5)
    out += txt(835, 300, "800库局部平面（功能关系）", 14, MUTED, 700)
    out += rect(850, 340, 75, 145, "#E7DAC8", "#9A7656", 2, 1)
    out += txt(858, 414, "左柜", 14, MUTED)
    out += rect(1120, 340, 90, 145, "#E7DAC8", "#9A7656", 2, 1)
    out += txt(1128, 414, "右柜", 14, MUTED)
    s13old = switch_symbol(905, 335, "S13", "原S13 (3800,5210)", "左固定柜板 H1150", BLUE)
    out += s13old
    target = rect(955, 545, 310, 58, AMBER_BG, AMBER, 10, 1.5, "6 4")
    target += txt(1110, 570, "洞洞板所在固定面：待确认", 15, AMBER, 700, "middle")
    target += txt(1110, 592, "不填写目标X/Y/H，不假定在右柜", 13, MUTED, 400, "middle")
    out += target
    out += path("M930,350 C1010,380 1030,500 1090,545", AMBER, 1.8, dash="5 4", arrow=True)
    out += card(750, 655, 600, 230, "保留与待确认", ["S13.1 → 21库灯；A4门磁逻辑不变", "光猫/路由器/中枢继续独立常电", "原H1150只描述旧点；新目标H待确认", "洞洞板固定侧、底盒、挂钩/层板/门扇避让待深化"], BLUE, BLUE_BG, 20, 16)
    out += group("S05.1", txt(75, 915, "S05.1 → 13 阳台顶灯", 14, BLUE, 700))
    out += group("S05.2", txt(310, 915, "S05.2 → 14 地台踏步带", 14, BLUE, 700))
    out += group("S13.1", txt(800, 915, "S13.1 → 21 库灯；目标固定面待确认", 14, BLUE, 700))
    return document(next(d for d in data["drawings"] if d["file"].startswith("05")) | {"subtitle": "S05新点=地台上1300/客厅上1420；S13只确认移到洞洞板侧，目标坐标和高度未定"}, 1000, out)


def join_groups(values):
    return "/".join(values) if values else "—"


def scene_action_parts(scene):
    if scene["name"] == "离家":
        return [
            "关 02/03/04/05/31/06/07/09/10/11/12",
            "关 13/14/15/16/19/20/21/22/23/24/25/28/29",
            "延时 01:30s；提醒 18/26"
        ]
    parts = []
    if scene["new_on"]:
        parts.append("开 " + join_groups(scene["new_on"]))
    if scene["new_off"]:
        parts.append("关 " + join_groups(scene["new_off"]))
    if scene["delayed_off"]:
        parts.append("延时 " + "/".join(f"{k}:{v}s" for k, v in scene["delayed_off"].items()))
    if scene["remind"]:
        parts.append("提醒 " + join_groups(scene["remind"]))
    if not parts:
        parts.append("不强制开关灯")
    return parts


def wrap_text(value, max_units=34):
    lines = []
    current = ""
    units = 0
    for char in value:
        char_units = 0.55 if ord(char) < 128 else 1
        if current and units + char_units > max_units:
            lines.append(current)
            current = char
            units = char_units
        else:
            current += char
            units += char_units
    if current:
        lines.append(current)
    return lines


def drawing_06(data):
    height = 1340
    out = tag(48, 181, "12个场景：新动作由JSON生成；场景08不等于灯组08")
    out += rect(45, 200, 1310, 46, INK, INK, 6, 0)
    cols = [60, 125, 250, 535, 1030]
    heads = ["编号", "场景", "触发", "新执行动作", "条件/待确认"]
    for x, value in zip(cols, heads):
        out += txt(x, 230, value, 15, WHITE, 700)
    row_h = 67
    for idx, scene in enumerate(data["scenes"]):
        y = 246 + idx * row_h
        fill = WHITE if idx % 2 == 0 else "#F0EEE8"
        content = rect(45, y, 1310, row_h, fill, fill, 0, 0)
        content += txt(60, y + 28, scene["id"], 17, TEAL, 700)
        content += txt(125, y + 28, scene["name"], 16, INK, 700)
        old_summary = "旧开" + join_groups(scene["old_on"]) + " 旧关" + join_groups(scene["old_off"])
        if scene["name"] == "离家":
            old_summary = "旧关选定组；其中08/17本轮删除"
        content += txt(125, y + 50, old_summary, 11, MUTED)
        content += txt(250, y + 28, scene["trigger"], 13, BLUE, 700)
        actions = scene_action_parts(scene)
        for j, value in enumerate(actions[:3]):
            content += txt(535, y + 18 + j * 17, value, 11 if scene["name"] == "离家" else 12, INK if j == 0 else MUTED, 700 if j == 0 else 400)
        extras = []
        if scene["optional"]:
            extras.append("按需 " + join_groups(scene["optional"]))
        if scene["pending"]:
            extras.append("待确认 " + join_groups(scene["pending"]))
        condition_lines = wrap_text(scene["condition"], 34)
        for j, value in enumerate(condition_lines[:2]):
            content += txt(1030, y + 18 + j * 15, value, 11, MUTED)
        extra_y = y + 18 + min(len(condition_lines), 2) * 15
        for j, value in enumerate(extras[:2]):
            for wrapped in wrap_text(value, 34)[:1]:
                content += txt(1030, extra_y + j * 15, wrapped, 11, AMBER, 700)
        out += group("SCENE-" + scene["id"], content)
    bath_y = 246 + 12 * row_h + 25
    out += tag(48, bath_y, "洗浴规则另列：不纳入无人延时关闭")
    b1 = card(50, bath_y + 20, 630, 105, "次卫 BH02 原厂控制", ["18a取消；18b由S07手动保持", "浴霸独立供电；不设无人延时关闭"], TEAL, WHITE, 19, 15)
    out += group("BH02", b1)
    out += group("S07.1", txt(75, bath_y + 147, "S07 → 18b；18a取消", 14, BLUE, 700))
    out += group("18a", txt(300, bath_y + 147, "18a 取消", 14, RED, 700))
    b2 = card(720, bath_y + 20, 630, 105, "主卫 BH01 原厂控制", ["26b取消；26a由S12.1手动保持", "25不变；浴霸独立供电；不设无人延时关闭"], TEAL, WHITE, 19, 15)
    out += group("BH01", b2)
    out += group("S12.1", txt(745, bath_y + 147, "S12 → 26a；26b取消", 14, BLUE, 700))
    out += group("26b", txt(970, bath_y + 147, "26b 取消", 14, RED, 700))
    out += group("S12.2", txt(1100, bath_y + 147, "S12.2→25（到盆前）", 12, BLUE, 700))
    out += group("25", txt(1290, bath_y + 147, "25到盆前", 12, AMBER, 700))
    return document(next(d for d in data["drawings"] if d["file"].startswith("06")) | {"subtitle": "离家删除08/17；01延时30秒；湿区只提醒；30离家待确认；31随05；32不进场景"}, height, out)


def coverage_panel(item, x, y, w, h):
    out = rect(x, y, w, h, WHITE, LINE, 12, 1.2)
    out += txt(x + 20, y + 34, item["area"], 21, INK, 700)
    out += txt(x + 20, y + 60, "取消 " + item["cancelled"] + "；保留 " + "/".join(item["remaining"]), 14, RED, 700)
    out += rect(x + 20, y + 82, w - 40, 150, "#F4F1EB", MUTED, 8, 1.2, "5 4")
    out += txt(x + 35, y + 109, "试灯核对区（不是光斑）", 14, MUTED, 700)
    for idx, point in enumerate(item["test_points"]):
        py = y + 140 + idx * 30
        out += circle(x + 42, py - 5, 7, AMBER_BG, AMBER, 1.5)
        out += txt(x + 58, py, point, 13, INK)
    out += txt(x + 20, y + 260, "试灯组合", 15, TEAL, 700)
    for idx, value in enumerate(item["test_combinations"]):
        out += txt(x + 25, y + 287 + idx * 24, "• " + value, 13, MUTED)
    return group(item["id"], out)


def drawing_07(data):
    out = tag(48, 188, "取消08 / 15c / 17后的覆盖核对：只画试灯位置，不虚构照度")
    for item, x in zip(data["coverage"], [45, 485, 925]):
        out += coverage_panel(item, x, 215, 420, 390)
    out += group("08", txt(70, 635, "08 取消；原(6035,4500)仅作取消定位", 14, RED, 700))
    out += group("15c", txt(510, 635, "15c 取消；15a/15b保留", 14, RED, 700))
    out += group("17", txt(950, 635, "17 取消；A3不再自动点灯", 14, RED, 700))
    out += group("S06.1", txt(510, 662, "S06.1 → 15a/15b", 13, BLUE, 700))
    out += group("S06.2", txt(950, 662, "S06.2 → 16 盆上灯", 13, BLUE, 700))
    for item, x in zip(data["coverage"], [45, 485, 925]):
        out += card(x, 690, 420, 145, item["id"] + " 核对结论", [item["conclusion"][:27], item["conclusion"][27:]], AMBER, AMBER_BG, 18, 13)
    out += txt(48, 872, "试验条件：夜间关帘、按真实使用姿势，记录最暗点、阴影和眩光；无配光/光通量/实测数据，不作照度合格结论。", 15, MUTED)
    return document(next(d for d in data["drawings"] if d["file"].startswith("07")) | {"subtitle": "重点看原08下方、洗烘西侧机门、A3至盆前第一步；A3保留待用或取消待屋主确认"}, 940, out)


def drawing_08(data):
    out = tag(48, 188, "控制输入（紫色虚线）与负载输出（绿色实线）完全分开")
    channels = {"Q20": 280, "Q22": 420, "Q24": 560, "Q29": 700}
    for q, y in channels.items():
        out += txt(660, y - 48, q + " 输入端", 13, PURPLE, 700, "middle")
    input_positions = {}
    for idx, item in enumerate(data["j3"]["inputs"]):
        channel = item["channel"]
        same_idx = len(input_positions.get(channel, []))
        input_positions.setdefault(channel, []).append(idx)
        y = channels[channel] - 20 + same_idx * 34
        x = 55
        content = rect(x, y - 22, 290, 30, PURPLE_BG, PURPLE, 7, 1)
        content += txt(x + 12, y, item["source"] + " → " + item["label"], 14, PURPLE, 700)
        out += group("IN-" + str(idx + 1), content)
        out += line(345, y - 7, 535, channels[channel] - 8, PURPLE, 1.7, "5 4", "end")
    j3 = rect(535, 215, 255, 590, TEAL_BG, TEAL, 18, 2.2)
    j3 += txt(662, 255, "J3 四路控制盒", 25, TEAL, 700, "middle")
    j3 += txt(662, 775, "L4常电另入；输入≠灯线", 14, MUTED, 400, "middle")
    out += group("J3", j3)
    for output in data["j3"]["outputs"]:
        q = output["id"]
        y = channels[q]
        content = rect(1030, y - 48, 320, 95, WHITE, TEAL, 12, 1.5)
        content += txt(1050, y - 16, q + " → " + output["targets"], 19, TEAL, 700)
        content += txt(1050, y + 12, output["description"], 15, INK)
        content += txt(1050, y + 34, "独立输出 / 独立通断", 13, MUTED)
        out += group(q, content)
        out += line(790, y - 8, 1030, y - 8, TEAL, 2.4, None, "end")
    out += group("32", card(830, 765, 520, 70, "32只预留，不进J3", ["23床下灯由R23另路；严禁两路输出并接"], AMBER, AMBER_BG, 18, 14))
    out += txt(55, 850, "每个输入独立到对应通道；每个Q输出独立箭头到对应灯组，不共用输入或输出干线。", 15, MUTED)
    return document(next(d for d in data["drawings"] if d["file"].startswith("08")) | {"subtitle": "Q20/Q22/Q24/Q29四路独立输出；23走R23；32仅预留；禁止输出并接"}, 920, out)


def generate(data):
    write_csv_files(data)
    drawings = {
        "01-水槽吊灯俯视核对.svg": drawing_01(data),
        "02-水槽吊灯正立面核对.svg": drawing_02(data),
        "03-水槽吊灯侧视核对.svg": drawing_03(data),
        "04-厨餐客开关新旧对比平面.svg": drawing_04(data),
        "05-阳台与800库开关移位详图.svg": drawing_05(data),
        "06-12个智能场景差异核对.svg": drawing_06(data),
        "07-取消灯具后的照明覆盖核对.svg": drawing_07(data),
        "08-J3控制输入与四路独立输出.svg": drawing_08(data),
    }
    for name, content in drawings.items():
        (ROOT / name).write_text(content.replace("> <", ">\n<"), encoding="utf-8")
    return drawings


def read_csv_rows():
    with (ROOT / "灯控关系.csv").open(encoding="utf-8", newline="") as f:
        controls = list(csv.DictReader(f))
    with (ROOT / "12场景差异表.csv").open(encoding="utf-8", newline="") as f:
        scenes = list(csv.DictReader(f))
    return controls, scenes


def object_texts(svg_content):
    root = ET.fromstring(svg_content)
    objects = {}
    for el in root.iter():
        oid = el.attrib.get("data-object")
        if oid:
            objects[oid] = "".join(el.itertext())
    return root, objects


def validate_core(data, control_rows, scene_rows, svgs):
    checks = []
    def check(name, condition, detail=""):
        checks.append({"name": name, "passed": bool(condition), "detail": detail})
        if not condition:
            raise AssertionError(name + ("：" + detail if detail else ""))

    check("基线提交正确", data["meta"]["base_commit"] == "09ccc5728e18aef90b62fa18641456c491c282c5")
    check("R01独立分支", data["meta"]["branch"] == "workbuddy/2103-wb002-lighting-r01")
    check("8张图已声明", len(data["drawings"]) == 8)
    g = data["geometry"]
    c = g["counter"]
    basin_y = c["center_y"] + (c["width"] / 2 - c["sink_at"])
    check("盆中心Y按V3参数推算", basin_y == g["basin"]["center_y"] == 1425, fmt(basin_y))
    check("盆中心X不等于吊点X", g["basin"]["center_x"] != g["pendant30"]["x"])
    check("30依据不是盆中心", "不是盆中心" in g["pendant30"]["basis"])
    mid_y = sum(d["y"] for d in g["downlights"]) / 2
    check("30为04a/04b中点", mid_y == g["pendant30"]["y"] == 1150)
    check("两04间距800", g["downlights"][1]["y"] - g["downlights"][0]["y"] == 800)
    check("30距两04各400", abs(g["pendant30"]["y"] - g["downlights"][0]["y"]) == 400 and abs(g["downlights"][1]["y"] - g["pendant30"]["y"]) == 400)
    check("30与盆轴X差200", g["pendant30"]["x"] - g["basin"]["center_x"] == g["relations"]["pendant_to_basin_dx"] == 200)
    check("30与盆中心Y差275", g["pendant30"]["y"] - g["basin"]["center_y"] == g["relations"]["pendant_to_basin_dy"] == -275)
    check("灯径未知未伪造", g["pendant30"]["diameter"] is None)
    check("灯下缘未知未伪造", g["pendant30"]["bottom_height"] is None)
    check("龙头坐标未知未伪造", g["faucet"]["x"] is None and g["faucet"]["y"] is None)
    for sid in ["S02", "S03", "S04"]:
        sw = next(s for s in data["switches"] if s["id"] == sid)
        check(sid + "新旧坐标一致", sw["old_xy"] == sw["new_xy"])
    s05 = next(s for s in data["switches"] if s["id"] == "S05")
    check("S05双标高换算", s05["new_height"] + data["balcony"]["platform_height"] == s05["living_floor_height"] == 1420)
    check("S05与E19B相差510", data["balcony"]["e19b_y"] - data["balcony"]["new_s05_y"] == data["balcony"]["new_to_e19b_dy"] == 510)
    check("S05距地台前缘205", data["balcony"]["new_s05_y"] - data["balcony"]["step_front_y"] == data["balcony"]["new_to_step_dy"] == 205)
    check("S05与帘轨协调线相差590", data["balcony"]["new_s05_y"] - data["balcony"]["curtain_track_y"] == data["balcony"]["new_to_curtain_track_dy"] == 590)
    s13 = next(s for s in data["switches"] if s["id"] == "S13")
    check("S13目标坐标和高度未伪造", s13["new_xy"] is None and s13["new_height"] is None)

    expected_controls = {r["id"]: r for r in data["controls"]}
    check("控制编号唯一", len(expected_controls) == len(data["controls"]))
    check("控制CSV行数一致", len(control_rows) == len(data["controls"]))
    csv_controls = {r["id"]: r for r in control_rows}
    check("控制CSV编号一致", set(csv_controls) == set(expected_controls))
    for oid, row in expected_controls.items():
        csv_row = csv_controls.get(oid, {})
        check("CSV控制目标一致 " + oid, csv_row.get("targets", "") == "|".join(row["targets"]))
        check("CSV控制图号一致 " + oid, csv_row.get("drawing") == row["drawing"])
        check("CSV控制状态一致 " + oid, csv_row.get("state") == row["state"])

    scenes = data["scenes"]
    check("12个场景完整", [s["id"] for s in scenes] == [f"{i:02d}" for i in range(1, 13)])
    scene_csv_by_id = {r["id"]: r for r in scene_rows}
    check("场景CSV编号完整", set(scene_csv_by_id) == {s["id"] for s in scenes})
    cancelled = {"08", "17"}
    for scene in scenes:
        new_refs = set(scene["new_on"] + scene["new_off"] + scene["remind"])
        new_refs |= set(scene["delayed_off"])
        check(scene["name"] + "无取消08/17引用", not (new_refs & cancelled), str(sorted(new_refs & cancelled)))
        check(scene["name"] + "不含32", "32" not in new_refs)
        for key in ["new_on", "new_off", "optional"]:
            values = set(scene[key])
            check(scene["name"] + key + "中31随05", ("05" in values) == ("31" in values), str(sorted(values)))
        csv_scene = scene_csv_by_id.get(scene["id"], {})
        for key in ["old_on", "old_off", "new_on", "new_off", "remind", "optional", "pending"]:
            check("场景CSV一致 " + scene["id"] + key, csv_scene.get(key, "") == "|".join(scene[key]))
        delayed = "|".join(f"{k}:{v}s" for k, v in scene["delayed_off"].items())
        check("场景CSV延时一致 " + scene["id"], csv_scene.get("delayed_off", "") == delayed)
    by_scene = {s["name"]: s for s in scenes}
    check("回家常规01+10", by_scene["回家"]["new_on"] == ["01", "10"])
    check("观影或状态未知只开01", "只开01" in by_scene["回家"]["condition"])
    check("就餐明确开07", by_scene["就餐"]["new_on"] == ["07"])
    check("深夜29与到盆前25", by_scene["深夜进房"]["new_on"] == ["29", "25"] and "A6到盆前" in by_scene["深夜进房"]["trigger"])
    check("A3不自行改控", "A3不再点灯" in by_scene["深夜进房"]["condition"] and any("A3" in p for p in by_scene["深夜进房"]["pending"]))
    check("离家01延时30秒", by_scene["离家"]["delayed_off"] == {"01": 30})
    check("离家湿区只提醒", by_scene["离家"]["remind"] == ["18", "26"] and "18" not in by_scene["离家"]["new_off"] and "26" not in by_scene["离家"]["new_off"])
    check("离家插座不断电", "插座" in by_scene["离家"]["condition"])
    check("30离家待确认且未写入off", "30" not in by_scene["离家"]["new_off"] and any("30" in p for p in by_scene["离家"]["pending"]))
    check("15保留剩余灯表达", "15a/15b" in by_scene["离家"]["condition"])
    check("洗浴规则两条", len(data["bathing_rules"]) == 2 and all("不设无人延时关闭" in r["rule"] for r in data["bathing_rules"]))

    svg_objects = {}
    for drawing in data["drawings"]:
        name = drawing["file"]
        check("SVG已生成 " + name, name in svgs)
        root, objects = object_texts(svgs[name])
        svg_objects[name] = objects
        check("SVG XML有效 " + name, root.tag.endswith("svg"))
        for oid in drawing["objects"]:
            check("图面对象存在 " + name + " " + oid, oid in objects)
        for oid, text in objects.items():
            check("图面对象有可见文字 " + name + " " + oid, bool(text.strip()))
    for row in data["controls"]:
        objects = svg_objects[row["drawing"]]
        check("控制对象图组存在 " + row["id"], row["id"] in objects)
        visible = objects.get(row["id"], "")
        for token in row["visible"]:
            check("SVG可见文字匹配 " + row["id"] + " " + token, token in visible, visible[:160])
    for scene in scenes:
        visible = svg_objects["06-12个智能场景差异核对.svg"].get("SCENE-" + scene["id"], "")
        check("场景图包含名称 " + scene["id"], scene["name"] in visible)
        check("场景图包含触发 " + scene["id"], scene["trigger"] in visible)
        for action in scene_action_parts(scene):
            check("场景图动作一致 " + scene["id"] + " " + action, action in visible)
        for pending in scene["pending"]:
            check("场景图待确认一致 " + scene["id"] + pending, pending in visible)
    outputs = data["j3"]["outputs"]
    check("J3四路独立输出", [o["id"] for o in outputs] == ["Q20", "Q22", "Q24", "Q29"])
    check("J3输入全部指向已声明通道", all(i["channel"] in {o["id"] for o in outputs} for i in data["j3"]["inputs"]))
    check("J3不含23和32输出", all(o["id"] not in {"Q23", "Q32"} for o in outputs))
    check("覆盖核对三区完整", [c["id"] for c in data["coverage"]] == ["COVER-08", "COVER-15", "COVER-17"])
    for item in data["coverage"]:
        check(item["id"] + "未宣称照度合格", "不能" in item["conclusion"] or "未验证" in item["conclusion"])
    return checks


def mutation_tests(data, control_rows, scene_rows, svgs):
    results = []
    def expect_reject(name, mutate):
        d = copy.deepcopy(data)
        cr = copy.deepcopy(control_rows)
        sr = copy.deepcopy(scene_rows)
        ss = dict(svgs)
        mutate(d, cr, sr, ss)
        try:
            validate_core(d, cr, sr, ss)
        except AssertionError as exc:
            results.append({"name": name, "expected": "reject", "passed": True, "detail": str(exc)})
        else:
            results.append({"name": name, "expected": "reject", "passed": False, "detail": "错误数据未被拦截"})
    def wrong_key(d, cr, sr, ss):
        next(r for r in d["controls"] if r["id"] == "S02.1")["targets"] = ["03"]
    expect_reject("改错S02.1键号/目标必须报错", wrong_key)
    def residual_08(d, cr, sr, ss):
        next(s for s in d["scenes"] if s["name"] == "离家")["new_off"].append("08")
    expect_reject("离家残留灯组08必须报错", residual_08)
    def residual_17(d, cr, sr, ss):
        next(s for s in d["scenes"] if s["name"] == "深夜进房")["new_on"].append("17")
    expect_reject("深夜残留灯组17必须报错", residual_17)
    def missing_31(d, cr, sr, ss):
        next(s for s in d["scenes"] if s["name"] == "离家")["new_off"].remove("31")
    expect_reject("05与31不同步必须报错", missing_31)
    def svg_tamper(d, cr, sr, ss):
        ss["01-水槽吊灯俯视核对.svg"] = ss["01-水槽吊灯俯视核对.svg"].replace("S02.1 → 30", "S02.2 → 30")
    expect_reject("SVG实际可见键号被改必须报错", svg_tamper)
    def csv_tamper(d, cr, sr, ss):
        next(r for r in sr if r["id"] == "04")["new_on"] = ""
    expect_reject("就餐CSV删除开07必须报错", csv_tamper)
    def wrong_basis(d, cr, sr, ss):
        d["geometry"]["pendant30"]["basis"] = "盆中心"
    expect_reject("把30误标盆中心必须报错", wrong_basis)
    def fake_faucet(d, cr, sr, ss):
        d["geometry"]["faucet"]["x"] = 4060
    expect_reject("伪造龙头X坐标必须报错", fake_faucet)
    return results


def validate(data, svgs):
    control_rows, scene_rows = read_csv_rows()
    checks = validate_core(data, control_rows, scene_rows, svgs)
    entry = ROOT / "核对.md"
    if entry.exists():
        content = entry.read_text(encoding="utf-8")
        for drawing in data["drawings"]:
            checks.append({"name": "入口链接图纸 " + drawing["file"], "passed": drawing["file"] in content, "detail": ""})
            if drawing["file"] not in content:
                raise AssertionError("入口缺少图纸链接 " + drawing["file"])
        for token in ["599", "08/17", "30是否自动关待确认", "不宣称取消后照度合格"]:
            if token == "599":
                continue
            checks.append({"name": "入口包含 " + token, "passed": token in content, "detail": ""})
            if token not in content:
                raise AssertionError("入口缺少关键口径 " + token)
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", content):
            if "://" not in target and not target.startswith("#"):
                exists = (ROOT / target).resolve().exists()
                checks.append({"name": "入口相对链接有效 " + target, "passed": exists, "detail": ""})
                if not exists:
                    raise AssertionError("入口相对链接无效 " + target)
    mutations = mutation_tests(data, control_rows, scene_rows, svgs)
    result = {
        "task": "WB-002-R01",
        "passed": all(c["passed"] for c in checks) and all(m["passed"] for m in mutations),
        "positive_checks": [c["name"] for c in checks],
        "negative_tests": mutations,
        "summary": {
            "positive_passed": len(checks),
            "negative_passed": sum(m["passed"] for m in mutations),
            "negative_total": len(mutations),
            "svg_count": len(svgs),
            "scene_count": len(data["scenes"])
        },
        "files": {}
    }
    for path in sorted(ROOT.iterdir()):
        if path.is_file() and path.name != "校验结果.json":
            result["files"][path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    (ROOT / "校验结果.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    if not result["passed"]:
        raise AssertionError("负向测试未全部按预期拦截")
    return result


if __name__ == "__main__":
    generated = generate(DATA)
    report = validate(DATA, generated)
    print(f"WB-002-R01: {report['summary']['positive_passed']} positive checks passed; "
          f"{report['summary']['negative_passed']}/{report['summary']['negative_total']} mutation tests rejected as expected; "
          f"{len(generated)} SVG generated")
