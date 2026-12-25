
class Map:
 def __init__(s,bb,area,big=False):
  a,b,u,v=bb;x,y,wi,he=area;s.bb=bb;s.area=area;s.big=big;s.sc=min(wi/(u-a),he/(v-b));s.x=x+(wi-s.sc*(u-a))/2-a*s.sc;s.y=y+(he-s.sc*(v-b))/2-b*s.sc
  c.saveState();path=c.beginPath();path.rect(x,H-y-he,wi,he);c.clipPath(path,stroke=0,fill=0)
  s.base()
 def X(s,u):return s.x+u*s.sc
 def Y(s,u):return s.y+u*s.sc
 def xy(s,u,v):return s.X(u),s.Y(v)
 def end(s):c.restoreState()
 def rect(s,x,y,x2,y2,fc=furn,st=fix,l=.6,rd=0,ds=()):box(*s.xy(x,y),(x2-x)*s.sc,(y2-y)*s.sc,fc,st,l,rd,ds)
 def path(s,x,y,u,v,ac=fix,l=.65,d=()):line(*s.xy(x,y),*s.xy(u,v),ac,l,d)
 def o(s,x,y,r,co=white,st=fix,l=.7):circ(*s.xy(x,y),r*s.sc,co,st,l)
 def word(s,x,y,lab,sz=10,colr=gray):t(s.X(x),s.Y(y)+sz*.35,lab,sz,colr,'B','c')
 def base(s):
  for rm in m['rooms']:
   pn=rm['poly'];p=c.beginPath();p.moveTo(s.X(pn[0][0]/10),H-s.Y(pn[0][1]/10))
   for a,b in pn[1:]:p.lineTo(s.X(a/10),H-s.Y(b/10))
   p.close();c.setFillColor(col('#FCFBF8'));c.drawPath(p,fill=1,stroke=0)
  for a in m['walls']:
   x,y=[v/10 for v in a['a']];u,v=[q/10 for q in a['b']];d=a['thickness']/20
   hor=y==v;st=wall if a['thickness']>=200 else '#83766B'
   s.rect(min(x,u)-(0 if hor else d),min(y,v)-(d if hor else 0),max(x,u)+(0 if hor else d),max(y,v)+(d if hor else 0),st,None)
   for op in m['openings']:
    if op['wall']!=a['id']:continue
    j=op['offset']/10;ww=op['width']/10
    if hor:x1=x+j;y1=y-d;x2=x1+ww;y2=y+d
    else:x1=x-d;y1=y+j;x2=x+d;y2=y1+ww
    s.rect(x1,y1,x2,y2,white,None)
    if op['kind']=='window':
     s.rect(x1,y1,x2,y2,'#EBF3F4',fix,.6);s.path(x1,y if hor else y1,x2,y if hor else y2) if hor else s.path(x,y1,x,y2)
  # dry side / fixed faces, openings above based on migrated white model
  s.rect(261,267,279,414,'#A49E92',None);s.rect(282,323,340,327,'#938D81',None)
  s.path(472,220,767,220,fix,.8,(4,3));s.path(495,943,686,943,fix,1,(3,3))
  def leaf(x,y,r,aa,bb):
   s.path(x,y,x+r*math.cos(math.radians(aa)),y-r*math.sin(math.radians(aa)),mute,1)
   pen(fix,.65,(2,2));c.arc(s.X(x-r),H-s.Y(y+r),s.X(x+r),H-s.Y(y-r),bb,90)
  leaf(671,0,81.5,90,0);leaf(261,489,72,180,90);leaf(359,517.5,78,270,180);leaf(320,954,70,270,270)
  # fittings
  def rr(a,b,u,v,rd=2):s.rect(a,b,u,v,'#EDEAE3','#B6AFA2',.65,rd)
  rr(621,0,656,94);rr(401,0,615,60);rr(401,60,471,195);rr(596,95,656,235)
  s.rect(498,10,576,49,white,fix,.6,3);s.o(515,29,11);s.o(559,29,11)
  s.rect(412,101,461,184,white,fix,.65,4);s.o(434,114,3)
  rr(407,235,472,315);rr(407,315,472,341);rr(407,341,472,411);s.o(439,375,24)
  s.o(603.5,290,45,'#F2EDE3');rr(570,344,608,381);rr(650,311,684,347)
  rr(722,419,767,559);rr(665,590,767,850,6)
  for j in range(3):s.rect(672,598+j*83,746,674+j*83,white,fix,.6,4)
  rr(442,635,483,801);s.path(475,636,475,801,gray,1.6);s.path(440,815,440,907,mute,.9,(3,2))
  rr(282,336,332,411);s.rect(287,346,326,401,white,fix,.6,5)
  s.rect(282,133,376,221,'#F3F7F8',fix,.65);rr(342,254,393,302,8)
  rr(47,267,257,332);rr(47,344,68,453);rr(74,450,169,505)
  for i in [117,207]:rr(i-21,338,i+21,379,5)
  rr(114.5,517.5,281,577.5);rr(114.5,581,169.5,726);rr(114.5,726,170,785);rr(359,598,419,788)
  rr(359,505.5,470.0,597.5);rr(359,511,380,593);rr(435,511,470,593);s.path(360,506,400,485)
  rr(0,814.5,175,874);rr(0,940.5,200,1130.5,5)
  for j in [945.5,1035.5]:s.rect(4,j+3,42,j+86,white,fix,.6,4)
  rr(0,889,40,929);rr(0,1142,40,1182);rr(260,976,300,1096)
  rr(318,800,418,850);s.rect(336,811,400,839,white,fix,.65,3)
  rr(400,981,459,1019,6);s.path(314,1106,458,1106,fix,.6,(3,2));rr(317,1110,455,1184);s.rect(323,1117,449,1177,white,fix,.65,6)
  rr(656.5,1015,696.5,1135);rr(488,1059,563,1140,5);s.o(596,1101,18)
  if s.big:
   for b in m['beams'][:3]:
    aa,ab=b['a'];ba,bb=b['b'];s.path(aa/10,ab/10,ba/10,bb/10,'#B8A996',.8,(5,4))
 def mark(s,lab,x,y,dx=0,dy=0,ac=teal,sz=None):
  sz=sz or (10.3 if s.big else 8.5);px,py=s.xy(x,y);xx=px+dx;yy=py+dy
  wd=fm.stringWidth(lab,'A',sz)+9
  if dx or dy:
   line(px,py,xx,yy,white,2.2);line(px,py,xx,yy,ac,.86);circ(px,py,3.3,ac,white,.8)
  box(xx-wd/2,yy-sz*.8,wd,sz*1.6,ac,white,.6,2.4);t(xx,yy+sz*.34,lab,sz,white,'A','c')
 def lamp(s,i,x,y,suffix='',dx=0,dy=0,tag=True):
  px,py=s.xy(x,y);big=i in [7,10,13,19,21,22]
  rad=(10 if big else 6) if s.big else (6 if big else 3.5)
  if i==8:
   for ax in (-1,1):
    for ay in (-1,1):circ(px+ax*rad,py+ay*rad,rad*.76,tealt,teal,.95)
  else:
   circ(px,py,rad+1,white);circ(px,py,rad,sand if big else tealt,amber if big else teal,1.3)
   if big:
    for j in (-1,1):line(px-rad*.6,py+j*rad*.6,px+rad*.6,py-j*rad*.6,amber,.9)
   else:circ(px,py,rad*.4,teal)
  if tag:
   q=ix(i)+suffix;sz=10.2 if s.big else 8.6;wd=fm.stringWidth(q,'A',sz)+6;ax=px+dx;ay=py+dy
   box(ax-wd/2,ay-7,wd,14,white,rad=2);t(ax,ay+sz*.34,q,sz,amber if big else teal,'A','c')
 def group(s,i,offs=None):
  if i in pts:
   for j,(x,y) in enumerate(pts[i]):
    suffix=chr(97+j) if len(pts[i])>1 and s.big else ''
    dx,dy=offs[j] if offs else (0,-18 if i in (7,8,10,13,19,21,22) else -15)
    s.lamp(i,x,y,suffix,dx,dy,True)
  elif i in strips:
   for j,(a,b,u,v) in enumerate(strips[i]):
    s.path(a,b,u,v,white,4.7);s.path(a,b,u,v,gold,3.3 if s.big else 2.35)
   a,b,u,v=strips[i][0];dx,dy=offs[0] if offs else (0,-16);s.mark(ix(i),(a+u)/2,(b+v)/2,dx,dy,amber)
 def panel(s,n,dx=0,dy=0):
  s.mark('S'+ix(n),*sw[n],dx,dy,blue)
 def dimx(s,x,u,y,tx=None):
  dim(s.X(x),s.Y(y),s.X(u),s.Y(y),tx or num(round(u-x,2)))
 def dimy(s,x,y,v,tx=None):
  dim(s.X(x),s.Y(y),s.X(x),s.Y(v),tx or num(round(v-y,2)),'v')
 def lpath(s,pts,ac=teal,w=1.3,d=(4,3)):
  for a,b in zip(pts,pts[1:]):s.path(*a,*b,ac,w,d)
def whole():
 return Map((-38,-97,813,1284),(40,112,481,673))
def floorplan(mode):
 a=whole()
 if mode in (1,2):
  offs={1:[(18,0),(18,0),(-18,0)],3:[(14,0),(-14,0)],4:[(-15,0),(-15,0)],5:[(-16,0),(-16,0)],7:[(18,0)],8:[(0,-17)],10:[(0,-16)],11:[(15,0),(15,0)],12:[(-17,0)]*3,13:[(0,-16)],15:[(0,14),(-16,0),(13,0)],16:[(0,-13)],18:[(-15,0),(-15,0)],19:[(-18,0)],20:[(0,-13)]*4,21:[(15,0)],22:[(-19,0)],24:[(0,-14),(0,13)],26:[(-16,0),(-16,0)],2:[(-17,0)],6:[(0,-13)],9:[(-21,0)],14:[(0,14)],17:[(-22,0)],23:[(33,11)],25:[(19,0)],28:[(29,-13)],29:[(-18,0)]}
  for i in strips:a.group(i,offs[i])
  for i in pts:a.group(i,offs[i])
 elif mode==3:
  a.lpath([(722,9),(712,286),(654,434),(553,463),(339,462),(326,565),(258,747),(254,918),(221,970)],teal,1.25)
  for i,delta in enumerate([(24,0),(19,12),(24,0),(24,13),(24,0),(0,18),(-26,-7),(-24,11),(18,-14),(-15,-16),(-24,0),(19,-16),(21,-12)],1):a.panel(i,*delta)
  for n,delta in enumerate([(-22,-8),(-24,-4),(-19,-13)],1):a.mark('F'+ix(n),*wirefree[n],*delta,pur)
  for lab,(x,y) in aux.items():a.mark(lab,x,y,-17,12,amber)
  for x,y,label in [(690,95,'玄关'),(539,107,'厨房'),(599,319,'餐桌'),(609,641,'客厅'),(156,364,'电竞房'),(249,674,'衣帽间'),(129,1057,'主卧'),(377,1099,'主卫'),(589,1041,'阳台'),(327,211,'次卫'),(421,568,'库')]:a.word(x,y,label,9)

 elif mode==4:
  for dic,ac,ofs in [(sensors,blue,[(19,-20),(20,5),(-18,-9),(14,-13),(26,6),(24,-3),(19,5),(-18,-11),(-20,-11)]),(motors,pur,[(-23,-10),(-25,-4),(18,17),(20,-18),(14,16)]),(leaks,teal,[(-21,7),(22,0),(24,0),(-20,-5),(-18,-13)])]:
   for (k,pt),off in zip(dic.items(),ofs):a.mark(k,*pt,*off,ac)
  a.mark('G',446,105,23,-6,amber);a.mark('HUB',451,550,31,9,ink);a.mark('J3',388,718,23,0,amber)
 elif mode==5:
  for lab,path,co in [('L1',[(616,33),(571,33),(571,165),(474,208)],amber),('L2',[(616,33),(684,33),(684,250),(597,250),(597,412),(431,412),(597,412),(597,720),(702,720),(702,880),(588,880),(588,1052)],teal),('L3',[(616,33),(551,33),(551,223),(393,223),(393,447),(232,447),(155,390)],blue),('L4',[(616,33),(657,33),(657,228),(540,228),(540,475),(321,475),(321,718),(388,718),(388,902),(239,902),(239,1035),(100,1035)],pur)]:
   a.lpath(path,co,1.8,());a.mark(lab,*path[-1],0,-13,co)
  a.mark('DB',616,33,-7,-23,ink);a.mark('J3',388,718,25,0,pur);a.mark('C',0,1100.5,-15,10,amber)
  a.lpath([(393,447),(390,550)],blue);a.lpath([(393,223),(330,176)],blue);a.lpath([(388,902),(404,930),(380,1068)],pur);a.lpath([(571,33),(708,65)],amber)
 a.end();line(522,114,522,785,rule)
