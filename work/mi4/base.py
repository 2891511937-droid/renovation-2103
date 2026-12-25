from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import landscape,A3
import re,math,sys
from collections import Counter
out=Path('outputs'); w=Path('work/mi4')
W,H=landscape(A3)
dest=w/'2103-米家智能照明施工图集-V4-开关优化版.pdf'
for nm,f in [('R','msyh.ttc'),('B','msyhbd.ttc'),('A','arialbd.ttf')]:
 fm.registerFont(TTFont(nm,'C:/Windows/Fonts/'+f,subfontIndex=0))
c=canvas.Canvas(str(dest),pagesize=(W,H),pageCompression=1)
c.setTitle('2103  /  米家智能照明施工图集  ·  V4 开关优化版')
c.setAuthor('2103 住宅设计')
ink='#332C27'; mute='#584E45'; gray='#806F60';rule='#DED9CE';pale='#F8F6F1'; white='#FFFFFF'
teal='#266355';tealt='#E9F1EC'; amber='#A64C20';gold='#D8862C';sand='#FCF0DF';blue='#205D9A';ice='#E5F0FC';red='#A33E26';redt='#FDEEE7'
wall='#443D37';fll='#FAFBFB';fix='#90A5AD';furn='#E7EEF0';linef='#B0C1C6';pur='#70569D'
missing=set();checks=[];page=0
def col(x):return HexColor(x)
def pen(stroke,width=1,dash=()):
 c.setLineWidth(width);c.setDash(dash);c.setStrokeColor(col(stroke));c.setLineCap(1);c.setLineJoin(1)
def box(x,y,wid,hei,fill=white,stroke=None,lw=.65,rad=0,dash=()):
 if fill:c.setFillColor(col(fill))
 if stroke:pen(stroke,lw,dash)
 if rad:c.roundRect(x,H-y-hei,wid,hei,rad,stroke=int(bool(stroke)),fill=int(bool(fill)))
 else:c.rect(x,H-y-hei,wid,hei,stroke=int(bool(stroke)),fill=int(bool(fill)))
def line(x1,y1,x2,y2,s=rule,l=.75,dash=()):
 pen(s,l,dash);c.line(x1,H-y1,x2,H-y2)
def circ(x,y,r,fill=white,s=None,l=.7):
 if fill:c.setFillColor(col(fill))
 if s:pen(s,l)
 c.circle(x,H-y,r,stroke=int(bool(s)),fill=int(bool(fill)))
def t(x,y,string,sz=12,co=ink,font='R',align='l',mw=None):
 st=str(string)
 if not st:return
 ft=fm.getFont(font)
 for ch in st:
  if not ft.face.charToGlyph.get(ord(ch)) and ch!=' ':missing.add((font,ch))
 orig=sz;tw=fm.stringWidth(st,font,sz)
 if mw and tw>mw:sz*=mw/tw;tw=mw
 if sz<orig*.9:checks.append((page,round(orig,1),round(sz,1),st[:50]))
 c.setFillColor(col(co));c.setFont(font,sz);start=x-({'c':.5,'r':1}.get(align,0))*tw
 c.drawString(start,H-y,st)
 if start<-1 or start+tw>W+1 or y>H-3:print('OVERFLOW',page,start,y,st)
def panel(x,y,txt,bg=teal,wt=36,size=10.5):
 box(x,y,wt,18,bg,None,rad=3);t(x+wt/2,y+13,txt,size,white,'A','c',wt-4)
def para(x,y,s,width,size=12,lead=19,co=mute,font='R'):
 lines=[]
 for st in s.split('\n'):
  line1=''
  for q in st:
   if fm.stringWidth(line1+q,font,size)>width and q not in '，。、）％！：；』”':
    lines.append(line1);line1=''
   line1+=q
  lines.append(line1)
 for i,st in enumerate(lines):t(x,y+i*lead,st,size,co,font,mw=width+4)
 return y+len(lines)*lead
def link(x,y,ww,hh,pg):
 c.linkRect('',f'P{pg}',(x,H-y-hh,x+ww,H-y),relative=0,thickness=0)
def url(x,y,s,href,sz=10.5):
 t(x,y,s,sz,blue,'B');ww=fm.stringWidth(s,'B',sz);line(x,y+3,x+ww,y+3,blue,.45);c.linkURL(href,(x,H-y-5,x+ww,H-y+sz+3),relative=0,thickness=0)
def head(x,y,txt,sub='',end=1156):
 t(x,y,txt,15.2,ink,'B')
 if sub:t(end,y,sub,10.2,gray,'R','r')
 line(x,y+10,end,y+10,rule,1)
def info(x,y,width,ht,title,note,bg=tealt,ac=teal):
 box(x,y,width,ht,bg,rad=4);box(x,y,3,ht,ac);t(x+14,y+20,title,12,ac,'B')
 last=para(x+14,y+39,note,width-27,10.7,16,mute)
 if last-16>y+ht-3:print('info overflow',page,title,last-16-y,ht)
def pill(x,y,st,fg=teal,bg=tealt):
 ww=fm.stringWidth(st,'B',9.3)+14;box(x,y,ww,17,bg,rad=3);t(x+ww/2,y+12,st,9.3,fg,'B','c');return ww
def dim(x1,y1,x2,y2,lab,orient='h',cl=teal):
 if orient=='h':
  line(x1,y1,x2,y2,cl,.7)
  for u in [x1,x2]:line(u-3,y1+3,u+3,y1-3,cl,1)
  t((x1+x2)/2,y1-5,lab,9.7,cl,'B','c',max(30,x2-x1+15))
 else:
  line(x1,y1,x2,y2,cl,.7)
  for v in [y1,y2]:line(x1-3,v+3,x1+3,v-3,cl,1)
  t(x1-6,(y1+y2)/2+3,lab,10,cl,'B','r')
def key(x,y,width,height,labels,ac=teal):
 box(x,y,width,height,white,ac,.95,2)
 for i,lb in enumerate(labels):
  dw=width/len(labels)
  if i:line(x+i*dw,y+2,x+i*dw,y+height-2,rule,.8)
  t(x+(i+.5)*dw,y+height*.57,lb,9,ac,'B','c',dw-3)
  line(x+(i+.5)*dw-2.5,y+height-6,x+(i+.5)*dw+2.5,y+height-6,ac,.95)
def tabhead(y,cols,xx):
 box(xx[0]-8,y,W-27-xx[0],27,ink,rad=2)
 for tx,word in zip(xx,cols):t(tx,y+18,word,10.8,white,'B')
def keytable(dats):
 xs=[44,113,307,570,724];tabhead(113,['位号','位置与标高  /  cm','正视面板，功能从左至右','控制方式','定位与协调条件'],xs)
 for i,(id,p,labs,mode,remark) in enumerate(dats):
  y=140+i*40
  if i%2==0:box(36,y,W-70,40,pale)
  panel(43,y+11,id,teal,35,10)
  for j,(st,sz,co,fo,mw) in enumerate([(p,11.3,ink,'B',185),(labs,11.2,ink,'R',251),(mode,10.9,teal,'B',143),(remark,10.9,mute,'R',422)]):
   t(xs[j+1],y+24,st,sz,co,fo,mw=mw)
def halfHead(x,top,lab,suf):
 t(x,top,lab,15.2,ink,'B');t(x+540,top,suf,10,mute,'R','r')
 line(x,top+10,x+540,top+10,rule)

import json
from math import hypot
import subprocess,shutil
m=json.loads(next(Path('work').glob('*/交接/*.json')).read_text(encoding='utf-8-sig'))
titles=['读图索引与版本变化','全屋灯位与数量','全屋开关与动线','感应、窗帘与安全','照明分路与主干路径','玄关与展示柜','厨房、水槽与岛台','餐桌、过渡区与茶吧','客厅与原有灯槽','阳台与地台前沿','洗烘柜与次卫干区','次卫湿区','双人电竞房','衣帽间与梳妆台','800 库与网络层板','主卧与床底','主卫外置台盆','主卫内与浴缸','入户与洗烘端立面','床头与投影光路','餐吊、灯槽与旧孔','开关定位表 A','开关定位表 B','灯控线表 A','灯控线表 B','零火开关与多控原理','低压灯带与驱动','灯具与材料统计','米家场景与测试','家庭设备与网络','试光与现场验收','复尺记录与签认','入户与厨餐连线','客厅与阳台连线','次卫、电竞与库连线','主卧套区与多控连线','玄关与餐区四键详图','各区取舍与费用核算']
def begin(n,ttl=None,sub=''):
 global page
 page=n;ttl=ttl or titles[n-1];c.bookmarkPage('P'+str(n));c.addOutlineEntry('%02d   %s'%(n,titles[n-1]),'P'+str(n),0)
 box(0,0,W,H,white);box(0,0,W,5,teal)
 t(35,29,'万科金色梦想    /    2103     ·     米家智能照明施工图集      V4 开关优化版',10.9,teal,'B')
 t(33,65,ttl,24.2,ink,'B',mw=850);t(35,88,sub,11.3,mute,mw=1100)
 t(W-35,64,'L  /  %02d'%n,16.5,amber,'A','r')
 line(34,101,W-34,101,ink,1.1)
 nx=W-35
 for a,g,b in reversed([(1,'目录',1),(2,'总图',5),(6,'公共区',10),(11,'家政与私区',18),(19,'节点',21),(22,'按键',23),(24,'线路',27),(28,'数量',28),(29,'米家',30),(31,'验收',32),(33,'连线',36),(37,'合并',38)]):
  wi=17+fm.stringWidth(g,'B',10);nx-=wi;sel=a<=n<=b
  box(nx,14,wi,21,teal if sel else pale,rad=2);t(nx+wi/2,28.6,g,10,white if sel else mute,'B','c');link(nx,14,wi,21,a);nx-=4
def finish(note='尺寸单位 cm，标高从当地完成面至中心。图面上为入户方向。所有预排坐标需实测校正，不按图形比例施工。'):
 line(34,799,W-34,799,rule,.9)
 readhint(page)
 t(34,832,note,9.5,mute,mw=829)
 for q,lab,xx in [(max(1,page-1),'上一页',883),(min(38,page+1),'下一页',934)]:
  t(xx,821,lab,10,teal,'B');link(xx-3,804,46,24,q)
 t(1156,821,'施工协调版   /   2026.12.24      %02d / 38'%page,10,amber,'B','r')
 c.showPage()
def table(y,xs,hds,rows,rh=38,size=11,end=1156):
 box(xs[0]-9,y,end-xs[0]+9,27,ink,rad=2)
 for i,h in enumerate(hds):t(xs[i],y+18.4,h,10.9,white,'B',mw=(xs+[end])[i+1]-xs[i]-6)
 for i,row in enumerate(rows):
  yy=y+27+i*rh
  if i%2==0:box(xs[0]-9,yy,end-xs[0]+9,rh,pale)
  for j,val in enumerate(row):
   ls=str(val).split('|');ss=size if j else size+.4
   for k,part in enumerate(ls):t(xs[j],yy+rh*.5+ss*.34+(k-(len(ls)-1)/2)*(ss+5),part,ss,teal if not j else ink if j==1 else mute,'B' if j==0 else 'R',mw=(xs+[end])[j+1]-xs[j]-8)
 return y+27+len(rows)*rh
def sect(x,y,ttl,note,width=531,ac=teal):
 t(x,y,ttl,12.5,ac,'B',mw=width);return para(x,y+21,note,width,11.45,18.2,mute)
def num(x):return '%g'%x
def card(x,y,ww,h,ttl,detail,fc=tealt,ac=teal):
 box(x,y,ww,h,fc,rad=4);t(x+ww/2,y+h*.41,ttl,12,ac,'B','c',ww-12);t(x+ww/2,y+h*.75,detail,10.5,mute,'R','c',ww-12)
def arrow(x,y,x2,y2,ac=teal):
 line(x,y,x2,y2,ac,1.1);ang=math.atan2(y2-y,x2-x)
 for z in (-.5,.5):line(x2,y2,x2-6*math.cos(ang+z),y2-6*math.sin(ang+z),ac,1.1)
