"""Dimensioned plans, elevations, and controls for the V6 drawing set."""
from draw import AMBER, BLUE, BY_ID, FONT, INK, PALE, RULE, TEAL, TEXT, light

# Local origins recover the existing V4 dimension bases. X and Y increase east and south.
DATUM = {
    7: ((4010,0),'水槽侧墙与厨房北墙的完成面交点'),
    8: ((4400,2200),'客餐厅西侧完成面与厨房南分界交点'),
    9: ((4400,2200),'沿用餐厅局部原点，见第 8 页'),
    10: ((4830,9545),'阳台左侧完成面与地台前沿交点'),
    11: ((2820,2350),'原干区西墙完成面和北边界交点'),
    12: ((2820,1330),'次卫湿区西北内角'),
    15: ((3590,5055),'800 库入口处西边线与门槛基准交点'),
    17: ((3060,8000),'主卫外盆北墙完成面西端'),
    18: ((3130,9545),'主卫湿区西北侧原放线基准'),
}

# Dimensions use coordinates directly from the lighting data or from known finish lines.
# Each entry defines a dimension chain and the relevant feature on the perpendicular axis.
CHAINS = {
    7: ((0,(4010,'04a','03a','05a')), (4560,(0,'04a','30','04b'))),
    8: ((2900,(4400,'07',7670)), (6035,(2200,'07'))),
    9: ((6630,('11a','10','12b')), (7495,('12a','12b','12c'))),
    10: ((10527.5,(4830,'13',6965)), (4830,(9545,'S05','13'))),
    11: ((3735,(2820,'16','15a')), (3640,(2350,'15a','15b'))),
    12: ((1760,(2820,'BH02','18b')), (3290,(1330,'BH02','18b'))),
    15: ((5500,(3590,'21')), (4040,(5055,'21'))),
    17: ((8340,(3060,'24a')), (3680,('32','24a','24b'))),
    18: ((9990,(3130,'26a')), (3800,(9545,'26a','BH01'))),
}

LANDMARKS = {
    7: [(5100,500,'烟灶台'),(4250,1300,'水槽'),(6410,1650,'岛台')],
    8: [(6025,3280,'圆桌'),(7440,4620,'茶吧台'),(4520,2760,'冰箱')],
    9: [(4670,7010,'移动电视'),(7170,7160,'沙发')],
    10: [(5897,9270,'客厅帘盒'),(5980,11380,'外窗百叶'),(6770,11050,'斗柜预排')],
    11: [(3030,3840,'台盆'),(4500,3770,'洗烘柜'),(3570,4200,'通道')],
    12: [(3450,1650,'淋浴'),(3290,2875,'厕位')],
    15: [(4490,5660,'设备层板')],
    17: [(3690,8230,'外盆')],
    18: [(4210,9950,'厕位'),(4220,10700,'淋浴'),(3690,11500,'浴缸')],
}


def dim(book, a, b, level, label, vertical=False):
    """Extension lines, ticks, and a white-backed dimension, in sheet coordinates."""
    ax, ay = a
    bx, by = b
    if vertical:
        for x,y in (a,b):
            book.line((level-4,y),(x,y),'8FA8AF',.62)
            book.line((level-3,y+3),(level+3,y-3),TEAL,.85)
        book.line((level,ay),(level,by),TEAL,.75)
        # Rotate only the dimension text. Extension lines stay horizontal.
        mid=(ay+by)/2
        size=11
        width=FONT.text_length(label,fontsize=size)
        book.box(level-17,mid-width/2-2,13,width+4,'FFFFFF')
        book.p.insert_text((level-6,mid+width/2),label,fontname='cn',fontsize=size,
                           rotate=90,color=(0,.39,.35))
    else:
        for x,y in (a,b):
            book.line((x,level+4),(x,y),'8FA8AF',.62)
            book.line((x-3,level+3),(x+3,level-3),TEAL,.85)
        book.line((ax,level),(bx,level),TEAL,.75)
        mid=(ax+bx)/2
        width=FONT.text_length(label,fontsize=11)
        book.box(mid-width/2-3,level-14,width+6,12,'FFFFFF')
        book.t(mid,level-4,label,11,TEAL,'center')


def coordinate(value, axis):
    return BY_ID[value][axis] if isinstance(value,str) else value


def chain(book, point, feature, marks, level, axis):
    values=[coordinate(value,axis) for value in marks]
    for first,last in zip(values,values[1:]):
        a,b=((first,feature),(last,feature)) if axis=='x' else ((feature,first),(feature,last))
        dim(book,point(a),point(b),level,f'{abs(last-first):g}',axis=='y')


def plan_detail(book,n,bounds,records):
    point=book.plan(bounds,(101,181,588,489),records,furniture=True,zoom=True,
                    draft=True,landmarks=LANDMARKS.get(n,()))
    origin,_=DATUM[n]
    xp,yp=point(origin)
    book.circle((xp,yp),4,TEAL)
    book.t(xp-8,yp+14,'O',11,TEAL,'right')
    horizontal,vertical=CHAINS[n]
    chain(book,point,*horizontal,172,'x')
    chain(book,point,*vertical,80,'y')
    book.t(42,692,'↑ 入户方向    ○ 灯位    ▭ 面板、浴霸或留线',10.5,TEAL,bold=True)
    book.t(321,692,'坐标负值在 O 的西侧或北侧。',10.5,TEXT)


def panel(book,x,y,w,h,title,anchor,buttons,columns=1):
    book.box(x,y,w,h,'FBFCFD',RULE,radius=3)
    book.heading(x+14,y+25,title)
    book.t(x+14,y+46,anchor,11,TEXT)
    left,top=x+15,y+58
    gap=4
    full=w-30
    width=(full-(columns-1)*gap)/columns
    rows=(len(buttons)+columns-1)//columns
    height=min(44,(h-75-(rows-1)*gap)/rows)
    socket_width=min(full,len(buttons)*(width+gap)-gap)
    book.box(left-5,top-5,socket_width+10,rows*(height+gap)-gap+10,'F0EBE2','D9CFC1',radius=3.7)
    for i,(name,action,kind) in enumerate(buttons):
        px=left+i%columns*(width+gap)
        py=top+i//columns*(height+gap)
        fill,ink={
            'wired':('E7F0F8',BLUE),'smart':('F0EDF7','665285'),
            'empty':('F7F4ED','70695E'),'pulse':('E4F2ED',TEAL),
        }[kind]
        book.box(px,py,width,height,fill,'E6DDD0',radius=2.3)
        book.t(px+width/2,py+height*.37,name,10.2,ink,'center',bold=True)
        book.t(px+width/2,py+height*.76,action,11.3,ink,'center',bold=True)


def switch_faces(book):
    panel(book,40,162,544,171,'S01 玄关屏显四键','入户右墙 · 中心 H1300 · 本图正视',
          [('左上','回家 01＋10','smart'),('右上','长按离家','smart'),
           ('左下','01 入户','wired'),('右下','02 展示','wired')],2)
    panel(book,607,162,543,171,'S02 厨房三键','厨房原固定端 · 中心 H1300 · 功能顺序',
          [('1 左键','30 水槽吊灯','wired'),('2 中键','03＋04 通道和水槽','wired'),('3 右键','05 岛台顶灯','wired')],3)
    panel(book,40,347,544,153,'S03 餐区东墙','厨房南分界南移 300 · 中心 H1300',
          [('第 1 键','空','empty'),('第 2 键','空','empty'),('第 3 键','28 原环槽','wired'),('第 4 键','10 客厅主灯副控','smart')],4)
    panel(book,607,347,543,153,'S04 客厅四键','洗烘柜南端，面对北方由左量 240 · 中心 H1300',
          [('第 1 键','10 客厅主灯','wired'),('第 2 键','11 电视侧','wired'),
           ('第 3 键','12 沙发侧','wired'),('第 4 键','07 餐吊智能副控','smart')],4)
    panel(book,40,521,544,124,'S14 厨房餐吊主控','厨房内固定返墙，距东端 80 · 中心 H1450 预排',
          [('1','07 餐桌吊灯有线主控','wired')])
    book.block(607,555,'同一组灯，两处操作',
               '07 由 S14 输出，S04 第 4 键发联动指令。10 在 S04 上就地控制，在 S03 上副控。配对、按键顺序和状态反馈用选定面板验样。',535)
    book.t(40,735,'图例   蓝：有线负载键    紫：智能场景 / 副控    灰：留空    绿：J3 或 R23 脉冲输入（见第 41 页）',12,TEXT)


def other_switch_faces(book):
    cards=[
        ('S05 阳台','左墙，距地台前沿 205 · 地台面 H1300',
         [('1','13 顶灯','wired'),('2','14 地台灯带','wired')]),
        ('S06 洗烘端 / 次卫干区','南端面左起 120 · H1300',
         [('1','15A/B 过道','wired'),('2','16 盆上','wired')]),
        ('S07 次卫干侧','H1300 · 浴霸使用原厂面板',
         [('1','18B 厕位','wired'),('2','空','empty')]),
        ('S08 电竞房','进门右手 · H1300',
         [('1','19 顶灯','wired')]),
        ('S09 衣帽间','北柜东端 · H1300',
         [('1','20 衣帽顶灯','pulse'),('2','29 夜路','pulse')]),
        ('S10 主卧入口','背墙北侧 · H1300',
         [('1','22 主卧','pulse'),('2','24 外盆','pulse'),('3','20 衣帽','pulse')]),
        ('S11 主卧床头','床头左侧 · H660',
         [('1','22 主卧 / J3','pulse'),('2','23 床下 / R23','pulse')]),
        ('S12 主卫门外','干侧执手边 · H1300',
         [('1','26A 厕位','wired'),('2','25 外盆柜下','wired')]),
        ('S13 800 库','洞洞板侧固定面 · H1150 预排',
         [('1','21 库灯','wired')]),
    ]
    for i,(title,anchor,buttons) in enumerate(cards):
        panel(book,40+i%3*374,162+i//3*156,357,136,title,anchor,buttons,len(buttons))
    book.t(40,670,'柜下独立键   K → 06 切配灯 / R06      T → 09 茶吧灯 / R09',15,TEAL)
    book.paragraph(40,701,'无线键按第 42 页验样。F01 沙发、F02 床头首装，F03 电竞桌选配。湿区浴霸和空调面板按各自设备图纸定位。',1104,13,19)


def scenes(book):
    triggers=[
        'A1 门磁＋A2 光线/人', 'S01 左上', '场景入口待确认', '场景入口待确认',
        'F01 双击', 'F03 双击（选配）', '检修时手动进入', 'A7 / A8 夜间感应',
        'F02 双击', 'F02 长按', 'A5/A9 离床 → A6 接近外盆', 'S01 右上长按',
    ]
    rows=[]
    for scene,trigger in zip(light._scenes(),triggers,strict=True):
        off=' '.join(scene['off'])
        rows.append((scene['id'],scene['name'],trigger,' '.join(scene['on']) or '—',
                     ('见下方逐组清单' if len(off)>20 else off) or '—'))
    book.table(40,164,[65,170,335,200,340],('序号','场景','操作或触发','打开灯组','关闭灯组'),rows,step=34,size=13)
    y=book.block(40,634,'12 离家 · 模型演示的关灯范围',
                 '01–07、09–16、19–25、28、29。30 水槽吊灯暂由 S02 手动操作，是否加入「备餐」与「离家」待屋主核对。浴霸、湿区厕位灯、家电及常电设备按原用途管理。',1106)
    book.block(40,y,'模型与真实设备','表内无动作的灯组保留当时状态。演示呈现有效触发后的灯效，传感延时、观影优先和检修暂停需用真实设备逐项验证。',1106)


def sensor_checks(book):
    rows=[
        ('A1 / A2','入户门框 / 玄关顶','天暗开门 → 01，有人再 → 02','验证白天、正常开门和屋内观影'),
        ('A3','次卫干区干侧','原 17 动作撤销','硬件去留待核，暂不创建规则'),
        ('A4','800 库门框','开门亮 21；关门延时 10 秒','检修期间暂停延时关闭'),
        ('A5 / A9','床两侧落脚区 H150–250','夜间离床 → 23','两侧分别试，检查翻身误触'),
        ('A6','主卫外盆前 H250 试位','夜间接近 → 25','只测外盆范围，避水花'),
        ('A7 / A8','衣帽间两端 H300–600','夜间经过 → 29','双向走测，核帘后遮挡'),
        ('F01','沙发手边试贴','单击 10 / 双击观影 / 长按客厅关灯','验证两种照明状态下的操作'),
        ('F02','另一侧床头 H660 试贴','单击 22 / 双击投影 / 长按晚安','验证床头和入门控制'),
        ('F03','电竞桌边，选配','单击 19 / 双击游戏','试位并确认是否采购'),
    ]
    book.table(40,166,[100,259,411,340],('设备','试装位置','当前动作','到场核对'),rows,step=39,size=12.7)
    y=book.block(40,591,'夜间条件','沿用深夜时段及环境光条件思路。V4 提议 23:00–07:00 作为试测窗口。实际时段、暗阈值和延时由屋主逐区确认后配置。',1108)
    book.block(40,y,'验收顺序','先按实体键，再试联动。记录发出动作、灯组真实状态和失败时的手动操作。另测恢复供电、断外网及中枢暂停时的表现。',1108)


def smart_devices(book):
    rows=[
        ('HUB','800 库设备层板','光猫、主路由、中枢保留常电','关柜后试厨房、主卧、两卫和阳台'),
        ('M1','电竞房 / 面窗右上','独立供电，顶下 50 预排','无帘盒，实测电机端与窗扇'),
        ('M2','衣帽间 / 面窗左上','顶下 50，暂留线约 500','核操作面与层板、柜门间距'),
        ('M3','主卧 / L 形帘左端','一处供电，两面联动','逐面试开合停、限位和手动'),
        ('M4 / M5','客厅内帘 / 阳台外百叶','各留电源；顶下 50 预排','分别验电机端、帘堆和外窗开启'),
        ('W1–W5','厨下、洗烘、茶吧、基站、外盆','放在可取出低点，报警及通知','逐只测试并核手机通知的房间名'),
        ('G','厨房燃气','原专业系统独立','依原系统及专业人员验收'),
        ('BH01 / BH02','主卫 / 次卫淋浴区','原厂面板分别操作','设备、风管、吊顶和检修合验'),
    ]
    book.table(40,164,[121,265,368,356],('设备','安装区域','供电或逻辑','到场核对'),rows,step=43,size=12.5)
    y=book.block(40,586,'水电册联查','E08 电竞帘、E09 衣帽帘、E11 主卧帘、E19 阳台及 800 库弱电均以水电 V7.2 目录和对应分图定位。',1106)
    book.block(40,y,'米家交接','按屋主家庭与房间命名，核网关协议、控制权限和家人共享。记录断网、恢复供电与手动兜底的真实结果，预留点按选型再启用。',1106)


def elevation(book,x,y,w,title,datum,width,top_height,draw_width=None):
    """Fit a small elevation to one card. Coordinates passed to point are in mm."""
    book.box(x,y,w,284,'FBFCFD',RULE)
    book.heading(x+14,y+27,title)
    book.t(x+14,y+47,datum,11,TEXT)
    vertical_scale=143/top_height
    horizontal_scale=(draw_width or width*vertical_scale)/width
    ox=x+76
    oy=y+214
    book.line((ox-12,oy),(x+w-16,oy),INK,1.2)
    book.line((ox,oy),(ox,oy-top_height*vertical_scale),RULE,1)
    book.t(ox,y+273,'完成面 ±0',10,TEXT)
    def point(x_mm,height):
        return ox+x_mm*horizontal_scale,oy-height*vertical_scale
    return point


def mark(book,point,at,label,ink=BLUE,dx=8,dy=-5):
    px,py=point(*at)
    book.circle((px,py),3.5,ink)
    book.t(px+dx,py+dy,label,11,ink,'right' if dx<0 else 'left')


def rectangle(book,point,start,end,fill='F4EDE4'):
    ax,ay=point(*start)
    bx,by=point(*end)
    book.box(ax,by,bx-ax,ay-by,fill,RULE)


def datum_height(book,point,x,height,level,label):
    dim(book,point(x,0),point(x,height),level,label,True)


def elevations(book):
    x,y=40,163
    point=elevation(book,x,y,544,'01 玄关东墙 / S01','面对东墙，入户侧北墙完成面为左边 0',1050,1800,355)
    rectangle(book,point,(0,0),(1020,1780),'F4F6F7')
    rectangle(book,point,(337,1257),(423,1343),'DCEBFA')
    mark(book,point,(380,1300),'S01 面板中心')
    dim(book,point(0,0),point(380,1300),y+240,'380')
    datum_height(book,point,380,1300,x+47,'H1300')
    book.t(x+275,y+247,'屏显四键，见第 37 页',12,TEXT)

    x=607
    point=elevation(book,x,y,543,'02 玄关展示柜 / 02','正视柜，左端为 0。低压段及电源按柜体实样复尺。',960,1850,330)
    for a,b in [((0,0),(950,900)),((0,1260),(950,1400)),((0,1400),(950,1810))]:
        rectangle(book,point,a,b)
    mark(book,point,(60,1500),'墙出线 H1500',AMBER,12,-16)
    book.line(point(60,1380),point(830,1380),AMBER,2)
    book.t(x+247,y+120,'展示带 H1380',11,AMBER)
    datum_height(book,point,60,900,x+46,'900')
    book.t(x+232,y+244,'镂空 360 · 展示段高 140 · D02 可拆',11,TEXT)
    book.t(x+15,y+68,'灯线距左端 60',11,TEAL)

    x,y=40,462
    point=elevation(book,x,y,544,'03 茶吧台 / 09','面向沙发墙，茶吧左端为 0。和水电 V7.2 第 31 页联查。',1400,1900,330)
    rectangle(book,point,(0,0),(1400,900))
    rectangle(book,point,(0,900),(1400,1880),'F4F6F7')
    book.line(point(100,1500),point(1300,1500),AMBER,2)
    mark(book,point,(1200,1800),'供电口 H1800',AMBER,-8,-5)
    mark(book,point,(810,550),'D1 H550',BLUE,9,-7)
    mark(book,point,(1000,1450),'D2 H1450',BLUE,14,12)
    for first,last in ((0,810),(810,1000),(1000,1200),(1200,1400)):
        dim(book,point(first,0),point(last,0),y+241,str(last-first))
    datum_height(book,point,0,900,x+47,'H900')
    book.t(x+102,y+96,'09 发光长 1200，两端各退 100',11,AMBER)
    book.t(x+210,y+267,'柜宽 1400 · 灯口和 T 键高度随层板实样',11,TEXT)

    x=607
    point=elevation(book,x,y,543,'04 洗烘柜南端 / S06 与 S04','面对北：左为次卫干区、右为客厅。面板、空调均看中心。',650,1650,344)
    rectangle(book,point,(0,0),(650,1530))
    for a,label in ((120,'S06'),(240,'S04'),(460,'空调试位')):
        rectangle(book,point,(a-43,1257),(a+43,1343),'DEE9F2')
        mark(book,point,(a,1300),label,BLUE,6,-12)
    for a,b in ((0,120),(120,240),(240,460),(460,650)):
        dim(book,point(a,0),point(b,0),y+240,str(b-a))
    datum_height(book,point,120,1300,x+47,'H1300')
    book.t(x+240,y+272,'端面净宽暂取 650，按模板复尺',11,TEXT)


def wet_and_platform_details(book):
    point=elevation(book,40,163,544,'01 S05 阳台左墙','从地台北侧前沿往窗量，面板中心。',1000,1600,335)
    rectangle(book,point,(0,0),(1030,1530),'F3EEE8')
    mark(book,point,(205,1300),'S05 双键')
    dim(book,point(0,0),point(205,1300),404,'205')
    datum_height(book,point,205,1300,85,'H1300')
    book.t(319,331,'从客厅完成面量 H1420',12,TEXT)
    book.t(319,355,'门帘和固定安装面同验',11,TEXT)
    point=elevation(book,607,163,543,'02 S13 800 库洞洞板侧','门槛内缘为 0，朝库内量。固定板及设备检修同验。',880,1550,325)
    rectangle(book,point,(0,0),(880,1530),'F3EEE8')
    mark(book,point,(105,1150),'S13 单键')
    dim(book,point(0,0),point(105,1150),404,'105')
    datum_height(book,point,105,1150,652,'H1150')
    book.t(856,331,'点距与标高为预排',12,AMBER)

    book.heading(54,497,'03 阳台前沿 · 踏步剖面')
    book.t(54,520,'平面发光净长暂取 1900。下图剖面放大台阶高度。',11,TEXT)
    book.line((64,684),(529,684),INK,1.2)
    book.box(245,588,284,96,'F4EDE4',RULE)
    book.line((245,588),(529,588),INK,1.5)
    book.line((249,620),(304,620),AMBER,3)
    dim(book,(245,684),(245,588),140,'120',True)
    dim(book,(245,684),(245,620),206,'80',True)
    dim(book,(304,620),(304,588),342,'40',True)
    book.t(68,710,'客厅完成面 ±0',11,TEXT)
    book.t(380,575,'地台完成面 +120',11,TEXT)
    book.t(346,652,'灯口 · 右端检修 D14',11,AMBER)

    book.heading(621,497,'04 主卫外盆隔墙 · 干侧出线')
    book.t(621,519,'32 与盆中线同轴。位置预排 X3680、Y8000。',11,TEXT)
    book.box(657,561,401,135,'F5F6F6',RULE)
    book.box(766,594,175,53,'E8F0F3',RULE)
    book.t(853,624,'镜柜待实样',12,TEXT,'center')
    book.line((853,553),(853,694),TEAL,.8,True)
    book.circle((853,578),4,AMBER)
    book.t(868,580,'32 灯线预留',11,AMBER)
    book.t(621,721,'出线 H 随镜柜和灯槽确认。图中点位只表示相对位置。',11,TEXT)
    book.t(621,744,'只留线，不并入 24、25 或 J3。',11,TEAL)


def revisions(book):
    rows=[
        ('厨房','S02：30 / 03＋04 / 05；31 只留线','7、37、39'),
        ('餐客区','S14 主控餐吊，S04.4 副控；08 已撤销','8、26、37'),
        ('阳台','S05 移至阳台左墙；地台 +120；两套帘电源独立','10、40'),
        ('洗烘与次卫','取消 15C、17 和 A3 的原动作；18A 改浴霸；保留 18B','11–12、42'),
        ('800 库','S13 改洞洞板侧固定面；设备用电与 21 分开','15、40'),
        ('衣帽与主卧','J3 保留四路；23 仍走 R23','14、16、26'),
        ('主卫','原 26B 改浴霸；保留 26A；隔墙 32 只留灯线','17–18、40'),
        ('水电联查','沙发墙 A 已撤销，低位 B 保留；详见水电 V7.2 第 30 页','19'),
    ]
    book.table(40,164,[184,764,162],('区域','本册采用的设计决定','图页'),rows,step=39,size=13)
    y=book.block(40,548,'场景仍待逐区确认',
                 '前一轮提出的「回家是否同时开客厅主灯」「备餐是否加入 30」尚待屋主答复。现有演示保持第 29 页动作。A3 硬件去留、30 是否加入离家同样待核。',1106)
    y=book.block(40,y,'定位和选型仍待复尺',
                 'S14 返墙底盒、S13 柜体固定面、32 出线高、两卫浴霸实物，按第 38 页记录。15 组色温 V4 试选 3000 K、V5 试选 3500 K，茶吧灯口高度亦随层板试装复核。',1106)
    book.block(40,y,'阅读旧版',
               '少数成熟详图保留原图与厘米尺寸，并在右上标明使用原单位。其余新绘图页统一用毫米。保留历史图册用于追溯。',1106)


def flow_row(book,y,items,ink=TEAL):
    w=(1110-36*(len(items)-1))/len(items)
    for i,(title,subtitle) in enumerate(items):
        x=40+i*(w+36)
        book.box(x,y,w,68,PALE,RULE)
        book.t(x+12,y+24,title,14,ink)
        book.paragraph(x+12,y+46,subtitle,w-23,11.5,15)
        if i<len(items)-1:
            book.line((x+w,y+34),(x+w+29,y+34),ink,1)
            book.line((x+w+23,y+29),(x+w+29,y+34),ink,1)
            book.line((x+w+23,y+39),(x+w+29,y+34),ink,1)


def control_flows(book):
    book.heading(40,185,'餐吊 07  /  两边都可以操作')
    flow_row(book,203,[
        ('客厅 S04 第 4 键','智能副控，操作后校验状态反馈'),
        ('厨房 S14','有线主控，可在厨房直接操作'),
        ('07 餐桌吊灯','同一灯组，归客餐照明 L2'),
    ],BLUE)
    book.t(40,293,'S14 与 S02 分盒。实际面板验样时逐端测试，并记录中枢暂停时的控制表现。',13,TEXT)
    book.heading(40,346,'衣帽与主卧  /  J3 保留四路')
    flow_row(book,364,[
        ('S09 / S10 / S11','S09：20、29；S10：22、24、20；S11 第一键：22'),
        ('J3 四路控制盒','衣帽东柜可检修干格，中心 H1800'),
        ('四组独立灯控','20 衣帽、22 主卧、24 外盆、29 夜路'),
    ])
    book.t(40,454,'J3 负责把多个实体按键的输入对应到四个灯组，衣帽顶灯和主卧主灯都保留两处操作。',13,TEXT)
    book.heading(40,508,'主卧床下 23  /  原常电与 R23')
    flow_row(book,526,[
        ('S11 第二键','床头开关中心 H660'),
        ('R23 / 原 C 常电','床架可检修处，独立控制'),
        ('D23 → 两侧低位灯带','灯带各 1600，随床架验样'),
    ])
    book.block(40,653,'厨房柜下键与留线','K → R06 → 06；T → R09 → 09。31 与 32 只留线。两处浴霸由各自原厂控制，所选设备兼容与接线由安装方复核。',1110)


def sink_section(book):
    book.heading(49,551,'水槽吊灯剖面 / 吊挂高度现场试定')
    book.line((75,587),(650,587),INK,1.3)
    book.t(75,572,'实际成品顶',11,TEXT)
    book.line((383,587),(383,627),TEAL,1.1,True)
    book.line((354,627),(412,627),TEAL,2)
    book.t(420,629,'30 灯罩下缘 · H 待核',11,TEAL)
    book.box(75,710,575,24,'F4EDE4',RULE)
    book.line((296,710),(296,690),BLUE,1.3)
    book.line((296,690),(313,680),BLUE,1.2)
    book.t(78,757,'水槽台面 · 龙头包络和站位实测',11,TEXT)
    dim(book,(296,680),(383,627),657,'约 195')
    book.t(432,661,'盆轴到吊点的偏距',11,TEXT)
    book.t(733,584,'岛台柜体 / 检修面留线',18,TEAL)
    book.box(760,619,344,110,'F4EDE4',RULE)
    book.line((1040,619),(1040,729),RULE,1,True)
    book.circle((1039,650),4,AMBER)
    book.t(1047,643,'31',12,AMBER)
    dim(book,(1040,729),(1040,650),1119,'H820 预排',True)
    book.t(776,695,'柜内检修侧',12,TEXT)
    book.t(761,756,'完成面 ±0 · 留线与柜板、抽屉同核',11,TEXT)
