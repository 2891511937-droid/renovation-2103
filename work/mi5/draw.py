"""Build the two V5 trades' drawing sets and embed them in the existing V3 demo."""
from pathlib import Path
from collections import Counter
from math import hypot
import base64
import json
import sys

import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / '源文件'
sys.path.insert(0, str(SOURCE))
import lighting as light

SPEC = json.loads((SOURCE / 'spec.json').read_text())
INDEX = light.build()
RECORDS = INDEX['records']
BY_ID = {r['id']: r for r in RECORDS}
SIGNALS = light.signal_lines()
POINTS = [r for r in RECORDS if r['category'] in ('灯具', '灯带', '浴霸', '预留')]
SWITCHES = [r for r in RECORDS if r['category'] in ('开关', '无线键') and len(r['id']) > 1]
WIDTH, HEIGHT = 1191, 842
INK, TEXT, TEAL, BLUE, AMBER, RULE, PALE = (
    '193147', '445D71', '006C63', '245885', '9D4A1D', 'CEDBE2', 'F1F6F8')
FONT = pdf.Font('china-s')

def color(hexadecimal):
    return tuple(int(hexadecimal[i:i+2], 16) / 255 for i in (0, 2, 4))

class Book:
    def __init__(self, title, count, pages, version='V5'):
        self.doc = pdf.open()
        self.title = title
        self.count = count
        self.pages = pages
        self.version = version
        self.links = []

    def page(self, title, subtitle):
        self.p = self.doc.new_page(width=WIDTH, height=HEIGHT)
        self.p.insert_font(fontname='cn', fontbuffer=FONT.buffer)
        self.box(0, 0, WIDTH, 7, TEAL)
        self.t(38, 44, '万科金色梦想 2103   /   '+self.title+' '+self.version, 16, TEAL)
        self.t(1151, 44, '点位按完成面  ·  尺寸 mm', 13, TEXT, 'right')
        self.t(38, 92, title, 32)
        self.t(38, 122, subtitle, 15, TEXT)
        self.line((38, 141), (1153, 141), RULE)
        self.line((38, 781), (1153, 781), RULE)
        self.t(38, 814, self.title+' '+self.version+'  /  '+str(self.p.number+1).zfill(2)+' / '+str(self.count), 14, TEAL)
        self.t(1152, 814, '以标注尺寸为准  ·  点此回目录', 13, TEXT, 'right')
        self.links.append((self.p.number, pdf.Rect(918,787,1160,827), 1))

    def t(self, x, y, text, size=13, ink=INK, align='left'):
        width = FONT.text_length(str(text), fontsize=size)
        x -= width if align == 'right' else width/2 if align == 'center' else 0
        assert 0 <= x and x + width <= WIDTH and 0 < y < HEIGHT, (self.title,self.p.number,text)
        self.p.insert_text((x, y), str(text), fontname='cn', fontsize=size, color=color(ink))

    def line(self, a, b, ink=RULE, width=1, dash=False):
        self.p.draw_line(a, b, color=color(ink), width=width, dashes='[5 4]' if dash else None)

    def box(self, x, y, w, h, fill, border=None):
        self.p.draw_rect(pdf.Rect(x,y,x+w,y+h), fill=color(fill), color=color(border) if border else None)

    def circle(self, at, rad, ink, fill='FFFFFF', width=1):
        self.p.draw_circle(at, rad, color=color(ink), fill=color(fill), width=width)

    def paragraph(self, x, y, content, length, size=14, line_height=24, ink=TEXT):
        line = ''
        for ch in content:
            if FONT.text_length(line+ch, fontsize=size) > length and line:
                self.t(x,y,line,size,ink)
                y += line_height
                line = ch
            else:
                line += ch
        if line:
            self.t(x,y,line,size,ink)
        return y+line_height

    def heading(self, x, y, title):
        self.t(x,y,title,18,TEAL)

    def block(self, x, y, title, content, length=410):
        self.heading(x,y,title)
        return self.paragraph(x,y+27,content,length)+21

    def table(self, x, y, widths, headings, rows, step=27, size=12.5):
        left = x
        for i, cells in enumerate([headings]+list(rows)):
            self.box(left,y,sum(widths),step,INK if i==0 else PALE if i%2 else 'FFFFFF')
            x = left
            for cell, width in zip(cells,widths,strict=True):
                assert FONT.text_length(str(cell),fontsize=size) <= width-13,(self.title,self.p.number,cell)
                self.t(x+7,y+step*.69,cell,size,'FFFFFF' if i==0 else TEXT)
                x += width
            y += step

    def plan(self, bounds, frame, records, signals=(), routes=(), furniture=False, zoom=False,
             draft=False, landmarks=()):
        left, top, right, bottom = bounds
        xx, yy, ww, hh = frame
        scale = min(ww/(right-left),hh/(bottom-top))
        w, h = (right-left)*scale,(bottom-top)*scale
        ox,oy = xx+(ww-w)/2,yy+(hh-h)/2
        def point(at):
            return (ox+(at[0]-left)*scale,oy+(at[1]-top)*scale)
        def inside(x,y):
            return left <= x <= right and top <= y <= bottom
        def clip_segment(a,b):
            x,y = a
            dx,dy = b[0]-x,b[1]-y
            low,high = 0,1
            for d,v,l,r in [(dx,x,left,right),(dy,y,top,bottom)]:
                if abs(d)<1e-8:
                    if not l<=v<=r:
                        return None
                else:
                    first,second=sorted(((l-v)/d,(r-v)/d))
                    low,high=max(low,first),min(high,second)
            if low<high:
                return point((x+dx*low,y+dy*low)),point((x+dx*high,y+dy*high))
            return None
        def poly_line(vertices, ink, width=1, dash=False):
            for a,b in zip(vertices,vertices[1:]):
                seg = clip_segment(a,b)
                if seg:
                    self.line(*seg,ink,width,dash)
        self.box(xx,yy,ww,hh,'FBFCFD',RULE)
        for wall in SPEC['walls']:
            a,b = wall['a'],wall['b']
            wall_color = ('505D61' if wall.get('bearing') else '9EAEB3') if draft else (
                'A4B4BD' if wall.get('bearing') else 'CBD6DD')
            poly_line([a,b],wall_color,max(1.1,wall['t']*scale))
            for op in wall['openings']:
                if a[0]==b[0]:
                    endpoints=[(a[0],op[k]) for k in ('from','to')]
                elif a[1]==b[1]:
                    endpoints=[(op[k],a[1]) for k in ('from','to')]
                else:
                    continue
                poly_line(endpoints,'FBFCFD',max(1.5,wall['t']*scale+.3))
                poly_line(endpoints,'B5CAD7',.7,op['type']!='window')
        if furniture:
            for item in SPEC['furniture']:
                standard = {'kitchenIsland','counter','vanity','roundTable','washerTower',
                            'mobileDisplay','cabTall','bed18','sofa'}
                additional = {'dishwasher','fridgeFrench','showerScreen','squatToilet','smartToilet',
                              'bathtub','mirrorCabinet','armchair','chest','cabWardrobe',
                              'deskBench2','blinds','curtain','roundCoffee'}
                if item['key'] not in standard and not (draft and item['key'] in additional):
                    continue
                x,y=item['at']; w0,d0=item['w'],item['d']
                if item.get('rot',0)%180==90:
                    w0,d0=d0,w0
                a=(max(left,x-w0/2),max(top,y-d0/2))
                b=(min(right,x+w0/2),min(bottom,y+d0/2))
                if a[0]<b[0] and a[1]<b[1]:
                    if item['key']=='roundTable' and inside(x,y):
                        self.circle(point((x,y)),min(w0,d0)*scale/2,'D4C6B7','F7F2EB',.7)
                    else:
                        ux,uy=point(a); vx,vy=point(b)
                        self.box(ux,uy,vx-ux,vy-uy,'F5EFE7','E1D6C7')
        room_names=[]
        for room in SPEC['rooms']:
            x,y = room['at']
            if not inside(x,y):
                continue
            px,py = point((x,y))
            if draft:
                room_names.append((px,py,room['name']))
            else:
                self.t(px,py-12,room['name'],10,'587181','center')
        for route in routes:
            for branch in [route['pts']]+route['branches']:
                poly_line(branch,route['color'][1:],2.0)
        for relation in signals:
            poly_line(relation['pts'],relation['color'][1:],1.1,relation['signal'])
        shown=[r for r in records if inside(r['x'],r['y'])]
        for r in shown:
            if r.get('pts'):
                poly_line(r['pts'],AMBER,2.2)
        located=[(r,point((r['x'],r['y']))) for r in shown]
        occupied = [pdf.Rect(x-7,y-7,x+7,y+7) for _,(x,y) in located]
        for r,(x,y) in located:
            cat=r['category']
            ink=BLUE if cat in ('开关','无线键','浴霸') else AMBER if cat in ('预留','灯带','窗帘') else TEAL
            if cat in ('浴霸','开关','无线键','预留','窗帘'):
                self.box(x-4,y-4,8,8,'FFFFFF',ink)
                if cat=='预留':
                    self.line((x-3,y-3),(x+3,y+3),ink,.8)
            else:
                self.circle((x,y),3.5,ink)
            size=(12 if zoom else 10) if draft else (11 if zoom else 9)
            label=r['id'].upper()
            width=FONT.text_length(label,fontsize=size)
            chosen = None
            for dx,dy in [(8,-4),(8,11),(-width-8,-4),(-width-8,11),(-width/2,-10),
                          (-width/2,19),(13,-13),(-width-13,-13),(20,21),(-width-20,22),
                          (29,-22),(-width-29,-22),(35,34),(-width-35,34)]:
                box=pdf.Rect(x+dx-2,y+dy-size-1,x+dx+width+2,y+dy+2)
                if xx < box.x0 and box.x1 < xx+ww and yy < box.y0 and box.y1 < yy+hh and not any(box.intersects(i) for i in occupied):
                    chosen=(dx,dy,box)
                    break
            if chosen:
                dx,dy,box=chosen
                occupied.append(box)
                self.line((x,y),(x+dx+(width if dx<0 else 0),y+dy-3),ink,.45)
                self.box(box.x0,box.y0,box.width,box.height,'FFFFFF')
                self.t(x+dx,y+dy,label,size,ink)
        for mx,my,label in landmarks:
            assert inside(mx,my),label
            px,py=point((mx,my))
            w=FONT.text_length(label,fontsize=11)
            label_rect=pdf.Rect(px-w/2-2,py-10,px+w/2+2,py+3)
            if not any(label_rect.intersects(r) for r in occupied):
                self.box(label_rect.x0,label_rect.y0,label_rect.width,label_rect.height,'F7F2EB')
                self.t(px,py,label,11,TEXT,'center')
                occupied.append(label_rect)
        for x,y,name in room_names:
            half=FONT.text_length(name,fontsize=10)/2
            for dy in (-12,14,-24,26):
                base=y+dy
                rect=pdf.Rect(x-half-2,base-10,x+half+2,base+2)
                if xx<rect.x0<rect.x1<xx+ww and yy<rect.y0<rect.y1<yy+hh and not any(rect.intersects(r) for r in occupied):
                    self.t(x,base,name,10,'587181','center')
                    occupied.append(rect)
                    break
        bar=1000*scale
        self.line((xx+15,yy+hh-25),(xx+15+bar,yy+hh-25),TEAL,1.5)
        self.t(xx+15,yy+hh-9,'1 m',10,TEAL)
        return point

    def directory(self, x, y, entries):
        for n, name in entries:
            self.box(x,y,340,42,PALE,RULE)
            self.t(x+12,y+27,name,15,TEAL)
            self.t(x+323,y+27,str(n)+' ›',15,TEAL,'right')
            self.links.append((self.p.number,pdf.Rect(x,y,x+340,y+42),n))
            y += 49

    def finish(self, dest, subset_fonts=True):
        assert len(self.doc)==self.count
        for pg,rect,link in self.links:
            self.doc[pg].insert_link(dict(kind=pdf.LINK_GOTO, **{'from':rect}, page=link-1,to=pdf.Point(0,0)))
        self.doc.set_toc([[1,name,n] for n,name in self.pages])
        self.doc.set_metadata({'title':self.title+' '+self.version+'  /  万科金色梦想 2103'})
        if subset_fonts:
            self.doc.subset_fonts()
        self.doc.save(dest,garbage=4,deflate=True,use_objstms=1)

ALL=(-445,-460,8625,12550)
GROUP_PAGES = [
 (2,'玄关与厨房', (3730,-345,7950,2420), '01 02 03 04 05 06 30 31',[
  ('30 水槽吊灯','吊点 X4560、Y1150。原两盏水槽筒灯同轴，距吊点北侧 400、南侧 400。吊点与水槽轴相差约 195，按实物复核灯罩、龙头与站位。'),
  ('31 岛台下检修侧留线','坐标 X6440、Y2200、H820 为预排。柜成样后由可检修侧引出并封端，驱动空间随选型核定。'),
  ('厨房三键','第 1 键 30；第 2 键同时点亮 03、04；第 3 键只控 05。切配柜底 06 仍由 K 操作。')]),
 (3,'餐厅、客厅与茶吧', (4100,2130,8080,9120), '07 09 10 11 12 28',[
  ('07 餐桌吊灯对圆桌中心','灯心 X6035、Y2900，与圆桌同心。灯罩下缘目标 H1450-1550，吊杆长度随实物及允许的走动空间复核。'),
  ('过渡灯 08 取消','取消该灯和开关动作，原灯位不计安装或采购。保留 28 环槽、09 茶吧层板带和客厅 10、11、12。'),
  ('控制交接','餐吊由厨房 S14 主控、客厅 S04 第 4 键副控。环槽四角分供，驱动和分段长度沿原方案验样。')]),
 (4,'阳台、过道与次卫干区', (2700,3000,8000,11990), '13 14 15 16',[
  ('保留阳台两组灯','13 顶灯、14 前沿踏步带。地台抬高 120。14 灯带按客厅完成面 H80，右端低压接入。'),
  ('洗烘与次卫干区','洗烘柜前 15C 和台盆柜下 17 取消，过道 15A、15B 和次卫盆上 16 保留。柜门开启后复核照明覆盖。'),
  ('S05 移至阳台左墙','从地台北前沿向外窗 205。地台完成面上 1300，等于客厅完成面上 1420。')]),
 (5,'电竞房与 800 库', (190,2440,4850,6140), '19 21',[
  ('19 电竞房顶灯','沿用原单点主灯。桌灯与主机插座独立，固定开关仍在门边。'),
  ('21 800 库顶灯','仍由 S13 控制，柜门门磁沿用原联动。网络设备常电固定。'),
  ('S13 到洞洞板侧','图示在入口内的左侧固定安装位预排，洞洞板分格、安装面、箱体厚度由柜体放样复核。')]),
 (6,'衣帽间和主卧', (-210,5000,4640,12380), '20 22 23 29',[
  ('衣帽间 20 / 29','普通照明 20 与低位引路 29 分开。低位灯目标 H80-120，模型按 H100。'),
  ('主卧 22 / 23','主灯 22 对床心，H 取实际无吊顶顶面，避投影。床下 23 分送两侧，H150 随床架复尺。'),
  ('J3 原四路','固定干格内保留 20、22、24、29 独立输出。23 经原常电与 R23。')]),
 (7,'两卫、外盆与隔墙留线', (2550,1210,4870,11980), '18 24 25 26 27 32 BH02 BH01',[
  ('次卫淋浴 BH02','保留厕位 18B，撤销淋浴筒灯 18A。浴霸占原淋浴照明预排区。'),
  ('主卫淋浴 BH01','保留厕位 26A，26B 改为浴霸。原厂面板、供电、风管、吊顶开孔和检修位与选型联核。'),
  ('32 主卫外盆隔墙留线','预排 X3680、Y8000，在外盆隔墙干侧，出线 H 随镜柜、灯槽立面复尺。仅预留，J3 四路维持。浴缸 27 仍只留空管及牵引线。')]),
]

def members(codes):
    wanted=set(codes.split())
    return [r for r in POINTS if r['id'] in wanted or r.get('group') in wanted]

def point_table(book, items, y):
    rows=[(r['id'].upper(), round(r['x']), round(r['y']), r.get('heightLabel') or ('H'+str(r['z']) if r['z'] else '待复尺'))
          for r in items]
    book.table(734,y,[61,87,87,182],('编号','X','Y','高度或出线条件'),rows,step=22,size=11.5)

def draw_lights():
    pages=[(1,'全屋灯位与预留')]+[(n,t) for n,t,*_ in GROUP_PAGES]+[(8,'灯具、灯带与预留表')]
    book=Book('照明施工图',8,pages)
    book.page('全屋灯位与预留','● 灯位     ━ 灯带     □ 浴霸或预留     ·     局部定位与安装条件见分区图')
    book.plan(ALL,(39,158,680,591),POINTS)
    book.heading(741,181,'按区域查图')
    book.directory(741,199,pages[1:])
    book.block(742,591,'32 套灯具 · 8 组灯带','灯带设计净长 26.97 m。浴霸 2 台单列；31、32 为出线预留。功率和灯型规格按设备及现场复核。')
    for _,name,bounds,codes,blocks in GROUP_PAGES:
        items=members(codes)
        book.page(name,'平面带坐标表  ·  与全屋总平面同坐标  ·  点位接设备前复核完成面及实物')
        if name.startswith('两卫'):
            secondary=[r for r in items if r['id'] in ('18b','BH02')]
            book.plan((2630,1080,4370,3330),(40,160,302,589),secondary,furniture=True,zoom=True)
            book.plan((2840,7700,4850,12180),(354,160,362,589),[r for r in items if r not in secondary],furniture=True,zoom=True)
        else:
            book.plan(bounds,(40,160,676,589),items,furniture=True,zoom=True)
        y=184
        for title,body in blocks:
            y=book.block(734,y,title,body)
        point_table(book,items,y-2)
    book.page('灯具、灯带与预留表','计量按 V5 有效点位。浴霸与灯线预留单列，具体功率、驱动和色温以采购复核为准。')
    rows=[]
    for i,group in sorted(light.g.items()):
        records=members(f'{i:02}')
        if not records or i==27:
            continue
        count=f'{len(records)} 套' if i in light.pts else f'{sum(r["length"] for r in records)/1000:g} m'
        rows.append((f'{i:02}',group[0],group[2],count,group[1]))
    for off,x in [(0,40),(14,611)]:
        book.table(x,160,[41,111,104,70,219],('组','区域','灯型','设计量','控制'),rows[off:off+14],step=27,size=12.5)
    book.table(40,584,[65,220,283,548],('编号','区域','类型','实施条件'),[
        ('BH02','次卫淋浴','智能浴霸，1 台','按原厂要求复核供电、面板、风管、检修和开孔。'),
        ('BH01','主卫淋浴','浴霸，1 台','原 26B 区域改浴霸，相关接口按选型复核。'),
        ('31','岛台下','灯线预留','柜内可检修侧封端，H820 预排。'),
        ('32','主卫外盆隔墙','灯带线预留','出线高度随镜柜和灯槽，预留点不占 J3 输出。'),
        ('27','浴缸干侧','空管及牵引线','沿原方案保留。'),
    ],step=27)
    return book

def controls_at(tags):
    return [BY_ID[tag] for tag in tags.split()]

def switch_table(book, records, y):
    rows=[]
    for r in records:
        rows.append((r['id'],f'{round(r["x"])}, {round(r["y"])}',str(r['z']),r['keymap']))
    book.table(40,y,[57,116,78,859],('开关','X, Y','中心 H','按键功能'),rows,step=26,size=12.5)

def draw_controls():
    pages=[(1,'全屋开关'),(2,'厨餐客两处控制'),(3,'阳台、洗烘、电竞与 800 库'),
           (4,'衣帽间、主卧与 J3'),(5,'照明回路和设备复核'),(6,'场景、感应与操作验收')]
    book=Book('开关控制图',6,pages)
    book.page('全屋开关与动线','14 处固定面板  ·  蓝框为操作点  ·  实线为分组关系，虚线为信号关系')
    book.plan(ALL,(39,158,680,591),SWITCHES)
    book.heading(741,183,'按任务查图')
    book.directory(741,201,pages[1:])
    y=book.block(742,479,'两处操作同一盏餐吊','厨房内 S14 有线主控，客厅 S04 第 4 键智能副控，两处操作同一灯组 07。')
    book.block(742,y,'保留 J3 四路','20、22、24、29 分开控制。床下 23 单独接 R23。两个浴霸走原厂控制。')

    book.page('厨餐客开关与餐吊双控','厨房三键分组明确  ·  S14 放在厨房内侧  ·  S04 在客厅侧')
    rows=controls_at('S01 S02 S14 S03 S04')
    book.plan((3780,-270,7990,4650),(40,160,676,426),rows+[BY_ID['07'],BY_ID['30']],
              [signal for signal in SIGNALS if signal['page']==2],furniture=True,zoom=True)
    y=184
    for title,body in [
        ('S02 厨房三键','① 水槽吊灯 30　② 水槽筒灯 04＋通道灯 03　③ 岛台顶灯 05。岛台下的 31 单独预留。'),
        ('S14 厨房内有线主控','标在原厨房返墙内侧，距返墙东端 80，中心 H1450。和 S02 分盒，复核燃气设备检修净空、底盒和门边。'),
        ('S04.4 客厅智能副控','洗烘柜南端靠客厅一面，中心 H1300。验样确认两处状态一致，且 S14 可本地手动操作。S03 餐厅面板第 1、2 键留空。')
    ]:
        y=book.block(734,y,title,body)
    switch_table(book,rows,605)

    book.page('阳台、洗烘、电竞与 800 库','旧 S05 沙发侧位撤销  ·  800 库洞洞板侧预排  ·  涉及柜面按木作完成线复尺')
    rows=controls_at('S05 S06 S07 S08 S13')
    book.plan((160,2900,4880,6220),(40,160,483,425),rows,[s for s in SIGNALS if s['page']==3],furniture=True,zoom=True)
    book.plan((4500,9170,7310,11900),(539,160,251,425),rows,[s for s in SIGNALS if s['page']==3],furniture=True,zoom=True)
    y=184
    for title,body in [
        ('S05  阳台左实墙','地台完成面上 1300，折合客厅 1420。距地台前沿 205。两键分别控顶灯 13、踏步 14。'),
        ('S13  洞洞板一侧','模型预排入口内侧 105、H1150。以可装固定板和实际排孔为准，避开活动门、层板。'),
        ('S06 / S07','S06 控过道 15A、15B 和盆上 16。S07 控厕位 18B，原柜灯按键留空。A3 当前不执行点灯。')
    ]:
        y=book.block(813,y,title,body,332)
    switch_table(book,rows,605)

    book.page('衣帽间、主卧、两卫与 J3','J3 沿用原四路方案  ·  床下 R23 独立  ·  主卫隔墙 32 只留灯线')
    rows=controls_at('S09 S10 S11 S12')
    book.plan((-280,5000,4950,12380),(40,160,626,430),
              rows+[BY_ID['J3'],BY_ID['R23'],BY_ID['32']],[s for s in SIGNALS if s['page']==4],furniture=True,zoom=True)
    book.heading(694,187,'J3 设在衣帽间东柜可检修干格')
    book.table(694,207,[66,158,231],('输出','灯组','按键或感应'),[
        ('R20','20 衣帽顶灯','S09.1 / S10.3'),
        ('R22','22 主卧主灯','S10.1 / S11.1'),
        ('R24','24 主卫外盆灯','S10.2'),
        ('R29','29 衣帽夜路','S09.2；A7 / A8'),
    ],step=32)
    y=book.block(694,398,'另行预留与设备控制','床下 23 由 S11.2 控 R23。主卫外盆隔墙 32 只留线。两处浴霸各用原厂面板与核定供电。',454)
    book.block(694,y,'主卫侧 S12','第 1 键保留主卫厕位 26A，第 2 键保留外盆柜下 25。',454)
    switch_table(book,rows,614)

    book.page('照明回路与施工交接','路线为分区协调，横穿结构的示意线不作为敷设定位。实际管线与保护配置结合现场复核。')
    book.plan(ALL,(40,160,640,587),controls_at('S02 S14 S04 S05 S07 S13')+[BY_ID['J3']],
              routes=INDEX['paths'])
    y=184
    for route in INDEX['paths']:
        codes='、'.join(route['groups'])
        y=book.block(708,y,route['id']+'  '+route['name'],'灯组 '+codes,438)
    y=book.block(708,y,'常电与预留','原床下 C 常电供 R23。浴霸另按说明书设计。31、32 标记线头，留可检修位置并封端。',438)
    book.block(708,y,'设备和规范','电工按选型及现场核实保护、负载、线管和检修条件。电气执行 GB 55024-2022 等适用规范。',438)

    book.page('米家场景、感应和本地操作','12 个场景按本版有效灯组更新。浴霸按原厂控制，线路预留不接入场景。')
    scenarios=INDEX['scenes']
    for i,row in enumerate(scenarios):
        x=40 if i<6 else 612
        y=183+(i%6)*82
        book.heading(x,y,row['id']+'   '+row['name'])
        book.paragraph(x,y+21,row['detail'],510,13,17)
    book.block(40,700,'感应与开关','A1/A2 归家，A4 库门，A5/A9 床侧，A6 外盆，A7/A8 衣帽间。A3 原柜下灯动作清除。',524)
    book.block(612,700,'到场验样','S14 与 S04.4 两处试开关、反馈、断网与来电状态。J3 验证四路独立及多处操作。',524)
    return book

if __name__ == '__main__':
    documents={}
    drawings = (
        ('V5', '2103-照明施工图-V5', draw_lights),
        ('控制', '2103-开关控制图-V5', draw_controls),
    )
    for key,name,build in drawings:
        book = build()
        destination = ROOT / '图纸' / (name+'.pdf')
        book.finish(destination)
        documents[key]={'name':name, 'count':book.count,
                        'data':base64.b64encode(destination.read_bytes()).decode('ascii')}
        print(destination, book.count, destination.stat().st_size)
    books_path=SOURCE/'docs.json'
    originals=json.loads(books_path.read_text())
    documents={key:originals[key] for key in ('图纸','V7')} | documents
    books_path.write_text(json.dumps(documents,ensure_ascii=False,separators=(',',':')))
