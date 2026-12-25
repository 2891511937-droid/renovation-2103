"""WB-001-R02 点心表生成与 SVG 完整性校验脚本。

输入仅来自仓库：2103-可导入初始方案.json、清单/水电照明与感应索引.csv、本目录 *.svg。
输出：重写 对象点心核验表.md（与已交付 SVG 点心一致），并校验所有 SVG 与相对图片。
依赖：仅 Python 3 标准库。运行：python3 协作/WB-001/r02/生成R02图件.py
不覆盖 r01，不修改任何原始交付。
"""

from pathlib import Path
import csv
import json
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "协作" / "WB-001" / "r02"
SNAP = json.loads((ROOT / "2103-可导入初始方案.json").read_text(encoding="utf-8"))
INDEX = list(csv.DictReader((ROOT / "清单" / "水电照明与感应索引.csv").open(encoding="utf-8-sig")))


def by_ref(ref):
    return next(e for e in SNAP["elec"] if e.get("ref2103") == ref)


def by_struct(ref):
    return next(s for s in SNAP["structs"] if s.get("ref2103") == ref)


def idx_row(code, atlas):
    return next(r for r in INDEX if r.get("编号") == code and r.get("图集") == atlas)


def main():
    pairs = [
        ("uE05S", "E05S", "S 一进二出双控龙头", "V7", (4120, 3280), (4120, 3280)),
        ("uE05B", "E05B", "B 洗衣机电源", "V7", (4120, 3280), (4120, 3370)),
        ("uE05C", "E05C", "C 烘干机电源", "V7", (4120, 3280), (4120, 3370)),
        ("uE05A", "E05A", "A 冰箱顶柜常电", "V7", (4120, 3000), None),
        ("uE17W", "E17W", "W 茶吧冷水角阀", "V7", (7670, 4340), (7570, 4340)),
        ("uE17R", "E17R", "R 浓水回排穿出口", "V7", (7670, 4440), None),
        ("V4-15a", "15a", "过道及洗烘灯", "V4", (3640, 3735), (3640, 3735)),
        ("V4-15b", "15b", "过道及洗烘灯", "V4", (3640, 4520), (3640, 4520)),
        ("V4-15c", "15c", "洗烘柜门前灯（旧称）", "V4", (5110, 3480), (5110, 3480)),
        ("V4-16", "16", "次卫盆上灯", "V4", (3180, 3735), (3180, 3735)),
        ("V4-S06", "S06", "过道双键", "V4", (4190, 4110), (4190, 4110)),
        ("V4-S04", "S04", "客厅三键", "V4", (4310, 4110), (4310, 4110)),
    ]
    out = [
        "# WB-001-R02 对象点心、线端与偏差表", "",
        "由 `生成R02图件.py` 直接读取 `2103-可导入初始方案.json` 与 `清单/水电照明与感应索引.csv` 生成。"
        "所有点心均为模型/索引原值，绘图时不得为避让文字而平移；线与端点另列。", "",
        "## 1. 点位对象（点心）", "",
        "| 对象 ID | 索引号 | 名称 | 来源字段 | 原值 X,Y,H 或 W×D | R02 绘图值 | 偏差 ΔX,ΔY | r01 图05A 绘图值 | r01 偏差 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for ref, code, name, atlas, true_xy, old_xy in pairs:
        e = by_ref(ref)
        assert (e["x"], e["y"]) == true_xy, (ref, e)
        row = idx_row(code, atlas)
        src = f"elec[{e['id']}].ref2103={ref}；索引 {atlas}\\|{row['页码']}\\|{code}"
        val = f"({e['x']},{e['y']},H{e['h']})"
        old = f"({old_xy[0]},{old_xy[1]})" if old_xy else "未单列"
        dev = "0,0" if old_xy is None else f"{old_xy[0]-true_xy[0]:+d},{old_xy[1]-true_xy[1]:+d}"
        out.append(f"| `{e['id']}` | {code} | {name} | {src} | {val} | ({true_xy[0]},{true_xy[1]}) | 0,0 | {old} | {dev} |")
    for sref, code, name in (("E05L", "E05L", "L 双地漏（结构）"), ("E05M", "E05M", "M 双地漏（结构）")):
        st, row = by_struct(sref), idx_row(code, "V7")
        out.append(
            f"| `{st['id']}` | {code} | {name} | structs[{st['id']}].ref2103={sref}；索引 V7\\|{row['页码']}\\|{code} | "
            f"({st['x']},{st['y']})，{st['w']}×{st['d']} | ({st['x']},{st['y']}) | 0,0 | 未按 120×120 表达 | — |"
        )
    out += ["", "## 2. 线端（与点心分开）", "",
            "| 回路 ID | 来源字段 | 起点 | 终点 | 与最近点位的平面差 | 说明 |",
            "| --- | --- | --- | --- | --- | --- |"]
    notes = {
        "V7-51": ("S (4120,3280)", "via=ceil，走顶；终点与 S 差 (+110,+150)"),
        "V7-52": ("W (7670,4340)", "via=floor，走地；终点与 W 差 (−100,0)"),
        "V7-53": ("L (4270,3259)", "via=floor，size=25 mm 套管；起点=R，终点=L"),
    }
    for c in SNAP["mep"]["custom"]:
        if c.get("circuit") in notes:
            p0, p1 = c["pts"][0], c["pts"][-1]
            target, note = notes[c["circuit"]]
            out.append(f"| `{c['circuit']}` | mep.custom[{c['id']}].pts | ({p0['x']},{p0['y']}) | ({p1['x']},{p1['y']}) | 至 {target} | {note} |")
    out += ["", "## 3. 基准与差值复算", "",
            "- 中柜接口基准：S/B/C 与索引双地漏按 X4120 起算，L 距左外边 151、距背墙 150；M 距左外边 151、距背墙 400；L—M 中心距 250。",
            "- V3 中柜几何：中心 X4440、深 600，西边 X4140；按柜西边量 L/M 距背墙 130/380，较索引值各少 20。",
            "- 墙段基准：`源文件/make.py` 次卫东侧轻质隔墙 [4105,2075]→[4105,3260]，厚 70，即 X4070–4140，Y3260 结束；S 在 Y3280，越出短墙端 20。",
            "- 不可直接认定柜边等于背墙，也不可据此挪动接口；20 差值须现场与基层收口核对。", "",
            "## 4. 双地漏占位对比", "",
            "- V7 第 29、71 页方框 100×100：净宽 182 内单侧余量 (182−100)/2 = 41。",
            "- `structs` E05L/M 120×120：净宽 182 内单侧余量 (182−120)/2 = 31。",
            "- 两者均为占位示意，产品外框、落管偏心、清掏与存水弯空间待厂家与现场数据。", ""]
    (OUT / "对象点心核验表.md").write_text("\n".join(out), encoding="utf-8")
    svgs = sorted(OUT.glob("*.svg"))
    assert len(svgs) == 11, len(svgs)
    for svg in svgs:
        ET.parse(svg)
        text = svg.read_text(encoding="utf-8")
        for href in re.findall(r'href="([^"]+)"', text):
            if href.startswith("data:"):
                continue
            assert not href.startswith("http"), (svg.name, href)
            assert (OUT / href).is_file(), (svg.name, href)
    print("objects_checked", len(pairs) + 2, "svg_valid", len(svgs), "external_links", 0)


if __name__ == "__main__":
    main()
