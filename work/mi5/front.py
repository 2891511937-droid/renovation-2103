"""Cover, whole-home drawings, and equipment schedules."""
import json

import pymupdf as pdf

from draw import BY_ID, INDEX, POINTS, RECORDS, SOURCE, SWITCHES, light, members
from style import BROWN, CLAY, DEVICE_NAMES, GRAY, GREEN, LIGHT_NAMES, NAVY, PURPLE, SAND, WARM_LINE

FULL = (-460,-1000,8300,12830)
MAP = (38,115,485,665)
LEGEND = [
    ('01 入户','同号灯组一起控制',GREEN),
    ('S01','固定墙键，详见按键页',NAVY),
    ('02 展示','橙线为灯带发光段',CLAY),
    ('BH','浴霸，另设原厂控制',CLAY),
]
ZONES = [
    (6,'玄关与展示','01 · 02','01 02'),
    (7,'厨房、水槽与岛台','03–06 · 30 · 31','03 04 05 06 30 31'),
    (8,'餐桌与茶吧','07 · 09','07 09'),
    (9,'客厅与原灯槽','10–12 · 28','10 11 12 28'),
    (10,'阳台地台','13 · 14','13 14'),
    (11,'洗烘和次卫干区','15A/B · 16','15 16'),
    (12,'次卫湿区','18B · BH02','18 BH02'),
    (13,'电竞房','19','19'),
    (14,'衣帽间','20 · 29','20 29'),
    (15,'800 库','21','21'),
    (16,'主卧','22 · 23','22 23'),
    (17,'主卫外盆','24 · 25 · 32','24 25 32'),
    (18,'主卫湿区','26A · BH01 · 27','26 BH01 27'),
]



def linked_row(book,rect,target):
    book.links.append((book.p.number,pdf.Rect(rect),target))


def section(book,x,y,title,note='',right=1156):
    book.t(x,y,title,15,BROWN,bold=True)
    if note:
        book.t(right,y,note,10.5,GRAY,'right')
    book.line((x,y+10),(right,y+10),WARM_LINE,.8)


def layout_plan(book,records,legend=(),routes=(),signals=()):
    point=book.plan(FULL,MAP,records,routes=routes,signals=signals,white=True,legend=legend)
    book.line((529,116),(529,780),WARM_LINE,.72)
    return point


def cover(book):
    layout_plan(book,POINTS,LEGEND)
    section(book,552,133,'读图顺序','点任一行直达该组图纸')
    entries=[
        (2,5,'全屋总图','灯位、墙键、传感器与分路走向'),
        (6,10,'入户到阳台','水槽、岛台、餐桌、客厅和地台'),
        (11,15,'洗烘到衣帽间','次卫、电竞、衣帽、800 库'),
        (16,18,'卧室与主卫','床下引导、外盆与湿区'),
        (19,21,'安装节点','柜体立面、投影、餐吊与原灯槽'),
        (22,23,'开关登记表','安装面、基准边、标高与按键'),
        (24,27,'电工预留','灯控线表、双控、驱动和检修'),
        (28,30,'选灯与场景','数量、色温、米家自动化'),
        (31,32,'验收与复尺','试光、断网和现场测量表'),
        (33,36,'分区控制关系','从按键查到灯位与模块'),
        (37,41,'按键与局部节点','面板正视、岛台留线、阳台剖面'),
        (42,44,'全屋智能核对','传感器、窗帘、供电及待核事项'),
    ]
    for i,(start,end,title,desc) in enumerate(entries):
        y=153+27.8*i
        if i%2==0:
            book.box(552,y,604,27.8,SAND)
        book.t(562,y+19,f'{start:02d}–{end:02d}',11.7,GREEN,bold=True)
        book.t(638,y+19,title,12.2,BROWN,bold=True)
        book.t(818,y+19,desc,11.3,GRAY)
        book.t(1138,y+19,'›',14,GREEN,bold=True)
        linked_row(book,(552,y,1156,y+27.8),start)
    section(book,552,512,'核对要点','照明 V6.1  /  水电 V7.2')
    book.heading(552,550,'先看图上的中文，再对编号和开关键')
    book.paragraph(552,573,'例如「30 水槽吊灯」对应 S02 第 1 键，距同轴两盏筒灯各 400 mm。厨房 S14 和客厅 S04 第 4 键一起控制餐桌吊灯。',598,12.1,18.5)
    book.heading(552,637,'14 处固定面板 · 两卫浴霸 · 三处预留')
    book.paragraph(552,660,'岛台下 31 与主卫隔墙 32 只留灯线，浴缸 27 留干侧空管。改动点按第 44 页查本版方案和待核事项。',599,12.1,18.5)
    book.band(552,709,604,66,'现场放线','施工时先量对应详图的原点和完成面，再按尺寸链核灯心、底盒与设备。',amber=True)
    linked_row(book,(550,625,1155,690),44)


def lights(book):
    layout_plan(book,POINTS,LEGEND)
    section(book,552,133,'各区灯位与数量','32 套灯具  /  26.97 m 灯带  /  2 台浴霸')
    rows=[]
    total_points=total_length=total_bath=0
    for n,title,groups,ids in ZONES:
        r=members(ids)
        count=sum(item['category']=='灯具' for item in r)
        length=sum(item.get('length',0) for item in r if item['category']=='灯带')/1000
        extra=['浴霸' for item in r if item['category']=='浴霸']
        total_points+=count
        total_length+=length
        total_bath+=len(extra)
        amounts=[f'{count} 套']+([f'{length:g} m'] if length else [])+extra
        rows.append((f'{n:02d}',title,groups,' ＋ '.join(amounts)))
    assert (total_points,round(total_length,2),total_bath)==(32,26.97,2)
    book.table(552,153,[62,180,185,177],('详图','空间','灯组与设备','图示数量'),rows,step=36,size=11.8)
    for i,(n,_,_,_) in enumerate(ZONES):
        y=189+36*i
        linked_row(book,(552,y,1156,y+36),n)
    book.band(552,690,604,81,'现场查数量看第 28 页','浴霸单列。条形灯带按发光净长度统计，采购前据实测长度和灯具型号核数量。31、32 留线及 27 空管均不计灯具。',amber=True)
    linked_row(book,(552,690,1156,771),28)


def switches(book):
    K,T=BY_ID['K'],BY_ID['T']
    layout_plan(book,SWITCHES+[K,T],[
        ('S','实体墙键，见按键详图',NAVY),('F','无线贴键，手边操作',PURPLE),
        ('K / T','切配和茶吧的局部键',CLAY),
    ])
    section(book,552,133,'固定控制位 14 处','分键与尺寸见 22–23、37、41 页')
    rows=[(tag,where,keys,'1420（客厅）' if tag=='S05' else str(BY_ID[tag]['z']))
          for tag,where,_,keys,_,_ in light.swlist]
    book.table(552,153,[49,149,316,90],('点号','安装侧','分键用途','中心 H'),rows,step=30,size=11.2)
    for i,(tag,*_) in enumerate(rows):
        y=183+i*30
        linked_row(book,(552,y,1156,y+30),37 if tag in ('S01','S02','S03','S04','S14') else 41)
    section(book,552,622,'双处控制与无线小键')
    y=book.paragraph(552,653,'S14 厨房主控餐吊，S04.4 客厅副控。S03.4 是客厅主灯副控。独立无线键先装 F01 沙发、F02 床头，F03 电竞桌为选配。',595,12.1,18.5)
    book.band(552,max(y+10,709),604,66,'S05 按阳台地台面起量','面板中心距地台面 1300 mm，换算客厅完成面 H1420。节点详见第 40 页。')


def sensors(book):
    records=[r for r in RECORDS if r['id'] in ('G','HUB','J3') or r['category'] in ('感应','窗帘','水浸')]
    layout_plan(book,records,[
        ('A','门磁、人体或光线感应','317477'),('M','电动帘供电端',PURPLE),
        ('W','水浸探头','317477'),('HUB','米家中枢，设备常电',PURPLE),
    ])
    section(book,552,133,'感应器位置与动作','实机验收见第 42 页')
    table=[
        ('A1 / A2','入户门框 / 玄关顶','天暗开门先亮 01，进人再亮 02'),
        ('A3','次卫干区','原 17 动作取消，硬件待核'),
        ('A4','库门门框','只联动 21，检修时暂停自动关'),
        ('A5 / A9','床两侧落脚区','夜间离床触发 23'),
        ('A6','主卫外盆前','夜间接近触发 25'),
        ('A7 / A8','衣帽间两端','夜间点亮 29，引路照明'),
    ]
    book.table(552,153,[96,170,338],('编号','安装侧','动作'),table,step=34,size=12)
    section(book,552,430,'五处帘电源独立供电','逐组验证开、合、停和限位')
    book.table(552,449,[99,166,339],('编号','对应位置','出线方向'),[
        ('M1','电竞房','无帘盒，面对窗的右上方'),
        ('M2','衣帽间','面对窗的左上方，深度居中'),
        ('M3','主卧','L 形蜂巢帘左端供电'),
        ('M4 / M5','客厅内帘 / 外窗百叶','各自左端出线，水电第 82–83 页'),
    ],step=30,size=11.6)
    book.band(552,629,604,63,'五个水浸探头','W1 厨下、W2 洗烘、W3 茶吧、W4 基站、W5 外盆。低点可取出，执行报警和通知。')
    book.band(552,705,604,70,'网关及燃气设备','800 库中枢和网络设备保持常电。燃气专业系统与照明联动分别复核，见第 43 页。',amber=True)


def circuits(book):
    custom=[dict(id='DB',name='配电箱',category='控制与安全',x=6160,y=330)]
    for route in INDEX['paths']:
        x,y=route['pts'][-1]
        custom.append(dict(id=route['id'],name=route['name'],category='控制与安全',x=x,y=y))
    layout_plan(book,custom+[BY_ID['J3']],routes=INDEX['paths'])
    section(book,552,133,'照明分区与主要负载','分组去向见第 24–25 页')
    rows=[
        (row['id'],row['name'],' · '.join(row['groups']))
        for row in INDEX['paths']
    ]
    book.table(552,153,[64,210,330],('分路','区域','照明灯组'),rows,step=40,size=12)
    notes=[
        ('L1  玄关与厨房','入户展示、厨房筒灯和水槽吊灯。06 由 K 操作，厨电、燃气报警另有原供电。'),
        ('L2  客餐厅与阳台','07 对应厨房 S14 和客厅 S04.4。旧环槽四角分段供电，踏步 14 右端设检修。'),
        ('L3  家政、次卫、电竞与库','逐组核过道、台盆与库灯。S04、S06 在同一柜端，两块面板各有分路标识。'),
        ('L4  衣帽、主卧与外盆','J3 保留四路，床下 23 经原 C 常电和 R23。两卫浴霸按设备资料核供电与控制。'),
    ]
    for j,(title,note) in enumerate(notes):
        y=387+j*72
        book.heading(552,y,title)
        book.paragraph(552,y+23,note,595,11.7,18)
    book.band(552,704,604,71,'原箱与原管需到场确认','色线用于读分区去向。实际敷设、原线可否复用及结构避让由现场交接复核。',amber=True)


def inventory(book):
    section(book,40,140,'现行装灯清单','本页为试选值，设备尺寸及功率现场验样')
    grouped=[]
    for n,data in light.g.items():
        if n==27:
            continue
        tag=f'{n:02d}'
        rr=members(tag)
        qty=f'{len(rr)} 套' if n in light.pts else f'{sum(r["length"] for r in rr)/1000:g} m'
        watt=f'{data[3]:g} W'+('/m' if n in light.strips else '') if data[3] else '随选样'
        displayed=rr[0]['id'].upper() if n in (18,26) else tag
        grouped.append((displayed,LIGHT_NAMES.get(tag,data[0]),data[2],qty,f'{data[4]} K',watt))
    headers=('灯组','用途','灯型','数量','色温','试选功率')
    for x,rows in ((40,grouped[:14]),(609,grouped[14:])):
        book.table(x,157,[55,112,108,85,84,98],headers,rows,step=25,size=11.4)
    section(book,40,554,'浴霸、只留线与干侧空管')
    book.table(40,570,[92,258,250,507],('编号','区域','工作范围','现场校核'),[
        ('BH02','次卫淋浴','智能浴霸 1 台','原厂面板和机型开孔，排风、龙骨与检修同核'),
        ('BH01','主卫淋浴','智能浴霸 1 台','原 26B 区域。保留主卫厕位灯 26A'),
        ('31','岛台柜下','灯线预留','柜内检修侧 H820 预排，柜体见实样'),
        ('32','主卫外盆隔墙','灯线预留','出线 H 随镜柜和灯槽复尺'),
        ('27','浴缸干侧','空管和牵引线','无灯具、无带电终端'),
    ],step=29,size=11.9)


def network(book):
    section(book,40,132,'800 库固定设备位','平面看安装侧，接口尺寸见水电 V7.2 第 72–74 页',566)
    existing=json.loads((SOURCE/'project.json').read_text())['records']
    labels={'F':'入户光纤','P':'网络设备常电','N':'双六类线穿出'}
    points=[]
    for r in existing:
        if r.get('nativeId','').startswith('uE16') and r['nativeId'][-1:] in labels:
            key=r['nativeId'][-1]
            points.append(dict(id=key,category='控制与安全',x=r['x'],y=r['y'],name=labels[key]))
    draw=points+[BY_ID[k] for k in ('S13','A4','HUB','21')]
    book.plan((3330,4550,5040,6320),(39,150,526,399),draw,zoom=True,white=False)
    book.band(39,572,527,74,'几台网络设备分别做什么','F 连到光猫，主路由负责家庭网络，HUB 负责兼容的智能设备。P 为常电，库灯 21 由 S13 单独控制。')
    book.band(39,672,527,81,'上柜前先试关门后的响应','保持设备检修、适配器插拔和散热空间。测试设备层板周围与阳台、主卧及两卫的覆盖和联动。',amber=True)

    section(book,596,132,'网络与控制的关系','先单设备，再做场景')
    for i,(title,body,key) in enumerate([
        ('01 入户光纤 F','终端 → 光猫 → 主路由','互联网与局域网'),
        ('02 预留双六类线 N','从主路由侧到既定网线终点','电竞桌双线分别标号'),
        ('03 中枢网关 HUB','加入屋主家庭，由兼容设备执行联动','实测离线时哪些动作可执行'),
    ]):
        y=156+80*i
        book.box(596,y,560,65,'F6F3EC',WARM_LINE,radius=3)
        book.t(611,y+21,title,12.8,GREEN,bold=True)
        book.t(611,y+44,body,11.7,GRAY)
        book.t(1141,y+44,key,10.5,GRAY,'right')
        if i<2:
            book.line((623,y+65),(623,y+78),GREEN,.7)
    section(book,596,426,'到场交接顺序')
    book.table(596,445,[89,192,279],('顺序','测试对象','验收记录'),[
        ('1','实体按键与原厂面板','有线主控、浴霸、帘先逐一试'),
        ('2','网关与米家家庭','交接房间、命名和家庭成员权限'),
        ('3','无线键与传感器','按第 42 页试灯，记录实际反馈'),
        ('4','窗帘和安全设备','内帘、百叶、水浸按第 43 页验收'),
        ('5','断网及恢复供电','记录本地可用功能与恢复状态'),
    ],step=36,size=11.4)
    book.band(596,693,560,60,'继续核对','第 29 页查场景，第 42 页查传感器，第 43 页查供电和设备。')
