"""V4 drawing language on the current model and lighting groups."""
import json
from io import BytesIO
from math import cos, hypot, pi, sin
import os
from pathlib import Path
import re

import pymupdf as pdf
from fontTools import subset
from fontTools.ttLib import TTFont

from draw import AMBER, BLUE, FONT, HEIGHT, INK, PALE, RULE, SOURCE, SPEC, TEAL, TEXT, WIDTH, Book, color

PAPER = 'FAF9F5'
GREEN = '235F51'
BROWN = '423B33'
GRAY = '625B51'
WARM_LINE = 'D9D1C4'
SAND = 'F5F2EB'
CLAY = '9E4B26'
GOLD = 'D88B31'
NAVY = '255783'
PURPLE = '68548A'
AQUA = '317477'
PALETTE = {INK:BROWN,TEXT:GRAY,TEAL:GREEN,RULE:WARM_LINE,PALE:SAND,
           AMBER:CLAY,BLUE:NAVY,'F4EDE4':'EEE8DD','F3EEE8':'EDE8DE','FBFCFD':'FBFAF6'}
STRUCTURE = json.loads((SOURCE/'structure.json').read_text())
TABS = (
    ('目录',1,1),('总图',2,5),('公共区',6,10),('家政与私区',11,18),
    ('节点',19,21),('按键',22,23),('线路',24,27),('数量',28,28),
    ('米家',29,30),('验收',31,32),('连线',33,36),('详图',37,44),
)
LIGHT_NAMES = {
    '01':'入户','02':'展示','03':'通道','04':'水槽','05':'岛台顶灯','06':'切配',
    '07':'餐吊','09':'茶吧','10':'客厅主灯','11':'电视侧','12':'沙发侧','13':'阳台顶灯',
    '14':'台阶','15':'过道','16':'次卫盆上','18':'次卫厕位','19':'电竞房','20':'衣帽',
    '21':'库灯','22':'卧室主灯','23':'床下','24':'主卫外盆','25':'外盆柜下','26':'主卫厕位',
    '27':'浴缸空管','28':'环槽','29':'衣帽夜路','30':'水槽吊灯','31':'岛台只留线','32':'隔墙只留线',
}
DEVICE_NAMES = {
    'S01':'玄关四键','S02':'厨房三键','S03':'餐区四键','S04':'客厅四键','S05':'阳台左墙',
    'S06':'过道双键','S07':'次卫干侧','S08':'电竞门边','S09':'衣帽入口','S10':'主卧入口',
    'S11':'床头双键','S12':'主卫门外','S13':'洞洞板侧','S14':'厨房餐吊主控',
    'F01':'沙发无线键','F02':'床头无线键','F03':'桌边选配','K':'切配灯键','T':'茶吧灯键',
    'A1':'入户门磁','A2':'人体＋光感','A3':'原感应待核','A4':'库门门磁','A5':'离床感应',
    'A6':'外盆感应','A7':'衣帽入口','A8':'衣帽内侧','A9':'离床感应',
    'M1':'电竞卷帘电源','M2':'衣帽帘电源','M3':'主卧蜂巢帘','M4':'客厅内帘','M5':'外窗百叶',
    'W1':'厨下水浸','W2':'洗烘水浸','W3':'茶吧水浸','W4':'基站水浸','W5':'外盆水浸',
    'BH01':'主卫浴霸','BH02':'次卫浴霸','HUB':'中枢网关','G':'燃气报警','J3':'四路控制盒',
    'R06':'切配模块','R09':'茶吧模块','R23':'床下模块','D14':'踏步驱动','DB':'配电箱',
}
MAINS = {'07','10','13','19','21','22','30'}
FITTINGS = {
    'counter','cabBase','kitchenIsland','fridgeFrench','washerTower','roundTable','chair',
    'sofa','loveseat','armchair','mobileDisplay','curtain','showerSet','showerScreen',
    'squatToilet','smartToilet','vanity','deskBench2','gamingChair','blinds','cabTall','cabWardrobe',
    'dresser','stool','bed18','nightstand','chest','bathtub','roundCoffee','ottoman',
    'floorLamp','kitchenTrolley','freePlatform','plant','mirror','ledMirror','mirrorCabinet',
}


def book_characters():
    base=Path(__file__).parent
    paths=[base/name for name in ('style.py','front.py','complete.py','detail.py','draw.py')]
    paths.extend(SOURCE/name for name in ('lighting.py','spec.json'))
    return set(''.join(path.read_text() for path in paths)) | {chr(n) for n in range(32,256)}


def load_font(env, candidates, chars):
    override=os.environ.get(env)
    if override:
        candidates=[(override,0),*candidates]
    for path,index in candidates:
        if not Path(path).is_file():
            continue
        with TTFont(path,fontNumber=index) as font:
            options=subset.Options(retain_gids=True)
            options.drop_tables.append('meta')
            selection=subset.Subsetter(options=options)
            selection.populate(text=''.join(sorted(chars)))
            selection.subset(font)
            stream=BytesIO()
            font.save(stream)
        return pdf.Font(fontbuffer=stream.getvalue())
    return FONT


FONT_CHARS=book_characters()
REGULAR=load_font('LIGHTING_FONT', [
    ('/System/Library/Fonts/Hiragino Sans GB.ttc',0),('C:/Windows/Fonts/msyh.ttc',0),
],FONT_CHARS)
BOLD=load_font('LIGHTING_FONT_BOLD', [
    ('/System/Library/Fonts/Hiragino Sans GB.ttc',2),('C:/Windows/Fonts/msyhbd.ttc',0),
],FONT_CHARS)
TOKENS=re.compile(r'[A-Za-z0-9]+(?:[./+–-][A-Za-z0-9]+)*(?: (?:mm|cm|K|m)\b)?|.')


def text_font(font,text):
    return font if all(ch.isspace() or font.has_glyph(ord(ch)) for ch in text) else FONT


class StudioBook(Book):
    def install_fonts(self):
        for name,font in (('cn',FONT),('body',REGULAR),('heavy',BOLD)):
            self.p.insert_font(fontname=name,fontbuffer=font.buffer)

    def t(self,x,y,text,size=13,ink=INK,align='left',bold=False):
        text=str(text)
        name='heavy' if bold else 'body'
        font=text_font(BOLD if bold else REGULAR,text)
        if font is FONT:
            name='cn'
        width=font.text_length(text,fontsize=size)
        x-=width if align=='right' else width/2 if align=='center' else 0
        assert -.1<=x and x+width<=WIDTH+.1 and 0<y<HEIGHT,(self.p.number,text,x,width)
        self.p.insert_text((x,y),text,fontname=name,fontsize=size,color=color(PALETTE.get(ink,ink)),
                           render_mode=2 if bold and font is FONT else 0,border_width=.018)

    def line(self,a,b,ink=RULE,width=1,dash=False):
        super().line(a,b,PALETTE.get(ink,ink),width,dash)

    def box(self,x,y,w,h,fill,border=None,radius=0):
        self.p.draw_rect(pdf.Rect(x,y,x+w,y+h),fill=color(PALETTE.get(fill,fill)),
                         color=color(PALETTE.get(border,border)) if border else None,
                         radius=min(radius/max(min(w,h),.01),.5) if radius else None,width=.66)

    def heading(self,x,y,title):
        self.t(x,y,title,17,TEAL,bold=True)

    def paragraph(self,x,y,content,length,size=14,line_height=24,ink=TEXT):
        font=text_font(REGULAR,content)
        line=''
        for token in TOKENS.findall(content):
            if line and font.text_length(line+token,fontsize=size)>length:
                self.t(x,y,line.rstrip(),size,ink)
                y+=line_height
                line=token.lstrip()
            else:
                line+=token
        if line:
            self.t(x,y,line,size,ink)
        return y+line_height

    def page(self,title,subtitle):
        self.p=self.doc.new_page(width=WIDTH,height=HEIGHT)
        self.install_fonts()
        self.chrome(title,subtitle)

    def chrome(self,title,subtitle,legacy=False):
        n=self.p.number+1
        self.box(0,0,WIDTH,5,GREEN)
        left_title=f'万科金色梦想  /  2103   ·   智能照明施工详图   {self.version}'
        self.t(34,30,left_title,11.6,GREEN,bold=True)
        x=1156
        for caption,start,end in reversed(TABS):
            target=41 if caption=='按键' and n>=41 else start
            selected=(start<=n<=end)
            if n in (37,41) and caption=='按键':
                selected=True
                target=n
            if n in (37,41) and caption=='详图':
                selected=False
            width=BOLD.text_length(caption,fontsize=10.1)+16
            x-=width
            self.box(x,13,width,21,GREEN if selected else SAND,radius=2.2)
            self.t(x+width/2,27.6,caption,10.1,'FFFFFF' if selected else BROWN,'center',bold=True)
            self.links.append((n-1,pdf.Rect(x,13,x+width,34),target))
            x-=4
        self.t(34,69,title,27 if n==1 else 24.5,BROWN,bold=True)
        self.t(1155,68,f'L  /  {n:02d}',16,CLAY,'right',bold=True)
        self.t(35,92,subtitle,11.6,GRAY)
        self.line((34,105),(1156,105),BROWN,1)
        if not legacy:
            self.footer()

    def finish(self,dest):
        # Studio fonts were already subset with retained CFF glyph IDs.
        super().finish(dest,subset_fonts=False)

    def footer(self):
        n=self.p.number+1
        self.line((34,790),(1156,790),WARM_LINE,.8)
        self.box(35,800,50,17,'E7EFE9',radius=2)
        self.t(60,812.2,'读图',10.4,GREEN,'center',bold=True)
        self.t(94,812,'图上读用途，按编号查尺寸、开关和联动。H 自该处完成面起量。',10.5,GREEN,bold=True)
        self.t(35,831,'底图依据  /  户型白模与水电 V7.2    ·    新绘页尺寸 mm，保留旧详图按页内 cm。',9.5,GRAY)
        for label,x,target in (('上一页',887,max(n-1,1)),('下一页',944,min(n+1,self.count))):
            self.t(x,822,label,10.2,GREEN,bold=True)
            self.links.append((n-1,pdf.Rect(x-3,801,x+45,830),target))
        self.t(1156,822,f'{self.version}  施工协调图    {n:02d} / {self.count:02d}',10.5,CLAY,'right',bold=True)

    def table(self,x,y,widths,headings,rows,step=27,size=12.5):
        for i,cells in enumerate([headings]+list(rows)):
            self.box(x,y,sum(widths),step,BROWN if not i else SAND if i%2 else 'FFFFFF',
                     radius=2 if not i else 0)
            left=x
            for j,(cell,w) in enumerate(zip(cells,widths,strict=True)):
                cell=str(cell)
                font=text_font(BOLD if not i or not j else REGULAR,cell)
                text_size=min(size,(w-13)/max(1,font.text_length(cell,fontsize=1)))
                assert text_size>=size*.85,(self.p.number,cell)
                self.t(left+7,y+step*.67,cell,text_size,'FFFFFF' if not i else GREEN if not j else GRAY,
                       bold=(not i or not j))
                left+=w
            y+=step

    def band(self,x,y,w,h,title,text,amber=False):
        fill,ink=('FAEFDF',CLAY) if amber else ('E8F0EB',GREEN)
        self.box(x,y,w,h,fill,radius=3)
        self.box(x,y,3,h,ink)
        self.t(x+13,y+19,title,12.4,ink,bold=True)
        end=self.paragraph(x+13,y+38,text,w-26,11.4,17)
        assert end-17<y+h-2,(self.p.number,title,end,y+h)

    def plan(self,bounds,frame,records,signals=(),routes=(),furniture=True,zoom=False,
             draft=False,landmarks=(),white=False,legend=()):
        return Plan(self,bounds,frame,zoom,white).draw(records,signals,routes,furniture,landmarks,legend)


class Plan:
    def __init__(self,book,bounds,frame,zoom,white):
        self.book=book
        self.bounds=bounds
        self.frame=pdf.Rect(frame[0],frame[1],frame[0]+frame[2],frame[1]+frame[3])
        self.zoom=zoom
        self.white=white
        x,y,right,bottom=bounds
        self.scale=min(frame[2]/(right-x),frame[3]/(bottom-y))
        self.ox=frame[0]+(frame[2]-(right-x)*self.scale)/2-x*self.scale
        self.oy=frame[1]+(frame[3]-(bottom-y)*self.scale)/2-y*self.scale

    def point(self,p):
        return (self.ox+p[0]*self.scale,self.oy+p[1]*self.scale)

    def inside(self,x,y):
        a,b,c,d=self.bounds
        return a<=x<=c and b<=y<=d

    def shape(self,points,fill=None,stroke=None,width=.7):
        shape=self.book.p.new_shape()
        pts=[self.point(p) for p in points]
        shape.draw_polyline(pts)
        shape.finish(fill=color(fill) if fill else None,color=color(stroke) if stroke else None,
                     width=width,closePath=bool(fill))
        shape.commit()

    def rect(self,x,y,w,h,fill,stroke=None,radius=0):
        px,py=self.point((x,y))
        self.book.box(px,py,w*self.scale,h*self.scale,fill,stroke,radius)

    def path(self,pts,ink,width=.8,dash=False):
        for a,b in zip(pts,pts[1:]):
            self.book.line(self.point(a),self.point(b),ink,width,dash)

    def walls(self):
        for r in STRUCTURE['rooms']:
            fill='F2F6F5' if r['name'] in ('家政区','卫生间','主卫','次卫','阳台') or '卫生间' in r['name'] else 'F9F6EF'
            self.shape(r['poly'],fill)
        for wall in SPEC['walls']:
            a,b=wall['a'],wall['b']
            if a[0]!=b[0] and a[1]!=b[1]:
                self.path((a,b),BROWN,wall['t']*self.scale)
                continue
            hor=a[1]==b[1]
            thick=wall['t']
            x,y=min(a[0],b[0]),min(a[1],b[1])
            if hor:
                y-=thick/2
                w,h=abs(a[0]-b[0]),thick
            else:
                x-=thick/2
                w,h=thick,abs(a[1]-b[1])
            fill='473F36' if thick>=180 else '82766A' if thick>=75 else 'BAB4A9'
            self.rect(x,y,w,h,fill)
        for wall in SPEC['walls']:
            a,b=wall['a'],wall['b']
            if a[0]!=b[0] and a[1]!=b[1]:
                continue
            hor=a[1]==b[1]
            axis=0 if hor else 1
            thick=wall['t']
            for op in wall['openings']:
                start,end=op['from'],op['to']
                span=end-start
                if hor:
                    x,y=start,a[1]-thick/2
                    w,h=span,thick
                else:
                    x,y=a[0]-thick/2,start
                    w,h=thick,span
                opening=op['type']
                pane='EAF2F3' if opening=='window' else 'FBFAF6'
                self.rect(x,y,w,h,pane,'9BB1B9' if opening=='window' else None)
                if opening=='window':
                    step=thick*.22
                    for offset in (-step,step):
                        self.path(((start,a[1]+offset),(end,a[1]+offset)) if hor else
                                  ((a[0]+offset,start),(a[0]+offset,end)),'A5B9C0',.58)
                elif opening=='hole':
                    self.path(((start,a[1]),(end,a[1])) if hor else ((a[0],start),(a[0],end)),'A6B5B9',.72,True)
                elif op.get('into') and op.get('hinge') in ('from','to'):
                    hinge=list(a)
                    at_start=op['hinge']=='from'
                    hinge[axis]=start if at_start else end
                    closed=(0 if at_start else pi) if hor else (pi/2 if at_start else -pi/2)
                    sense=op['into'][1-axis]-hinge[1-axis]
                    opened=(pi/2 if sense>0 else -pi/2) if hor else (0 if sense>0 else pi)
                    angle=(opened-closed+pi)%(2*pi)-pi
                    angles=[closed+angle*i/12 for i in range(13)]
                    arc=[(hinge[0]+span*cos(z),hinge[1]+span*sin(z)) for z in angles]
                    self.path(arc,'9CB2B9',.68,True)
                    self.path((hinge,arc[-1]),'746B60',.9)

    def furniture(self):
        items=sorted(SPEC['furniture'],key=lambda f:(f['key']!='freePlatform',f['key'] in ('curtain','blinds')))
        for f in items:
            k=f['key']
            name=f['name']
            is_surface=k=='freeBox' and name.startswith('茶吧 · 通长台面')
            if k not in FITTINGS and not is_surface:
                continue
            x,y=f['at']
            w,h=f['w'],f['d']
            if f.get('rot',0)%180==90:
                w,h=h,w
            if not self.inside(x,y) and not self.frame.intersects(pdf.Rect(self.point((x-w/2,y-h/2)),self.point((x+w/2,y+h/2)))):
                continue
            edge='B8AFA1'
            fill='EEE9E0'
            if k=='freePlatform':
                self.rect(x-w/2,y-h/2,w,h,'F1EBDF','D5C8B7')
                continue
            if k in ('roundTable','roundCoffee','ottoman','floorLamp','plant'):
                self.book.circle(self.point((x,y)),min(w,h)*self.scale/2,'99ADB3','F4F0E7',.72)
                continue
            if k in ('curtain','blinds','showerScreen','mirror','ledMirror'):
                self.rect(x-w/2,y-h/2,w,h,'E9F0F1','A4B7BF')
                continue
            if k=='mobileDisplay':
                if w<h:
                    self.rect(x-w/2+25,y-h/2,w*.16,h,'686860','827B70',1)
                    depth=w*.48
                    for dy in (-h*.29,h*.29):
                        self.path(((x-depth,y+dy),(x+depth,y+dy)),'9A9488',.8)
                else:
                    self.rect(x-w/2,y-h/2+25,w,h*.16,'686860','827B70',1)
                continue
            ww,hh=w/2,h/2
            self.rect(x-ww,y-hh,w,h,fill,edge,2.9 if min(w,h)>220 else 0)
            if k in ('sofa','loveseat','armchair','bed18'):
                long_h=h>w
                n=3 if k=='sofa' else 2 if k=='loveseat' else 1
                for i in range(n):
                    if long_h:
                        self.rect(x-ww+w*.12,y-hh+h*(i+.15)/n,w*.70,h*.72/n,'FEFDFC','A9B6B7',2.8)
                    else:
                        self.rect(x-ww+w*(i+.15)/n,y-hh+h*.12,w*.70/n,h*.73,'FEFDFC','A9B6B7',2.8)
                if k=='bed18':
                    for fct in (-.23,.23):
                        self.rect(x-ww+w*.065,y+h*fct-h*.17,w*.18,h*.34,'F4F3EF','ABB6B7',2.3)
            elif k in ('vanity','bathtub','smartToilet','squatToilet','washerTower') or (k=='counter' and '台中盆' in name):
                width,height=w*.73,h*.69
                self.rect(x-width/2,y-height/2,width,height,'FFFDFC','9EAFB5',3)
                r=min(w,h)*self.scale*(.25 if k=='washerTower' else .043)
                self.book.circle(self.point((x,y)),max(r,1.25),'99AFB5','FCFBF7',.7)
            elif k=='counter' and '烟灶' in name:
                for fx in (.035,.19):
                    self.book.circle(self.point((x+w*fx,y)),h*.175*self.scale,'A8B6B7','FCFBF8',.75)
            elif k in ('cabWardrobe','cabTall','deskBench2','kitchenIsland') and w*h>320000:
                if w>h:
                    self.path(((x-w*.07,y-hh),(x-w*.07,y+hh)),edge,.6)
                else:
                    self.path(((x-ww,y+h*.07),(x+ww,y+h*.07)),edge,.6)

    def backdrop(self,records,signals,routes,furniture):
        b=self.book
        dest=b.p
        with pdf.open() as layer:
            b.p=layer.new_page(width=WIDTH,height=HEIGHT)
            if not self.white:
                f=self.frame
                b.box(f.x0,f.y0,f.width,f.height,'FCFBF8')
            self.walls()
            if furniture:
                self.furniture()
            for circuit in routes:
                for vertices in [circuit['pts'],*circuit['branches']]:
                    self.path(vertices,'FFFFFF',3.1)
                    self.path(vertices,circuit['color'][1:],1.85)
            for signal in signals:
                self.path(signal['pts'],'FFFFFF',2.4)
                self.path(signal['pts'],signal['color'][1:],1.18,signal['signal'])
            for r in records:
                if r.get('pts'):
                    self.path(r['pts'],'FFFFFF',4.55)
                    self.path(r['pts'],GOLD,2.6 if self.zoom else 2.2)
            b.p=dest
            dest.show_pdf_page(self.frame,layer,0,clip=self.frame)
        if not self.white:
            f=self.frame
            b.p.draw_rect(f,color=color(WARM_LINE),width=.65)

    def symbol(self,record,point,ink,raised):
        b=self.book
        x,y=point
        k=record['category']
        g=record.get('group')
        scale=1 if self.zoom else .88
        if k=='灯具':
            main=g in MAINS
            rad=(5.6 if main else 3.8)*scale
            b.circle(point,rad+1.05,'FFFFFF','FFFFFF',.8)
            b.circle(point,rad,ink,'F8ECDB' if main else 'E9F2EE',1.2)
            if main:
                for sign in (-1,1):
                    b.line((x-rad*.62,y+sign*rad*.62),(x+rad*.62,y-sign*rad*.62),ink,.94)
            else:
                b.circle(point,rad*.35,ink,ink,.45)
        elif k in ('浴霸','预留','开关','无线键','窗帘'):
            radius=(5 if k in ('浴霸','预留') else 3.8)*scale
            b.box(x-radius,y-radius,radius*2,radius*2,'FFFFFF',ink,radius=1.1)
            if k in ('浴霸','预留'):
                b.line((x-radius*.65,y-radius*.65),(x+radius*.65,y+radius*.65),ink,1)
                if k=='浴霸':
                    b.line((x-radius*.65,y+radius*.65),(x+radius*.65,y-radius*.65),ink,1)
            else:
                b.circle(point,1.2,ink,ink,.4)
        elif raised:
            b.circle(point,3.0*scale,'FFFFFF',ink,1)
        else:
            b.circle(point,3.2*scale,ink,'FFFFFF',1)

    def draw(self,records,signals,routes,furniture,landmarks,legend):
        self.backdrop(records,signals,routes,furniture)
        b=self.book
        tagged=[]
        occupied=[]
        reserved=set()
        for r in records:
            if not self.inside(r['x'],r['y']):
                continue
            category=r['category']
            group=r.get('group')
            if category=='灯带' and group in reserved:
                continue
            if category=='灯带':
                reserved.add(group)
            point=self.point((r['x'],r['y']))
            if category=='灯带' and group=='28':
                point=self.point((6035,2550)) if self.inside(6035,2550) else point
            ink=(
                CLAY if category in ('预留','灯带','浴霸') or group in MAINS or r['id'] in ('G','K','T') else
                PURPLE if category in ('窗帘','无线键','控制与安全') else
                NAVY if category=='开关' else AQUA if category in ('感应','水浸') else GREEN
            )
            raised=category!='灯具'
            num=r['id'].upper()
            if category=='灯带':
                num=group
            elif category=='灯具' and not self.zoom and num not in ('18B','26A'):
                num=group
            words=LIGHT_NAMES.get(group or r['id']) or DEVICE_NAMES.get(r['id'],r['name'])
            if r['id']=='01c':
                words='归家通道'
            tag=num+' '+words
            tagged.append((r['id'],tag,point,ink,raised))
            occupied.append(pdf.Rect(point[0]-5.6,point[1]-5.6,point[0]+5.6,point[1]+5.6))
            self.symbol(r,point,ink,raised)
        if legend:
            x,y=self.frame.tl
            rect=pdf.Rect(x+8,y+8,x+182,y+27+len(legend)*18)
            b.box(rect.x0,rect.y0,rect.width,rect.height,'FFFFFF',WARM_LINE,radius=3)
            b.t(rect.x0+8,rect.y0+17,'读图示例',10.2,BROWN,bold=True)
            b.line((rect.x0+7,rect.y0+24),(rect.x1-7,rect.y0+24),WARM_LINE,.68)
            for i,(code,desc,ink) in enumerate(legend):
                base=rect.y0+39+17.1*i
                b.t(rect.x0+8,base,code,9.6,ink,bold=True)
                b.t(rect.x0+72,base,desc,9.6,GRAY)
            occupied.append(rect)
        # Prefer the nearest clear callout, placing full tags before smaller fixture notes.
        priority=sorted(tagged,key=lambda item:(not item[4],item[2][1],item[2][0]))
        for ident,label,point,ink,raised in priority:
            self.callout(label,point,ink,raised,occupied)
        hints=landmarks or [(row['at'][0],row['at'][1],row['name']) for row in SPEC['rooms']]
        for x,y,name in hints:
            if not self.inside(x,y):
                continue
            px,py=self.point((x,y))
            w=REGULAR.text_length(name,fontsize=10)
            for dy in (0,14,-14,27,-27):
                label=pdf.Rect(px-w/2-1,py+dy-10,px+w/2+1,py+dy+3)
                if self.frame.contains(label) and not any(label.intersects(r) for r in occupied):
                    b.t(px,py+dy,name,10,'796B5D','center')
                    occupied.append(label)
                    break
        return self.point

    def callout(self,label,point,ink,raised,occupied):
        b=self.book
        x,y=point
        box_frame=self.frame+ (2,2,-2,-2)
        label_box=None
        for size in ((11.1,10.3,9.3) if self.zoom else (9.8,9.1,8.2)):
            w=text_font(BOLD,label).text_length(label,fontsize=size)+9
            h=size+6
            pad_x=w/2+9
            pad_y=h/2+8
            steps=(0,13,27,43,61,83,109)
            for extra in steps:
                offsets=[
                    (pad_x+extra,0),(-pad_x-extra,0),(0,-pad_y-extra),(0,pad_y+extra),
                    (pad_x+extra,-pad_y*.72),(-pad_x-extra,-pad_y*.72),
                    (pad_x+extra,pad_y*.72),(-pad_x-extra,pad_y*.72),
                    ((pad_x+extra)*.6,-pad_y-extra),(-(pad_x+extra)*.6,-pad_y-extra),
                    ((pad_x+extra)*.6,pad_y+extra),(-(pad_x+extra)*.6,pad_y+extra),
                ]
                for dx,dy in offsets:
                    box=pdf.Rect(x+dx-w/2,y+dy-h/2,x+dx+w/2,y+dy+h/2)
                    if box_frame.contains(box) and not any(box.intersects(r+(-1,-1,1,1)) for r in occupied):
                        label_box=box
                        break
                if label_box is not None:
                    break
            if label_box is not None:
                break
        assert label_box is not None,(b.p.number+1,label,point)
        rect=label_box
        # Use a white halo so the leader stays legible over dark walls and furniture.
        end=(max(rect.x0,min(rect.x1,x)),max(rect.y0,min(rect.y1,y)))
        if raised or hypot(end[0]-x,end[1]-y)>12:
            b.line(point,end,'FFFFFF',2.4)
            b.line(point,end,ink,.84)
        b.box(rect.x0,rect.y0,rect.width,rect.height,ink if raised else 'FFFFFF',
              'FFFFFF' if raised else None,radius=2.5)
        b.t((rect.x0+rect.x1)/2,rect.y0+rect.height*.70,label,size,
            'FFFFFF' if raised else ink,'center',bold=True)
        occupied.append(rect)
