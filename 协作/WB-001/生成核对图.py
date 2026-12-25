from pathlib import Path
import base64
import html
import math

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "协作" / "WB-001"
WORK = ROOT.parent
W, H = 1600, 1100
FONT = "PingFang SC, Microsoft YaHei, Arial, sans-serif"
INK = "#18312f"
MUTED = "#64736f"
TEAL = "#16766f"
BLUE = "#246b9a"
AMBER = "#b36a13"
RED = "#b7463c"
WOOD = "#79513a"
PAPER = "#f5f3ee"
WHITE = "#ffffff"
LINE = "#cbd4d0"


def esc(v):
    return html.escape(str(v), quote=True)


def tx(x, y, s, size=24, fill=INK, weight=400, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'


def lines(x, y, rows, size=22, leading=32, fill=INK, weight=400):
    out = []
    for i, row in enumerate(rows):
        out.append(tx(x, y + i * leading, row, size, fill, weight))
    return "".join(out)


def rect(x, y, w, h, fill="none", stroke="none", sw=1, rx=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def line(x1, y1, x2, y2, stroke=INK, sw=2, dash="", marker=False):
    dashattr = f' stroke-dasharray="{dash}"' if dash else ""
    markerattr = ' marker-end="url(#arrow)"' if marker else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}"{dashattr}{markerattr}/>'


def circle(x, y, r, fill=TEAL, stroke=WHITE, sw=3, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def arrow(x1, y1, x2, y2, color=TEAL, sw=4, dash=""):
    return line(x1, y1, x2, y2, color, sw, dash, True)


def dim(x1, y1, x2, y2, label, color=INK, offset=-12, size=20):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (
        line(x1, y1, x2, y2, color, 2)
        + line(x1 - 5, y1 - 5, x1 + 5, y1 + 5, color, 2)
        + line(x2 - 5, y2 - 5, x2 + 5, y2 + 5, color, 2)
        + tx(mx, my + offset, label, size, color, 600, "middle")
    )


def svg_start(title, subtitle, w=W, h=H):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs>
  <marker id="arrow" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L12,6 L0,12 z" fill="context-stroke"/></marker>
  <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="4" stdDeviation="8" flood-color="#102b28" flood-opacity="0.12"/></filter>
</defs>
{rect(0, 0, w, h, PAPER)}
{rect(0, 0, w, 112, INK)}
{tx(48, 52, title, 34, WHITE, 700)}
{tx(48, 86, subtitle, 19, "#d8e5e1", 400)}
'''


def svg_end(w=W, h=H):
    return (
        line(48, h - 48, w - 48, h - 48, LINE, 1)
        + tx(48, h - 20, "WB-001｜基线 165eb7b｜仅新增核对成果，不用于施工放样或设备下单", 17, MUTED)
        + "</svg>"
    )


def save(name, body, w=W, h=H):
    (OUT / (name + ".svg")).write_text(svg_start(*body[0], w=w, h=h) + body[1] + svg_end(w, h), encoding="utf-8")


def data_uri(path):
    path = Path(path)
    mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def image(path, x, y, w, h, extra=""):
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" href="{data_uri(path)}" {extra}/>'


def card(x, y, w, h, title=None, fill=WHITE):
    s = rect(x, y, w, h, fill, LINE, 1, 14, 'filter="url(#shadow)"')
    if title:
        s += tx(x + 24, y + 38, title, 23, INK, 700)
    return s


def plan_transform(x, y, ox, oy, scale, xmin=2600, ymin=2100):
    return ox + (x - xmin) * scale, oy + (y - ymin) * scale


def plan_core(ox, oy, scale, mode="direction", xmin=2600, ymin=2100):
    s = ""
    for gx in range(3000, 7001, 1000):
        x, _ = plan_transform(gx, ymin, ox, oy, scale, xmin, ymin)
        s += line(x, oy, x, oy + 3000 * scale, "#e7ece9", 1)
        s += tx(x, oy - 10, f"X{gx}", 14, MUTED, 400, "middle")
    for gy in range(2000, 5001, 500):
        _, y = plan_transform(xmin, gy, ox, oy, scale, xmin, ymin)
        s += line(ox, y, ox + 4400 * scale, y, "#e7ece9", 1)
        s += tx(ox - 10, y + 5, f"Y{gy}", 14, MUTED, 400, "end")
    s += tx(ox + 24, oy + 40, "北 N｜Y−", 20, INK, 700)
    s += arrow(ox + 45, oy + 100, ox + 45, oy + 50, INK, 3)
    s += tx(ox + 78, oy + 72, "西 X−", 17, MUTED)
    s += tx(ox + 78, oy + 96, "东 X+ →", 17, MUTED)

    def box(x1, y1, x2, y2, fill, stroke, label="", dash=""):
        a, b = plan_transform(x1, y1, ox, oy, scale, xmin, ymin)
        c, d = plan_transform(x2, y2, ox, oy, scale, xmin, ymin)
        nonlocal s
        s += rect(a, b, c - a, d - b, fill, stroke, 2, 2, f'stroke-dasharray="{dash}"' if dash else "")
        if label:
            if label.startswith("上柜投影"):
                s += tx(a + 8, b - 12, label, 15, TEAL, 700)
            else:
                s += tx((a + c) / 2, (b + d) / 2 + 6, label, max(14, 19 * scale / 0.25), INK, 600, "middle")

    detailed = mode == "direction"
    box(4140, 2350, 4740, 3150, "#eef0ef", INK, "冰箱 795" if detailed else "冰箱")
    box(4140, 3150, 4740, 3410, "#dfd7c9", WOOD, "中柜 260" if detailed else "中柜")
    box(4070, 3462.5, 4670, 4057.5, "#e8eeee", TEAL, "洗烘 595×600" if detailed else "洗烘")
    box(4070, 3410, 4720, 4110, "none", TEAL, "上柜投影 700×650" if detailed else "", "7 5")
    box(4720, 3410, 4740, 4110, WOOD, WOOD)
    box(2820, 3360, 3320, 4110, "#e5eef2", BLUE, "次卫洗手台")
    box(4070, 4085, 4720, 4110, "#d9c9b8", WOOD)
    for ref, x, color in (("S06", 4190, TEAL), ("S04", 4310, AMBER)):
        px, py = plan_transform(x, 4110, ox, oy, scale, xmin, ymin)
        s += circle(px, py, 8, color)
        if ref == "S06":
            s += tx(px - 6, py + 26, ref, 14, color, 700, "end")
        else:
            s += tx(px + 6, py + 26, ref, 14, color, 700, "start")
    s += tx(*plan_transform(4250, 4300, ox, oy, scale, xmin, ymin), "南端面：S06 西 / S04 东，中心距 120", 14, MUTED, 400, "middle")
    px, py = plan_transform(4081, 3760, ox, oy, scale, xmin, ymin)
    s += arrow(px + 70 * scale, py, px - 180 * scale, py, TEAL, 4)
    fx, fy = plan_transform(4708, 2750, ox, oy, scale, xmin, ymin)
    s += arrow(fx - 30 * scale, fy, fx + 180 * scale, fy, BLUE, 4)
    bx, by = plan_transform(4730, 3760, ox, oy, scale, xmin, ymin)
    sx, sy = plan_transform(4731, 3280, ox, oy, scale, xmin, ymin)
    s += circle(sx, sy, 7, AMBER)
    if detailed:
        s += tx(px - 200 * scale, py - 18, "机门及上柜朝西", 18, TEAL, 700, "end")
        s += tx(fx + 195 * scale, fy - 14, "冰箱门朝东", 18, BLUE, 700)
        s += tx(bx + 24, by - 30, "胡桃木封板", 17, WOOD, 700)
        s += tx(bx + 24, by - 6, "20×700×2300", 15, WOOD)
        s += tx(sx + 20, sy + 5, "中柜检修门朝东", 16, AMBER, 700)
    if mode in ("lights", "both"):
        for ref, x, y, color in (("15a", 3640, 3735, TEAL), ("15b", 3640, 4520, TEAL), ("15c", 5110, 3480, RED), ("16", 3180, 3735, BLUE)):
            px, py = plan_transform(x, y, ox, oy, scale, xmin, ymin)
            s += circle(px, py, 10, color)
            s += tx(px + 15, py - 12, ref, 17, color, 700)
        ax, ay = plan_transform(4081, 3760, ox, oy, scale, xmin, ymin)
        lx, ly = plan_transform(3640, 3735, ox, oy, scale, xmin, ymin)
        s += dim(lx, ly + 42, ax, ay + 42, "", TEAL, 22, 15)
        s += tx(lx, ly + 68, "西侧约441 / Y差25", 14, TEAL, 700, "middle")
        cx, cy = plan_transform(5110, 3480, ox, oy, scale, xmin, ymin)
        ox2, oy2 = plan_transform(4740, 3480, ox, oy, scale, xmin, ymin)
        s += dim(ox2, cy - 36, cx, cy - 36, "15c 在封板东侧 370", RED, -10, 15)
    if mode in ("water", "both"):
        for ref, x, y, h, color in (("S", 4120, 3280, "H630", BLUE), ("B", 4120, 3280, "H1190", AMBER), ("C", 4120, 3280, "H1330", AMBER), ("L", 4270, 3259, "±0", TEAL), ("M", 4520, 3259, "±0", TEAL)):
            px, py = plan_transform(x, y, ox, oy, scale, xmin, ymin)
            s += circle(px, py, 8, color)
            s += tx(px + 10, py - 10, f"{ref} {h}", 15, color, 700)
        lx, ly = plan_transform(4270, 3259, ox, oy, scale, xmin, ymin)
        mx, my = plan_transform(4520, 3259, ox, oy, scale, xmin, ymin)
        s += dim(lx, ly + 45, mx, my + 45, "L—M 250", INK, 22, 15)
    return s


def station(ox, oy, scale, x, y, tx_, ty_, label, color, xmin=2600, ymin=2100):
    px, py = plan_transform(x, y, ox, oy, scale, xmin, ymin)
    qx, qy = plan_transform(tx_, ty_, ox, oy, scale, xmin, ymin)
    s = circle(px, py, 12, color)
    s += arrow(px, py, qx, qy, color, 4, "8 5")
    s += tx(px + 16, py - 14, label, 17, color, 700)
    s += tx(px + 16, py + 10, f"X{x} Y{y}", 15, color)
    return s


def make_direction():
    s = card(40, 138, 1130, 850)
    s += plan_core(80, 230, 0.235, "direction")
    s += station(80, 230, 0.235, 6650, 4320, 4470, 3510, "餐厅站位｜向西偏北看", BLUE)
    s += station(80, 230, 0.235, 3445, 4710, 4280, 3750, "干区站位｜向东偏北看", TEAL)
    s += card(1200, 138, 360, 850, "核对结论")
    s += lines(1228, 208, [
        "01  洗烘机门：西", "     面向次卫洗手台", "", "02  上柜：同朝西", "     模型 rot=90°", "", "03  餐厅侧：东背板", "     全高胡桃木封板", "", "04  冰箱正面：东", "     朝餐厅", "", "05  中柜检修：东", "     餐厅侧可拆门"
    ], 19, 29)
    s += lines(1228, 720, ["坐标：全屋平面 X 右 / Y 下", "北向：上北下南", "单位：mm", "视点是模型站位，非现场测量"], 17, 28, MUTED)
    save("01-平面方向标注图", (("WB-001｜洗烘双面平面方向标注图", "V3 初始模型 + V4/V7 点位投影｜北向、站位、正反面与检修方向"), s))


def annotated_view(name, title, subtitle, src, labels, notes, accent):
    s = card(36, 132, 1030, 902, None)
    s += image(src, 52, 148, 998, 870)
    s += card(1090, 132, 474, 902, "图上核对")
    y = 205
    for i, (head, detail) in enumerate(labels, 1):
        s += circle(1130, y - 8, 16, accent)
        s += tx(1130, y - 2, str(i), 16, WHITE, 700, "middle")
        s += tx(1160, y, head, 21, INK, 700)
        s += lines(1160, y + 30, detail, 18, 27, MUTED)
        y += 150
    s += rect(1114, 815, 426, 176, "#edf4f1", "none", 0, 10)
    s += lines(1134, 850, notes, 17, 27, INK)
    save(name, ((title, subtitle), s))


def make_views():
    annotated_view(
        "02-餐厅侧三维视图",
        "WB-001｜餐厅侧三维视图（背视）",
        "站位 X6650 Y4320｜目标 X4470 Y3510｜V3 原始画面加核对标注",
        ROOT / "分区近看" / "01-餐厅看封板.png",
        [
            ("洗烘背板在东面", ["20 厚 × 700 宽 × 2300 高", "胡桃木饰面，非洗烘机门"]),
            ("冰箱正面朝餐厅", ["模型法向 +X（东）", "机身宽 795；净开口 800"]),
            ("中柜检修仍在餐厅侧", ["检修门 X4731，底高 902", "高 595，覆盖 B/C 电源高度"]),
        ],
        ["方向：观察者由东向西看", "封板外侧 X4740；15c X5110", "15c 位于封板东侧 370", "画面比例不可作为现场量尺"], WOOD)
    annotated_view(
        "03-次卫干区侧三维视图",
        "WB-001｜次卫干区侧三维视图（正视）",
        "站位 X3445 Y4710｜目标 X4280 Y3750｜V3 原始画面加核对标注",
        ROOT / "分区近看" / "02-干区看洗烘.png",
        [
            ("两扇滚筒机门朝西", ["鼓面法向 −X，朝向次卫盆", "机身 595×600×1704"]),
            ("上柜与机门同向", ["上柜 700×650×550", "底标高 1750，模型 rot=90°"]),
            ("正面补光需重新认定", ["15a X3640 Y3735 在西侧", "15c 已落到东侧封板背面"]),
        ],
        ["方向：观察者由西向东看", "机门鼓面 X4081；15a 西约 441", "次卫盆上 16：X3180 Y3735", "开门扫掠与抽出空间仍待实测"], TEAL)


def make_dimensions():
    s = card(40, 138, 970, 430, "A｜洗烘侧剖：名义深度链（西在左，东在右）")
    x0, y0, sc = 160, 330, 1.05
    def X(v): return x0 + (v - 4070) * sc
    s += rect(X(4070), 235, X(4670) - X(4070), 150, "#e8eeee", TEAL, 3)
    s += tx((X(4070) + X(4670)) / 2, 315, "机身 600 深", 23, TEAL, 700, "middle")
    s += rect(X(4720), 210, X(4740) - X(4720), 200, WOOD, WOOD)
    s += tx(X(4730), 195, "封板 20", 17, WOOD, 700, "middle")
    s += dim(X(4070), 435, X(4720), 435, "柜内净深 650（V7 / 模型）", INK, 32, 21)
    s += dim(X(4070), 490, X(4670), 490, "机身 600", TEAL, 30, 20)
    s += dim(X(4670), 390, X(4720), 390, "模型后缝 50｜不得当厂家余量", RED, -14, 17)
    s += lines(120, 540, ["厂家安装预留：625 × 651 × 1719；现有名义净深 650，差 1 mm。", "机门凸出、软管折弯、后坎、通风和抽出路径均未有实测数据。"], 19, 30, RED)
    s += card(1035, 138, 525, 430, "B｜竖向关系")
    s += rect(1100, 240, 170, 260, "#e8eeee", TEAL, 3)
    s += tx(1185, 365, "洗烘 1704", 21, TEAL, 700, "middle")
    s += rect(1080, 190, 210, 35, WOOD, WOOD)
    s += tx(1185, 214, "上柜底 H1750", 17, WHITE, 700, "middle")
    s += dim(1320, 240, 1320, 190, "", INK, 0)
    s += tx(1340, 238, "模型缝 46", 17, INK)
    s += lines(1100, 535, ["厂家预留高 1719：相对机身 +15", "上柜底 1750：较厂家预留 +31 / 较机身 +46"], 17, 27, MUTED)

    s += card(40, 595, 700, 420, "C｜中柜正立面：检修与接口标高")
    s += rect(140, 665, 250, 280, "#edf1ed", WOOD, 3)
    s += rect(390, 665, 24, 280, WOOD, WOOD)
    for label, h, color in (("C 烘干机电源", 1330, AMBER), ("B 洗衣机电源", 1190, AMBER), ("S 一进二出双控", 630, BLUE)):
        yy = 930 - h * 0.17
        s += circle(270, yy, 10, color)
        s += tx(295, yy + 6, f"{label}  H{h}", 17, color, 700)
    s += rect(400, 930 - 1497 * 0.17, 14, 595 * 0.17, AMBER, AMBER)
    s += arrow(450, 815, 412, 790, AMBER, 2)
    s += tx(460, 810, "可拆检修门", 16, AMBER, 700)
    s += tx(460, 836, "Z902–1497", 16, AMBER)
    s += lines(100, 985, ["中柜宽 260；底部落地净宽暂约 182", "止水坎高 200；电源与水路分高度、分区域"], 17, 26, MUTED)

    s += card(765, 595, 795, 420, "D｜中柜底部平面与待证检修条件")
    s += rect(840, 690, 440, 150, "#edf4f1", WOOD, 3)
    s += rect(840, 690, 45, 150, "#d9c9b8", WOOD, 2)
    s += tx(860, 770, "坎60", 15, WOOD, 700, "middle")
    for label, xx, color in (("L / RO", 970, TEAL), ("M / 洗衣", 1160, BLUE)):
        s += rect(xx, 730, 70, 70, WHITE, color, 3)
        s += tx(xx + 35, 772, label, 15, color, 700, "middle")
    s += dim(1005, 875, 1195, 875, "中心距 250", INK, 25, 17)
    s += tx(840, 665, "后坎侧｜L 距后墙 150；M 距后墙 400", 17, MUTED)
    s += lines(840, 940, ["两只 100×100 占位；净宽与工具空间待柜体详图", "L 位于深处；须验可拆底板、软管和双手操作条件"], 18, 28, RED)
    save("04-洗烘柜尺寸核对图", (("WB-001｜洗烘柜尺寸核对图", "厂家要求 / V7 图页 / V3 模型并列｜全部尺寸 mm；无现场实测值"), s), h=1100)


def make_water_light():
    w, h = 1600, 1240
    s = card(35, 132, 755, 770, "A｜水电：点位与三维路径")
    ox, oy, sc, xmin, ymin = 70, 235, 0.16, 3900, 2200
    def P(x, y): return ox + (x - xmin) * sc, oy + (y - ymin) * sc
    for x1, y1, x2, y2, fill, stroke, lab in [
        (4140,2350,4740,3150,"#eef0ef",INK,"冰箱"),
        (4140,3150,4740,3410,"#dfd7c9",WOOD,"中柜"),
        (4070,3462.5,4670,4057.5,"#e8eeee",TEAL,"洗烘")]:
        a,b=P(x1,y1); c,d=P(x2,y2)
        s += rect(a,b,c-a,d-b,fill,stroke,2)
        s += tx((a+c)/2,(b+d)/2,lab,16,INK,600,"middle")
    routes = [
        ([(4880,3010),(4010,3010),(4010,3130)], BLUE, "V7-51 至洗烘 S"),
        ([(4010,3130),(4610,3130),(4610,3060),(7570,3060),(7570,4340)], BLUE, "V7-52 至茶吧 W"),
        ([(7670,4440),(7350,4440),(7310,4400),(7310,3220),(7270,3180),(4310,3180),(4270,3220),(4270,3259)], TEAL, "V7-53 浓水回 L")]
    for pts, color, lab in routes:
        coords = [P(x,y) for x,y in pts]
        for a,b in zip(coords,coords[1:]): s += arrow(*a,*b,color,3)
    for ref,x,y,color in [
        ("S",4120,3280,BLUE),("B/C",4120,3370,AMBER),
        ("L",4270,3259,TEAL),("M",4520,3259,TEAL),("W",7570,4340,BLUE)]:
        px,py=P(x,y); s += circle(px,py,8,color); s += tx(px+10,py-10,ref,14,color,700)
    ex,ey=P(4010,3130); sx,sy=P(4120,3280)
    s += line(ex,ey,sx,sy,RED,3,"5 4")
    s += tx(70,810,"S H630；B H1190；C H1330",16,INK,600)
    s += tx(70,836,"L—M 中心距 250；L 距后墙 150，M 距后墙 400",16,INK)
    s += tx(70,862,"S 一进二出：一路洗衣、一路茶吧；L/M 分别排水",16,INK)
    s += tx(70,888,"红线：路径端点与 S 投影差 +110/+150",16,RED,700)

    s += card(810,132,755,770,"B｜照明：V4 第11页映射到 V3")
    s += plan_core(845,230,0.235,"lights")
    s += card(35,930,1530,240,"差异与影响", "#fff8ef")
    s += lines(65,990,[
        "① V4 第11页仍写“向右为洗烘机门方向”“洗烘柜门朝餐区开”；V3 已确认朝西，属于旧朝向文字。",
        "② 15c X5110 Y3480 位于封板外侧东侧 370，不再补照机门；15a 位于机门西侧约 441，可作为复核起点。",
        "③ S06 控 15a/15b/15c + 16；S04 控 10/11/12。S06 在西、S04 在东，中心距 120，与模型链接一致。",
        "④ V7-51/52 的路径端点未与 S 点位投影闭合，M 排水软管未建三维路径；属于示意缺段，不得按图断管。"
    ],18,35,INK)
    save("05-水电及照明冲突核对图", (("WB-001｜水电及照明冲突核对图", "V7 第27–29页 / V4 第11页 / V3 初始模型交叉投影｜坐标与标高直接标注"), s), h=h)


def make_evidence():
    w,h=1800,1450
    s=""
    pages=[("V7 第27页｜餐厅视角旧立面",WORK/"pdf-v7/pages/page-0027.png"),
           ("V7 第28页｜中柜水电",WORK/"pdf-v7/pages/page-0028.png"),
           ("V7 第29页｜双地漏定位",WORK/"pdf-v7/pages/page-0029.png"),
           ("V4 第11页｜旧机门朝向",WORK/"pdf-v4/pages/page-0011.png")]
    for i,(lab,p) in enumerate(pages):
        x=35+i*440
        s += card(x,135,425,610,lab)
        s += image(p,x+12,185,401,520)
    s += card(35,775,845,565,"V3 餐厅侧｜现行东侧封板")
    s += image(ROOT/"分区近看/01-餐厅看封板.png",50,825,815,480)
    s += card(920,775,845,565,"V3 干区侧｜现行西侧机门")
    s += image(ROOT/"分区近看/02-干区看洗烘.png",935,825,815,480)
    s += rect(35,1360,1730,52,"#fff0e8","none",0,8)
    s += tx(55,1394,"读图结论：V7/V4 原页保留旧餐厅正面表达；V3 与交接决定已反转为西向机门。原图不覆盖，另列修订建议。",21,RED,700)
    save("06-原图并列核对", (("WB-001｜原图并列核对", "V7 第27–29页、V4 第11页与 V3 两个现行视角｜保留原始证据"), s),w=w,h=h)


def main():
    make_direction()
    make_views()
    make_dimensions()
    make_water_light()
    make_evidence()
    print("SVG deliverables written to", OUT)


if __name__ == "__main__":
    main()
