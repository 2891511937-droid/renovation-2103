"""在本地运行，需安装 pymupdf。2026-12-28 版固定页码，输入图册改版后先更新映射并重新核图。"""
import pymupdf as f,glob,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[2])
O=Path('查阅'); pdf=f.open()
src=[f.open(glob.glob('图纸/'+a+'*.pdf')[0]) for a in ['全屋','2103','万科']]
base=[12,107,145]
assert [len(x) for x in src]==[95,38,9]
F=f.Font('china-s')
def col(s):return tuple(int(s[i:i+2],16)/255 for i in (0,2,4))
ink='183044';teal='006960';mut='506879';light='E7F4F0';amber='A74819';sand='FFF0DF';grey='F1F5F7';line='CEDBDF';blue='215F89';white='FFFFFF'
links=[];titles=[]
def rect(x,y,w,h,c=grey,stroke=None):
 p.draw_rect(f.Rect(x,y,x+w,y+h),color=col(stroke) if stroke else None,fill=col(c),width=.85)
def ln(x,y,x2,y2,c=line,w=1,dash=None):p.draw_line((x,y),(x2,y2),color=col(c),width=w,dashes=dash)
def text(x,y,s,size=15,c=ink,b=0,align='l',limit=None):
 s=str(s);wi=F.text_length(s,fontsize=size)
 if limit and wi>limit+1: print("OVER",p.number+1,s,round(wi-limit))
 if align=='c':x-=wi/2
 if align=='r':x-=wi
 if x+wi>p.rect.width or x<0:print('out',s)
 p.insert_text((x,y),s,fontname='ownerzh',fontsize=size,color=col(c),fill=col(c),render_mode=2 if b else 0,border_width=.025 if b else 0)
def link(x,y,w,h,target):links.append((p.number,f.Rect(x,y,x+w,y+h),target))
def button(x,y,w,label,target,c=teal,bg=light,h=32):
 rect(x,y,w,h,bg);text(x+w/2,y+h*.66,label,14,c,1,'c',w-5);link(x,y,w,h,target)
def init(title,tag,sub):
 global p
 titles.append(title);p=pdf.new_page(width=1120,height=790);p.insert_font(fontname='ownerzh',fontbuffer=F.buffer)
 rect(0,0,1120,6,teal);text(40,37,'2103    /    万科金色梦想      +      '+tag,14,teal,1)
 text(1080,37,'业主查阅版     /     2026.12.28',13,mut,0,'r')
 text(40,88,title,31,ink,1);text(40,120,sub,15,mut);ln(40,139,1080,139)
 ln(40,731,1080,731);text(40,765,'合册    %02d   /   154'%len(titles),14,mut,1)
 for i,(s,num) in enumerate([('首页',1),('按房间',2),('灯控变化',4),('待核事项',8),('三维图',9)]):button(555+i*106,742,99,s,num,teal,grey,31)
def tbl(header,rows,widths,hh=39,top=160,fs=15,orange=()):
 for i,row in enumerate([header]+rows):
  y=top+i*hh;rect(40,y,1040,hh,ink if i==0 else (sand if i in orange else (grey if i%2 else white)))
  x=40
  for j,(a,w) in enumerate(zip(row,widths)):
   if type(a)==tuple:
    a,dest=a;link(x,y,w,hh,dest);c=teal;ln(x+12,y+hh*.69+3,x+12+F.text_length(a,fontsize=fs),y+hh*.69+3,teal,.7)
   else:c=white if not i else (amber if i in orange else (ink if j==0 else mut))
   text(x+12,y+hh*.5+fs*.35,a,fs,c,int(not i or j==0),limit=w-20);x+=w
def hint(s,y=682):
 rect(40,y,1040,36,sand);text(55,y+24,s,14,amber,1,limit=1010)
def photo(x,y,w,h,name):p.insert_image(f.Rect(x,y,x+w,y+h),filename=glob.glob(name)[0],keep_proportion=True)
init('全屋装修图册','查图首页','点右侧图名，或从第 2 页选房间。每张原图底部都能返回目录。')
photo(40,157,592,380,'2103-全屋*png')
for i,(label,pg,detail) in enumerate([('按房间查图',2,'水电、照明和三维图放在同一行'),('水电总平面',13,'第 13 页点位   /   第 14 页走线走水'),('最近改了哪些灯和开关',4,'先读第 4–7 页，再对照原照明图'),('灯位与开关总图',109,'第 109 页灯位   /   第 110 页开关'),('现场还要确认什么',8,'主卫排水暂停，洗烘与厨下需复尺')]):
 y=158+i*77;rect(655,y,425,69,light if i==0 else (sand if i==2 else grey));text(673,y+27,label,19,ink,1);text(673,y+53,detail,14,mut);text(1060,y+31,str(pg).zfill(2)+'  >',17,teal,1,'r');link(655,y,425,69,pg)
text(40,564,'版本怎么读',18,ink,1)
for i,(name,desc,to) in enumerate([('三维 V3','09–12   空间预览',9),('水电 V7','13–107   含厨下 P01-V4',13),('照明 V4','108–145   变更另标',108),('设计原图','146–154   仅供追溯',146)]):
 x=40+i*263;rect(x,582,251,75,grey);text(x+14,611,name,17,teal,1);text(x+14,638,desc,14,mut);link(x,582,251,75,to)
hint('本册用于查阅。近期灯控变更尚未写入旧图和三维试灯，橙色提示标出差异。原图内页码沿用各自分册编号。')
init('按房间查图','分区目录','点击绿色页码跳转。表中都是本合册的页码，原图下方同时标出分册页码。')
rows=[
('玄关','展示灯与充电，四键开关',4,6,9),
('厨房 · 岛台和烟灶','岛台轨道、烟机、切配灯',5,7,10),
('厨房 · 水槽和净水','普通下水、洗碗机、软水与大白瓶',12,7,10),
('餐厅 · 洗烘与冰箱','洗烘朝次卫，餐厅侧封背',27,11,10),
('次卫','外盆、扫地机、湿区',30,12,10),
('电竞房','双人桌、双网线、55 英寸移动电视',35,13,12),
('衣帽间','梳妆台与电动帘',42,14,9),
('主卧','床头、投影、蜂巢帘',47,16,12),
('主卫','外盆、电位和智能马桶，排水另查',61,17,12),
('800 库','光猫、网关、毛刷口和常电',64,15,11),
('沙发墙 · 茶吧','RO 进排水、管线机、餐桌灯',67,8,11),
('客厅 · 电视墙','75 英寸移动电视，库外插座',75,9,11),
('阳台','地台、双帘与三处插座',79,10,11)]
tbl(['空间','主要内容','水电','照明','三维'],[[r,t,('第 %d 页'%(12+w),12+w),('第 %d 页'%(107+l),107+l),('第 %d 页'%m,m)] for r,t,w,l,m in rows],[221,411,135,135,138],34,153,15)
for i,(s,n) in enumerate([('厨下串联   28',28),('主卫排水   97',97),('智能场景   07',7),('主卫湿区   125',125),('原始平面   150',150)]):button(40+210*i,652,200,s,n)
text(40,713,'水电原图中厨房普通下水为主案。合册 104–107 页垃圾处理器仅备选。',14,mut)
init('水从哪里来，电从哪里走','水电要点   /   V7','供水按设备处理顺序看，排水按去向看。长度为图上估算，最终以机型要求及现场复尺为准。')
for i,(s,t) in enumerate([('入户总阀','厨房水槽侧'),('大白瓶','⑤ 进   ⑥ 出'),('软水机','⑦ 进   ⑧ 出'),('软水主管','向各处并联分水')]):
 x=40+i*268;rect(x,164,236,78,light);text(x+118,195,s,21,teal,1,'c');text(x+118,223,t,15,mut,0,'c')
 if i<3:text(x+252,210,'>',22,teal,1,'c')
tbl(['位置','目前的连接方式','查图'],[
['厨房用水','软水供洗涤、洗碗机独立角阀和热水器。未软化做饭水支路仅备选。',('厨下串联',28)],
['厨房排水','水槽与洗碗机走普通下水。软水再生、盐箱溢流分别排至受水口。',('柜内接管',29)],
['洗烘中柜','S 一进二出双控，分供洗衣机和茶吧。洗衣机下水 M、RO 浓水下水 L 分开。',('中柜详图',39)],
['茶吧饮水','S 至 W 走地约 4.24 m，柜下 RO 供洞洞板管线机。浓水回 L 约 4.54 m，套管 25 mm。',('茶吧详图',79)],
['电源与网络','配电箱在厨房与玄关短墙。光纤入 800 库，双六类线经毛刷口通电竞桌。',('网络层板',76)],
['客厅和阳台','电视墙两插及库外一插均高 350 mm。阳台三插距地台 350 mm，距客厅 470 mm。',('阳台详图',91)],
['主卫','马桶移位 1520 mm 的旧估算已撤回。外盆排水、支管和公共管渗漏仍待现场复核。',('复测表',103)]],[155,752,133],47,264,15,(7,))
button(40,655,245,'全屋点位总图',13);button(299,655,245,'全屋走线走水',14);button(558,655,245,'分区原目录',15);button(817,655,263,'洗烘实际朝向',10)
text(40,715,'阅读提示    水电分图有厘米和毫米两种单位。点位高度以各图完成面及中心、底边或上沿说明为准。',14,mut)
init('灯和开关，哪些地方有变化','灯控变更对照   /   01','左列为照明 V4 原图，右列为最近记录。已提出的取消项不再沿用旧动作，待定项先保留选择。')
tbl(['位置','V4 原图','最新变更记录','尚待确定'],[
['厨房 S02','03、04、05 分别控制','拟改成 30 / 03+04 / 05+31，切配灯 06 保留 K','岛台上、下灯是否同开'],
['餐桌 07','S03 第一键控制','增加 S04 第四键作副控，原 10、11、12 不变','入口位置及副控验样'],
['过渡 08','S03 第二键','取消四头灯，第二键留空。环槽 28 仍用第三键','夜间试灯'],
['阳台 S05','客厅沙发端','改至阳台左墙，双键仍控顶灯 13 和踏步灯 14','新位置实墙及帘堆'],
['洗烘 15c','与 15a、15b 同组','取消 15c，保留过道两灯与盆上 16','机门与检修面试灯'],
['次卫干区 17','S07 第二键及 A3 感应','取消灯带、D17 和 A3 点灯动作，不改控其他灯','A3 留用或取消'],
['两卫淋浴','18a、26b 为淋浴灯','取消两盏淋浴灯，各区沿用一台浴霸方案','厕位 18b、26a 拟保留'],
['800 库 S13','原左侧固定板','移到洞洞板一侧，仍控 21。网络设备保持常电','具体板面及高度'],
['主卫外盆','原有 24、25','隔墙新增 32 预留线，暂不接电。浴缸 27 仍为空管','是否装灯及怎样控制'],
['衣帽间 J3','四个灯组','维持 20、22、24、29。床下 23 另控，32 不占通道','设备、输入与反馈验样']],[144,222,445,229],43,158,15)
button(40,650,246,'水槽吊灯位置',5);button(302,650,246,'开关和站位',6);button(564,650,246,'十二场景',7);button(826,650,254,'V4 原灯位',109)
text(40,713,'30 为拟增水槽吊灯，31 为岛台下装饰灯。V4 的数量、费用、回路表和试灯效果均为改动前资料。',14,mut)
def dot(x,y,r=5,c=teal):
 p.draw_circle((x,y),r,color=col(c),fill=col(white),width=2)
 ln(x-r+1,y,x+r-1,y,c);ln(x,y-r+1,x,y+r-1,c)
def dash(x,y,x2,y2,c=mut):ln(x,y,x2,y2,c,.9,'[4 3]')
def title(x,y,s):text(x,y,s,18,teal,1)
init('水槽吊灯应对准哪里','灯控变更对照   /   02     +     单位 mm','30 暂按两盏筒灯的中点试排。它与盆中心有偏差，灯罩、龙头、人体活动范围尚未核定。')
rect(40,158,398,485,grey);title(58,190,'俯视   /   上北下南')
x=lambda X:80+(X-4010)*.26
y=lambda Y:228+(Y-600)*.26
rect(x(4010),y(600),182,351,'F0E4D3','AE967C')
rect(x(4120),y(1010),127.4,215.8,'D8E8EF',blue)
text(171,218,'台面深 700',13,mut,0,'c');text(67,401,'墙',14,mut,0,'c');text(171,604,'柜段长 1350',14,mut,0,'c')
dash(x(4560),y(750),x(4560),y(1550))
for yy,s,c in [(750,'04a    Y750',teal),(1150,'30    Y1150',amber),(1550,'04b    Y1550',teal)]:
 dot(x(4560),y(yy),7,c);ln(x(4560)+8,y(yy),285,y(yy),c);text(295,y(yy)+5,s,15,c,1)
dot(x(4365),y(1425),6,blue);text(128,411,'盆中心',14,blue);text(174,511,'830 × 490',14,blue,0,'c')
for yy in [950,1350]:text(320,y(yy),'间距 400',13,mut)
text(294,568,'操作侧',15,mut)
title(470,188,'面向西墙   /   左侧接墙，右侧接转角')
front=lambda Y:505+(1950-Y)*.39
ln(505,263,1031.5,263,ink,2)
for Y,label,c in [(1550,'04b',teal),(1150,'30',amber),(750,'04a',teal)]:
 X=front(Y);dot(X,263,6,c);text(X,248,label,15,c,1,'c')
for Y in [1350,950]:text(front(Y),224,'400',14,mut,0,'c')
dash(front(1150),270,front(1150),364,amber)
rect(505,364,526.5,59,'F0E4D3');rect(front(1840),364,830*.39,20,'D8E8EF',blue)
dash(front(1425),305,front(1425),364,blue);ln(front(1425),318,front(1150),318,mut)
text(front(1425)-10,316,'盆轴',14,blue,0,'r');text(front(1287.5),308,'275',14,mut,0,'c')
text(508,411,'110',13);text(711,411,'盆宽 830',14,blue,1,'c');text(943,411,'410',14,ink,0,'c')
text(505,445,'南端    Y1950',13,mut);text(1031,445,'北端    Y600',13,mut,0,'r')
title(470,484,'从南端侧看   /   沿台面进深核对')
rect(503,578,350,35,'F0E4D3');rect(558,578,245,12,'D8E8EF',blue);dash(680.5,524,680.5,578,blue);dash(778,524,778,578,amber)
text(680,519,'盆轴',14,blue,1,'c');text(778,519,'吊点',14,amber,1,'c');ln(681,550,778,550);text(729,544,'195',14,mut,0,'c')
text(509,607,'110',13);text(680,607,'490',13,blue,1,'c');text(828,607,'100',13,ink,0,'c')
text(881,538,'操作侧',15,mut,1);text(881,564,'台面高 900',14,mut);text(881,588,'灯下缘待选',14,mut)
text(470,637,'仅核对水平投影，竖向不按比例。',13,mut)
hint('按水电 V7 第 24 页推算盆轴 X4365，吊点 X4560，差 195。三维 V3 简化居中为 X4360，差 200。以实物模板复尺。',655)
button(40,698,190,'看原台面俯视图',36,teal,light,26);text(247,717,'未确认灯罩直径、下缘、吊柜与龙头操作空间前，不作为开孔依据。',14,amber)
init('开关站位与按键分配','灯控变更对照   /   03     +     单位 mm','餐桌灯 07 与圆桌共用中心 (6035, 2900)。保留原灯位，只调整控制方式。')
rect(40,160,490,443,grey);title(58,192,'厨餐区平面   /   只标相关点位')
X=lambda x:77+(x-4010)*.112
Y=lambda y:242+(y-1800)*.112
ln(77,236,77,543,ink,3);ln(487,236,487,543,ink,3)
dash(77,Y(2200),487,Y(2200));rect(X(5960),226,67.2,Y(2350)-226,'E9DCC9')
text(X(6260),255,'岛台',13,mut,0,'c')
tx,ty=X(6035),Y(2900)
p.draw_circle((tx,ty),50.4,color=col('B19778'),fill=col('F3EADC'));dot(tx,ty,7,amber);ln(tx-7,ty,185,ty,amber)
text(99,ty-9,'07 餐吊',15,amber,1);text(99,ty+22,'圆桌直径 900',13,mut)
for xx,yy,key in [(4720,2075,'S02'),(7670,2500,'S03'),(4310,4110,'S04')]:
 u,v=X(xx),Y(yy);rect(u-7,v-7,14,14,teal)
text(94,245,'S02   厨房入口',14,teal,1);text(475,309,'S03   餐厅东墙',14,teal,1,'r')
text(125,506,'S04   洗烘柜南端',14,teal,1)
dash(479,Y(2500),tx+7,ty,teal);dash(X(4310)+7,Y(4110),tx,ty+8,teal)
text(280,557,'客厅方向',14,mut,0,'c');text(57,588,'虚线表示两处操作关系。S03 距厨房南分界 300。',14,mut)
title(552,190,'原键序与拟调整键序')
for i,(s,a,b) in enumerate([('S02    厨房三键','原    03 通道  /  04 水槽  /  05 岛台','拟    30 吊灯  /  03 + 04  /  05 + 31（同键待定）'),('S03    餐厅四键','原    07 餐吊  /  08 过渡  /  28 环槽  /  10 主灯副控','拟    07 餐吊  /  留空  /  28 环槽  /  10 主灯副控'),('S04    客厅三键拟改四键','原    10 主灯  /  11 电视侧  /  12 沙发侧','拟    原三键不变，增加第 4 键作为 07 的智能副控')]):
 yy=213+i*112;rect(553,yy,527,99,grey);text(568,yy+25,s,16,ink,1);text(568,yy+54,a,15,mut);text(568,yy+80,b,15,teal,1)
text(554,565,'S03 位于餐厅一侧。若要在厨房内部操作，仍需另定位置。',15,ink)
text(554,590,'第四键需实测断外网、停网关和状态同步。',15,mut)
rect(40,622,1040,88,light)
text(56,649,'阳台 S05',16,teal,1);text(188,649,'拟移至左墙，地台上 1300，折合客厅上 1420。纵向距地台前沿 205，与 E19B 插座相差 510。',15,ink)
text(56,687,'800 库 S13',16,teal,1);text(188,687,'拟移至洞洞板一侧的固定板，仍控制库灯 21。原高度 1150 只用于查旧位，新位置与高度待定。',15,ink)
init('十二个智能场景','灯控变更对照   /   04','这里列出拟执行的效果。原图在合册第 136 页，三维试灯仍执行旧版，实机联动尚未验收。')
sc=[
('01   迎光','天暗开门，检测到人','先开入户 01，再开展示 02。仅自动亮灯可在无人 90 秒后关闭。'),
('02   回家','玄关左上单击','开 01 和客厅 10。观影中或状态未知只开 01，尊重手动设置。'),
('03   备餐','米家或厨房按键','开通道 03、水槽 04、切配 06。水槽吊灯 30、岛台 05 和 31 按需。'),
('04   就餐','米家或餐区按键','开餐吊 07，环槽 28 按需，厨房保持原状态。'),
('05   客厅观影','沙发键或米家','关 10、11、12，开 28。按需合内帘，外百叶与电视供电不动。'),
('06   游戏','米家或桌边选配键','先手动开桌灯，再关顶灯 19。主机和电视插座不断电。'),
('07   库内检修','库门门磁或 S13','开门亮 21，关门后 10 秒关。检修时暂停自动关灯。'),
('08   深夜进房','衣帽间感应，走到盆前','A7 或 A8 触发 29，A6 到盆前才亮 25，分别续时 90 秒。A3 不点灯。'),
('09   卧室投影','床边键或米家','亮床下 23、关 22，无人用盆再关 24。按需合帘，投影不断电。'),
('10   晚安','床边键或床头面板','仅关 22 和 23，暂停床侧感应 60 秒。'),
('11   主卧起夜','离床，到达外盆','先亮 23，再由 A6 触发 25，各自续时 90 秒。进内卫手动开灯。'),
('12   离家','最后一人长按玄关右上','01 延时 30 秒关。18、26 只提醒，插座不断电。31 暂随 05，30 待定。')]
tbl(['场景','触发','最新动作与限制'],sc,[173,245,622],38,154,15)
hint('已从新动作中移除过渡灯 08 和柜下灯 17。场景编号 08 继续保留。两卫浴霸按原厂控制，洗浴不设无人延时关闭。',664)
init('还需要核对的事','分开处理   /   屋主选择与现场复尺','先看影响使用的选择。下半页由现场和设备资料回答，无需现在做决定。')
title(40,180,'屋主选择    /    暂按右侧方案查阅')
tbl(['位置','需要决定什么','暂时怎样读图'],[
('厨房','岛台下灯带是否要独立开关？','先按与顶灯同开比较。30 是否随备餐开、离家关分开确认。'),
('餐吊双控','餐厅东墙能否当厨房端？','先用原 S03。S04 增加第四键作为副控，尚未选型。'),
('次卫与主卫','两处厕位灯是否保留？A3 还留吗？','暂留 18b、26a。A3 不另配灯，主卫隔墙 32 只留线。'),
('柜体和材料','库内洞洞板哪侧固定？木色如何选？','库内开关未定坐标。木地板通铺、胡桃木柜已定，色号与湿区待选。')],[150,332,558],39,196,14)
title(40,433,'复尺和验样    /    先解决主卫排水，再确定开孔与封板')
tbl(['核对项','需要拿到的证据','查图'],[
('主卫排水暂停','试排需 88.5 mm，假定空间 80 mm，尚差 8.5 mm。复测支管、坑距和管根渗漏。',('复测表',103)),
('洗烘和冰箱','洗烘净深 650，资料要求 651。冰箱开口 800 对机宽 795，核散热、开门和抽出。',('柜体图',39)),
('厨下与茶吧','核台中盆模板、洗碗机开门、换芯和加盐空间、RO 软化水适配及浓水总长与背压。',('厨下图',28)),
('夜间照明','试餐客过渡区、洗烘机门、检修面、次卫第一步。核断网操作、浴霸型号与配光。',('试灯页',138)),
('空间和设备','核移动电视后轮、隐藏门、投影光路、次卫便器与基站。近景只核空间关系。',('三维图',9))],[175,743,122],39,450,15,(1,))
init('全屋平面与三维预览','空间核对   /   V3','模型已包含家具、设备和部分管线。点位和尺寸查对应专业图，画面不用于测量。')
photo(40,156,856,555,'2103-全屋*png')
for i,(s,dest) in enumerate([('厨房与餐厅',10),('客厅与阳台',11),('卧室与电竞房',12),('原设计平面',150),('水电总图',13),('照明总图',109)]):button(915,180+i*67,161,s,dest,teal,light,47)
text(918,620,'已定材料方向',16,ink,1)
text(918,654,'木地板通铺',15,mut);text(918,682,'胡桃木色定制柜',15,mut)
for name,ids in [('厨房、餐厅与洗烘',[10,12,1,2]),('客厅、茶吧与阳台',[4,5,3,11]),('卧室、电竞房与主卫',[9,6,7,8])]:
 init(name,'三维近景   /   V3','模型反映空间朝向。灯具、柜内细节和颜色仍为预览，灯控变更见第 4 页。')
 for i,id in enumerate(ids):
  x=40+(i%2)*526;y=151+(i//2)*287
  rect(x,y,514,274,grey);file=glob.glob('分区近看/%02d*'%id)[0];photo(x+5,y+6,289,261,file)
  label=Path(file).stem[3:]
  text(x+303,y+49,label,17,ink,1)
  s,t,dest=[('餐厅侧胡桃木封背','洗烘机门在另一面',39),('洗烘朝次卫外盆','机身与软管需复尺',39),('固定柜板向客厅留插座','库内网络独立常电',76),('75 英寸移动电视','隐藏门向内开',87),('柜下 RO 供管线机','浓水排回中柜',79),('保留双显示器','H560 出线不遮挡',47),('55 英寸移动电视','窗帘右上留线，无帘盒',51),('浴缸轮廓仅占位','排水及漏点待复核',97),('床下灯带与投影','床尾留白墙',59),('烟灶和转角台面','水槽吊点看第 5 页',21),('无门，地台抬高 120','内帘与外百叶分开',91),('圆桌与餐吊同心','灯控看第 6 页',6)][id-1]
  text(x+303,y+97,s,15,mut);text(x+303,y+127,t,15,mut);button(x+303,y+190,181,'对应图纸    '+str(dest)+'  >',dest)
assert len(pdf)==12
toc=[[1,'01   查图与变更对照',1]]+[[2,t,i+1] for i,t in enumerate(titles[:8])]+[[1,'02   三维 V3',9]]+[[2,t,i+9] for i,t in enumerate(titles[8:])]
for k,d in enumerate(src):
 off=base[k];pdf.insert_pdf(d)
 toc.append([1,['03   全屋水电 V7','04   智能照明 V4 原图','05   原设计资料'][k],off+1])
 if k<2:toc.extend([v+1,l,n+off] for v,l,n in d.get_toc())
 else:toc.extend([2,s,off+1+i] for i,s in enumerate(['原始结构','原始开关插座','原始天花','原始灯具','设计平面','原插座方案','原灯具方案','拆除墙体','新建墙体']))
 for i in range(1,len(d)+1):
  p=pdf[off+i-1];w,h=p.rect.width,p.rect.height;bar=w*.033
  for key in ['MediaBox','CropBox']:pdf.xref_set_key(p.xref,key,'[0 -%.4f %.4f %.4f]'%(bar,w,h))
  p=pdf.reload_page(p);p.insert_font(fontname='ownerzh',fontbuffer=F.buffer)
  dest=2;msg='按房间查图';warn=False
  if k==0:
   if i==1:msg='电竞房无帘盒，按分册第 41 页留线。主卫排水待测。';dest=53;warn=True
   if i==2:msg='走向为协调示意，管线和负荷待核。';dest=3
   if i in range(27,30) or i in range(68,72):msg='洗烘门朝次卫，餐厅侧封背。原立面方向以三维页为准。';dest=10;warn=True
   if i in range(16,27):msg='吊灯另见合册第 5 页。厨下开孔须按设备模板复尺。';dest=5
   if 61<=i<=63 or 85<=i<=91:msg='主卫排水暂停。旧移位估算已撤回，先复尺查漏。';dest=8;warn=True
   if i>=92:msg='仅作备选，未采用。普通下水主案点此查看。';dest=24;warn=True
   if 79<=i<=84:msg='S05 改至阳台左墙，定位待核。';dest=6
  elif k==1:
   dest=7 if i==29 else (5 if i==7 else (6 if i in (8,10,22,33,37) else 4));warn=True
   msg={7:'厨房三键重组，水槽吊灯与岛台下灯待确认。',8:'取消过渡灯 08，餐吊拟双控。',10:'S05 拟移至左墙。',11:'取消洗烘 15c 和柜下 17，A3 不另配灯。',12:'取消 18a，18b 拟保留。',15:'S13 移至洞洞板侧，固定面待定。',17:'隔墙 32 只留线，不接入 J3。',18:'取消 26b，26a 拟保留。',29:'场景 08 保留，灯组 08 和 17 取消。点此查最新动作。',37:'回家改开 01 和 10，餐吊双控待验样。'}.get(i,'保留改动前原图。按键、灯组与数量请先核对变更页。')
  else:msg='历史参考，点此回到房间目录。';warn=True
  rect(0,h,w,bar,sand if warn else light)
  c=amber if warn else teal
  text(w*.019,h+bar*.64,['水电 V7','照明 V4','设计原图'][k]+'    /    '+str(i),w*.012,c,1)
  text(w*.171,h+bar*.64,msg+'   >',w*.0118,c,0,limit=w*.58);link(w*.155,h,w*.59,bar,dest)
  text(w*.78,h+bar*.64,'房间目录',w*.012,teal,1);link(w*.755,h,w*.10,bar,2)
  text(w*.98,h+bar*.64,'合册   %03d / 154'%(off+i),w*.0118,ink,1,'r')
for idx,r,target in links:pdf[idx].insert_link(dict(kind=1,**{'from':r},page=target-1,to=f.Point(0,0)))
pdf.set_toc(toc,collapse=1);pdf.set_metadata({'title':'万科金色梦想 2103 ｜ 全屋装修查阅册','subject':'水电 V7、照明 V4、三维 V3 与变更对照'})
out=O/'2103-全屋装修查阅册.pdf'
pdf.save(str(out),garbage=3,deflate=True);pdf.close();pdf=f.open(out)
print('pages',len(pdf),'toc',len(pdf.get_toc()),'widgets',sum(len(list(pp.widgets())) for pp in pdf),'links',sum(len(pp.get_links()) for pp in pdf))
for i,name in [(2,'按房间查图'),(4,'灯控变更对照')]:
 pdf[i-1].get_pixmap(matrix=f.Matrix(1.2,1.2)).save(str(O/(name+'.png')))
assert len(pdf)==154 and sum(len(list(page.widgets())) for page in pdf)==23
assert all(0<=l['page']<154 for page in pdf for l in page.get_links() if l['kind']==1)
for k,d in enumerate(src):
 for i,o in enumerate(d):
  q=pdf[i+base[k]]
  ol=o.get_links();ql=q.get_links()
  assert len(ql)==len(ol)+2,(i,len(ql),len(ol))
  for a,b in zip(ol,ql):
   if a['kind']==1:assert b['page']==a['page']+base[k],(k,i,a,b)
   else:assert a['uri']==b['uri']
  m=f.Matrix(.32,.32)
  pix=o.get_pixmap(matrix=m);new=q.get_pixmap(matrix=m,clip=o.rect);assert pix.samples[:-pix.stride]==new.samples[:-new.stride],(k,i)
print(out.stat().st_size)
