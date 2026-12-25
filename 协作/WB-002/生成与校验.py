from pathlib import Path
import csv
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "变更数据.json").read_text(encoding="utf-8"))
W, H = 1400, 900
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
WHITE = "#FFFFFF"
LINE = "#C8CEC8"


def txt(x, y, value, size=20, color=INK, weight=400, anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>'


def rect(x, y, w, h, fill=WHITE, stroke=LINE, rx=16, sw=1.5, dash=None, oid=None):
    attrs = f' x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"'
    if dash:
        attrs += f' stroke-dasharray="{dash}"'
    if oid:
        attrs += f' data-object="{oid}"'
    return f"<rect{attrs}/>"


def line(x1, y1, x2, y2, color=LINE, sw=2, dash=None, arrow=False):
    attrs = f'x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}"'
    if dash:
        attrs += f' stroke-dasharray="{dash}"'
    if arrow:
        attrs += ' marker-end="url(#arrow)"'
    return f"<line {attrs}/>"


def circle(cx, cy, r, fill=WHITE, stroke=TEAL, sw=2, oid=None):
    attrs = f'cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"'
    if oid:
        attrs += f' data-object="{oid}"'
    return f"<circle {attrs}/>"


def label(x, y, value, color=TEAL, bg=TEAL_BG, width=None):
    width = width or max(76, len(value) * 20 + 28)
    return rect(x, y - 25, width, 38, bg, bg, 19, 0) + txt(x + 14, y, value, 17, color, 700)


def card(x, y, w, h, title, lines, accent=TEAL, fill=WHITE, oid=None):
    out = rect(x, y, w, h, fill, accent, 16, 1.5, oid=oid)
    out += rect(x, y, 7, h, accent, accent, 3, 0)
    out += txt(x + 24, y + 37, title, 23, accent, 700)
    for idx, value in enumerate(lines):
        out += txt(x + 24, y + 72 + idx * 31, value, 18, INK if idx == 0 else MUTED)
    return out


def switch(x, y, name, keys, oid):
    out = rect(x, y, 230, 108, BLUE_BG, BLUE, 14, 2, oid=oid)
    out += txt(x + 18, y + 31, name, 22, BLUE, 700)
    for i, key in enumerate(keys):
        out += rect(x + 17 + i * 68, y + 48, 58, 42, WHITE, BLUE, 7, 1.2)
        out += txt(x + 46 + i * 68, y + 75, key, 15, BLUE, 700, "middle")
    return out


def lamp(x, y, name, sub, oid, canceled=False):
    color = RED if canceled else AMBER
    fill = RED_BG if canceled else AMBER_BG
    out = circle(x, y, 28, fill, color, 2.5, oid)
    out += line(x - 12, y, x + 12, y, color, 2)
    out += line(x, y - 12, x, y + 12, color, 2)
    if canceled:
        out += line(x - 18, y - 18, x + 18, y + 18, RED, 3)
        out += line(x + 18, y - 18, x - 18, y + 18, RED, 3)
    out += txt(x + 43, y - 2, name, 21, color, 700)
    out += txt(x + 43, y + 25, sub, 16, MUTED)
    return out


def header(title, subtitle, number):
    out = txt(48, 58, "WB-002  /  万科金色梦想2103", 18, TEAL, 700)
    out += txt(48, 105, title, 34, INK, 700)
    out += txt(48, 139, subtitle, 18, MUTED)
    out += label(1240, 62, number, TEAL, TEAL_BG, 110)
    out += line(48, 162, 1352, 162, LINE, 1.5)
    return out


def footer(value="变更示意，非施工放线图；原V4/V7和模型未修改。"):
    return line(48, 842, 1352, 842, LINE, 1.2) + txt(48, 875, value, 16, MUTED)


def svg_document(number, title, subtitle, body):
    defs = f'''<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="{TEAL}"/></marker></defs>'''
    style = '<style>text{font-family:"PingFang SC","Microsoft YaHei",Arial,sans-serif;}</style>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{defs}{style}{rect(0,0,W,H,BG,BG,0,0)}{header(title,subtitle,number)}{body}{footer()}</svg>'


def drawing_1():
    out = label(48, 200, "A  厨房S02三键重组")
    out += switch(58, 240, "S02 左键", ["30"], "S02.1")
    out += switch(358, 240, "S02 中键", ["03+04"], "S02.2")
    out += switch(658, 240, "S02 右键", ["05+31"], "S02.3")
    out += lamp(82, 420, "30 水槽吊灯", "新增；X4560/Y1150仅预排", "30")
    out += lamp(382, 420, "03a/03b + 04a/04b", "通道与原水槽筒灯合并，同组并联", "03+04")
    out += lamp(682, 420, "05a/05b + 31", "岛台顶灯与新增下装饰灯同键", "05+31")
    for x in (173, 473, 773):
        out += line(x, 350, x, 374, TEAL, 2.2, arrow=True)
    out += card(1010, 220, 340, 270, "E02L1 灯线预留", ["岛台下口新增31装饰灯", "驱动放邻柜可检修干格", "长度/功率/色温待深化", "不与一体机电源混接"], AMBER, AMBER_BG, "31")
    out += txt(60, 493, "06切配灯仍由K独立控制；本次没有增加第四键。", 18, MUTED)
    out += line(48, 526, 1352, 526, LINE, 1.2)
    out += label(48, 567, "B  餐桌吊灯双控 + 取消08")
    out += switch(60, 610, "S03.1 主控", ["07"], "S03.1")
    out += switch(60, 724, "S04 第4键", ["07"], "S04.4")
    out += line(292, 664, 460, 664, TEAL, 2.4, arrow=True)
    out += line(292, 778, 410, 778, TEAL, 2.4)
    out += line(410, 778, 410, 680, TEAL, 2.4)
    out += line(410, 680, 460, 680, TEAL, 2.4, arrow=True)
    out += lamp(500, 672, "07 餐桌吊灯", "厨房/餐厅入口 + 客厅双处操作", "07")
    out += card(890, 584, 460, 112, "S04升级为四键", ["10 / 11 / 12保持原三路，第4键作07智能副控", "严禁两个市电输出并接；须验断网本地操作"], BLUE, BLUE_BG, "S04")
    out += lamp(920, 766, "08 过渡区四头灯", "灯具、S03.2及回家/就餐场景动作取消", "08", True)
    out += txt(890, 825, "S03第二键留空；28环槽和S03第4键控10客厅主灯不变。", 17, MUTED)
    return svg_document("01", "厨房与餐厅灯控变更", "三键重新分配，岛台新增灯线，07双控，08取消", out)


def drawing_2():
    out = label(48, 200, "A  开关移位")
    out += card(50, 230, 610, 252, "S05 阳台双键", ["旧：沙发旁 (7670,8800,H1300)", "新：阳台左侧墙，X4830定位线", "Y9750仅入口侧预排；H=地台完成面+1300", "13顶灯 / 14踏步带控制不变"], BLUE, WHITE, "S05")
    out += line(105, 510, 600, 510, BLUE, 2.2, arrow=True)
    out += txt(105, 548, "旧盒封端/接线可检修；新盒避帘、门扇与单椅", 17, MUTED)
    out += card(740, 230, 610, 252, "S13 800库单键", ["旧：库内左固定柜板 (3800,5210)", "新：洞洞板所在固定、可检修一侧", "仍控21库灯；A4门磁逻辑不变", "现有资料无该板坐标，不填写模拟X/Y"], BLUE, WHITE, "S13")
    out += line(790, 510, 1290, 510, BLUE, 2.2, arrow=True)
    out += txt(790, 548, "光猫 / 路由器 / 中枢继续独立常电", 17, MUTED)
    out += line(48, 582, 1352, 582, LINE, 1.2)
    out += label(48, 623, "B  洗烘与次卫干区取消项")
    out += lamp(82, 700, "15c 洗烘灯", "取消；15a/15b仍由S06.1控制", "15c", True)
    out += lamp(492, 700, "17 柜下夜灯", "灯带、D17、S07.2全部取消", "17", True)
    out += card(920, 620, 430, 175, "A3 夜间联动", ["删除 A3 → 17 的点灯动作", "不擅自改控15 / 16 / 18b", "S06.2与16盆上灯保持不变"], RED, RED_BG, "A3->17")
    return svg_document("02", "开关移位与洗烘／干区变更", "只移动指定面板；取消项同步清理控制与场景", out)


def drawing_3():
    out = label(48, 200, "A  两卫淋浴灯改为浴霸，厕位基础灯保留")
    out += card(50, 230, 610, 300, "次卫湿区", ["取消18a淋浴筒灯，仅一台智能浴霸BH02", "18b厕位灯保留，S07改为单键控制", "浴霸原厂控制、独立供电、排风另设", "设备中心按吊顶/龙骨/风管/厂家复核"], TEAL, WHITE, "BH02")
    out += lamp(90, 586, "18a", "取消", "18a", True)
    out += lamp(310, 586, "18b", "保留", "18b")
    out += txt(500, 580, "S07", 22, BLUE, 700)
    out += txt(500, 607, "单键→18b", 17, MUTED)
    out += card(740, 230, 610, 300, "主卫湿区", ["取消26b淋浴灯，以一台浴霸BH01替代", "26a厕位灯保留，S12.1仅控制26a", "S12.2与25柜下夜灯不变", "BH01暂以(3800,10680)作协调中心"], TEAL, WHITE, "BH01")
    out += lamp(780, 586, "26b", "取消", "26b", True)
    out += lamp(1000, 586, "26a", "保留", "26a")
    out += txt(1190, 580, "S12.1", 22, BLUE, 700)
    out += txt(1190, 607, "仅→26a", 17, MUTED)
    out += line(48, 642, 1352, 642, LINE, 1.2)
    out += label(48, 683, "B  主卫洗手台隔墙新增灯带预留")
    out += card(50, 704, 890, 108, "32 + E13L2", ["隔墙留灯带灯线至干侧可检修盒；暂不接电、不封裸线", "朝向/长度/控制/驱动待深化；不占J3第五路"], AMBER, AMBER_BG, "32")
    out += txt(990, 746, "27浴缸空管不变", 20, MUTED, 700)
    out += txt(990, 778, "无灯、无带电末端", 17, MUTED)
    return svg_document("03", "两卫与灯带预留变更", "浴霸不是普通筒灯换造型；设备供电与控制必须独立复核", out)


def drawing_4():
    out = label(48, 200, "输入：本地按键与感应，不是四路灯线")
    out += card(50, 235, 320, 110, "S09 衣帽入口", ["20衣帽 / 29夜路", "无源脉冲输入"], BLUE, BLUE_BG, "S09")
    out += card(50, 375, 320, 140, "S10 卧室入口", ["22主灯 / 24外盆 / 20衣帽", "20与S09双处操作", "22与S11双处操作"], BLUE, BLUE_BG, "S10")
    out += card(50, 545, 320, 100, "S11 床头", ["22主灯（第1键）", "23床下另路，不进J3"], BLUE, BLUE_BG, "S11")
    out += card(50, 675, 320, 100, "A7 / A8", ["夜间感应29", "不增加J3路数"], BLUE, BLUE_BG, "A7/A8")
    out += rect(545, 300, 310, 370, TEAL_BG, TEAL, 20, 2.5, oid="J3")
    out += txt(700, 355, "J3", 46, TEAL, 700, "middle")
    out += txt(700, 391, "四路智能控制盒", 25, TEAL, 700, "middle")
    out += txt(700, 433, "L4支路常电", 19, INK, 400, "middle")
    out += txt(700, 470, "4个独立输出", 22, INK, 700, "middle")
    out += txt(700, 515, "可检修固定干格", 18, MUTED, 400, "middle")
    out += txt(700, 546, "背板可拆", 18, MUTED, 400, "middle")
    out += txt(700, 603, "不是四盏灯", 20, RED, 700, "middle")
    out += txt(700, 633, "也不是四个开关", 20, RED, 700, "middle")
    for y in (290, 445, 595, 725):
        out += line(370, y, 470, y, TEAL, 2)
        out += line(470, y, 470, 485, TEAL, 2)
        out += line(470, 485, 545, 485, TEAL, 2, arrow=True)
    out += label(1000, 200, "输出：四个独立灯组")
    outputs = [("Q20", "20a–20d 四盏同组", 250), ("Q22", "主卧主灯一盏", 390), ("Q24", "24a/24b 两盏同组", 530), ("Q29", "衣帽夜路两段同组", 670)]
    for q, name, y in outputs:
        out += card(990, y, 360, 112, q, [name, "独立通断"], TEAL, WHITE, q)
        out += line(855, 485, 920, 485, TEAL, 2)
        out += line(920, 485, 920, y + 50, TEAL, 2)
        out += line(920, y + 50, 990, y + 50, TEAL, 2, arrow=True)
    out += txt(550, 735, "新增32只做灯线预留", 18, AMBER, 700)
    out += txt(550, 765, "不占J3第五路", 18, AMBER, 700)
    return svg_document("04", "J3四路控制盒说明", "四路来自四个独立负载组；本轮不改变J3", out)


def generate():
    drawings = {
        "01-厨房与餐厅灯控变更.svg": drawing_1(),
        "02-开关移位与洗烘干区变更.svg": drawing_2(),
        "03-两卫与灯带预留变更.svg": drawing_3(),
        "04-J3四路控制盒说明.svg": drawing_4(),
    }
    for name, content in drawings.items():
        (ROOT / name).write_text(content.replace("><", ">\n<"), encoding="utf-8")
    return drawings


def validate(drawings):
    checks = []
    def check(name, condition, detail=""):
        checks.append({"name": name, "passed": bool(condition), "detail": detail})
        if not condition:
            raise AssertionError(name + ": " + detail)

    changes = DATA["changes"]
    ids = [c["id"] for c in changes]
    check("12项变更完整", ids == [f"C{i:02d}" for i in range(1, 13)], str(ids))
    check("任务基线正确", DATA["base_commit"] == "1cf022dc704042943ffc5866a3890d22a4241795")
    by_id = {c["id"]: c for c in changes}
    check("厨房三键包含水槽吊灯", "S02.1=新增30水槽吊灯" in by_id["C02"]["after"])
    check("通道与原水槽灯合并", "03a/03b+04a/04b" in by_id["C02"]["after"])
    check("岛台上下灯同键", "05a/05b+31" in by_id["C02"]["after"])
    check("餐吊双控", "S03.1" in by_id["C03"]["after"] and "S04.4" in by_id["C03"]["after"])
    check("S05移至左墙", "阳台左侧墙" in by_id["C05"]["after"])
    check("S13不虚构坐标", "不填写模拟X/Y" in by_id["C09"]["location"])
    check("次卫保留18b", "18b厕位灯保留" in by_id["C08"]["after"])
    check("主卫保留26a", "26a保留" in by_id["C12"]["after"])
    check("J3仍为四路", "本轮不改变J3" in by_id["C10"]["after"])
    check("32不占J3", "不占J3第五路" in by_id["C11"]["after"])

    required_objects = {
        "01-厨房与餐厅灯控变更.svg": ["S02.1", "S02.2", "S02.3", "30", "31", "07", "08"],
        "02-开关移位与洗烘干区变更.svg": ["S05", "S13", "15c", "17", "A3->17"],
        "03-两卫与灯带预留变更.svg": ["18a", "18b", "BH02", "26a", "26b", "BH01", "32"],
        "04-J3四路控制盒说明.svg": ["J3", "Q20", "Q22", "Q24", "Q29"],
    }
    for name, content in drawings.items():
        root = ET.fromstring(content)
        check(name + " XML有效", root.tag.endswith("svg"))
        check(name + " 无外部资源", "http://" not in content.replace("http://www.w3.org/2000/svg", "") and "https://" not in content)
        objects = {el.attrib.get("data-object") for el in root.iter() if el.attrib.get("data-object")}
        missing = set(required_objects[name]) - objects
        check(name + " 对象绑定", not missing, "缺少" + str(sorted(missing)))
        check(name + " 无占位符", "TODO" not in content and "待填" not in content)

    md = (ROOT / "核对.md").read_text(encoding="utf-8")
    for token in ["31岛台下装饰灯", "30水槽吊灯", "取消08", "取消15c", "取消17", "18a", "26b", "洞洞板", "四路智能继电器/控制盒"]:
        check("入口包含" + token, token in md)
    for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", md):
        if "://" not in target and not target.startswith("#"):
            check("链接有效 " + target, (ROOT / target).resolve().exists())
    with (ROOT / "灯控与场景对照表.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    check("CSV至少27条对照", len(rows) >= 27, str(len(rows)))
    check("CSV无空处理", all(r["处理"] for r in rows))
    result = {
        "task": "WB-002",
        "passed": all(c["passed"] for c in checks),
        "checks": checks,
        "files": {}
    }
    for path in sorted(ROOT.iterdir()):
        if path.is_file() and path.name != "校验结果.json":
            result["files"][path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    (ROOT / "校验结果.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    result = validate(generate())
    print(f"WB-002: {len(result['checks'])} checks passed; 4 SVG generated")
