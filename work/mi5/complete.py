"""Build the single detailed lighting book and update the drawings inside the V3 demo."""
import base64
import json

import pymupdf as pdf

import detail
import front
from style import StudioBook, LIGHT_NAMES, DEVICE_NAMES

from draw import (ALL, AMBER, BLUE, BY_ID, FONT, INDEX, INK, PALE, POINTS, RECORDS,
                  ROOT, RULE, SOURCE, TEAL, TEXT, color,
                  controls_at, light, members)

TITLE = '照明详细图集'
VERSION = 'V6.1'
DEST = ROOT / '图纸' / f'2103-全屋照明与智能控制详细图集-{VERSION}.pdf'
ORIGINAL = ROOT / '图纸' / '2103-米家智能照明施工图集-V4-开关优化版.pdf'
NAMES = [
    '全屋智能照明施工图集  /  定位与控制', '全屋灯位总图', '全屋开关定位总图', '感应、窗帘与安全', '照明分路与主干',
    '玄关与展示柜', '厨房、水槽与岛台', '餐桌、过渡区与茶吧', '客厅与原有灯槽', '阳台与地台',
    '洗烘与次卫干区', '次卫湿区', '双人电竞房', '衣帽间与梳妆台', '800 库与网络层板',
    '主卧与床下', '主卫外盆与隔墙', '主卫淋浴与浴缸', '玄关、茶吧与洗烘立面', '床头与投影光路',
    '餐吊剖面、灯槽与原灯孔', '开关定位表 A', '开关定位表 B', '灯控线表 A', '灯控线表 B',
    '餐吊双控、零火开关与 J3', '灯带驱动及检修', '灯具与材料统计', '米家场景与测试', '设备接入与家庭网络',
    '试光、检修与验收', '现场复尺填写表', '玄关、厨房和餐厅控制关系', '客厅和阳台控制关系',
    '次卫、电竞与 800 库控制关系', '主卧套区与多控关系', '玄关与餐客按键详图', '点位增补复尺与采购核对',
    '水槽吊灯与岛台留线节点', '阳台、800 库与主卫隔墙节点',
    '阳台、家政与卧室按键详图', '感应和无线键验收', '智能设备接入与供电', '设计决定与待核事项',
]
KEPT = {6,13,14,16,20,21,32}
# Keep all established regional page numbers. The final two pages are new details.
TOC = list(enumerate(NAMES, 1))
BY_NUMBER = dict(TOC)
COUNT = len(NAMES)

def open_chapter(book, n, subtitle):
    assert len(book.doc) == n - 1, (n,len(book.doc))
    book.page(BY_NUMBER[n], subtitle)

def copy_old(book, original, n, pending):
    assert len(book.doc)==n-1
    source=original[n-1]
    book.doc.insert_pdf(original,from_page=n-1,to_page=n-1,links=False,widgets=True,final=0)
    book.p=page=book.doc[-1]
    # Keep the room detail, internal links, and live form from the reference edition.
    # Refresh both page margins so every section uses the same navigation.
    page.add_redact_annot(pdf.Rect(0,7,1190,107),fill=(1,1,1))
    page.add_redact_annot(pdf.Rect(858,799,1190,842),fill=(1,1,1))
    page.apply_redactions(images=0,graphics=2,text=0)
    book.install_fonts()
    book.chrome(BY_NUMBER[n],
                '原详图沿用，尺寸为 cm。H 从该处完成面量，点位与方案按现行照明册核对。',
                legacy=True)
    book.t(1156,821,f'{VERSION}  施工协调图    {n:02d} / {COUNT:02d}',10.4,'9E4B26','right',bold=True)
    for label,x,target in (('上一页',887,max(n-1,1)),('下一页',944,min(n+1,COUNT))):
        book.t(x,821,label,10.1,TEAL,bold=True)
        pending.append((n-1,pdf.Rect(x-4,803,x+45,829),target))
    for link in source.get_links():
        rect=link['from']
        if rect.y0<110 or rect.y0>797:
            continue
        if link['kind']==pdf.LINK_GOTO and 0<=link['page']<COUNT:
            pending.append((n-1,rect,link['page']+1))
        elif link['kind']==pdf.LINK_URI:
            page.insert_link(dict(kind=pdf.LINK_URI,**{'from':rect},uri=link['uri']))

REGIONS = {
7: ((3830,-330,6940,2410),'03 04 05 06 30 31','S02 S14 K',[
    ('水槽两灯与单吊','04A、04B 同轴 X4560，Y750 与 Y1550。吊灯 30 在 Y1150，中点到两筒灯各 400。'),
    ('从厨房内角放线','以烟灶墙和水槽侧墙完成面交点为局部 O，约 X4010、Y0。水槽台深 700，灯心相对 O 往东 550。通道灯 X5335、岛台灯 X6190。'),
    ('柜下及岛台留线','06 保留 K 独立控制，柜底发光段 560。31 在岛台柜内检修侧留线，H820 为预排。第 39 页有立面。'),
    ('三个实体键','① 30；② 03＋04；③ 05。厨房内 S14 专控餐桌 07，底盒定位与燃气检修空间同验。')]),
8: ((4270,2110,8050,5650),'07 09','S03 S04 S14 T',[
    ('07 圆桌与吊盘同轴','圆桌直径 900，灯心 X6035、Y2900，较厨房南分界向客厅 700。桌高试取 750，灯罩下缘高出台面 700-800。'),
    ('吊点固定与走道','门厅、岛台与餐桌协调时先放桌边。按现有桌径及岛台边线，桌沿距岛台南端试算约 100，主通道从东侧走。吊盘与吊点固定按实物。'),
    ('过渡灯取消','撤销 08 四头灯；S03 第 1、2 键为空位，第 3 键环槽 28、第 4 键客厅主灯副控。'),
    ('茶吧层板灯','09 发光净长 1200，柜段 1400 两端各退 100。电源暂按柜左起 1200、H1800，驱动设干格，T 键依层板立面复核。')]),
9: ((4125,2150,7930,9300),'10 11 12 28','S03 S04 F01',[
    ('客厅灯位轴线','10 对齐沙发中部，坐标 X6035、Y7200。11 离电视侧完成面约 175，12 离沙发侧墙约 175。'),
    ('尺度和防眩','中央灯样品直径约 550-700，试样灯底目标 H2300 或更高。11、12 先复量旧孔净深，灯束避电视和躺姿视线。'),
    ('28 原槽与检修','短边 2570，长边 5600，试算 16.34 m。核旧电源、遮光唇、风口与检修，四角分送与第 27 页一致。'),
    ('开关分组','S04 前三键各控 10、11、12，第 4 键副控餐吊 07。S03 第 3 键控环槽，第 4 键副控 10。')]),
10: ((4520,8870,7420,11990),'13 14','S05',[
    ('13 顶灯','按阳台内净宽约 2135 试排，离左侧完成面约 1068。灯具外形、帘堆和开窗区域同时验样。'),
    ('14 踏步光','发光长约 1900。踏步 120 高，出光 H80（客厅）即距地台面向下 40；右端 D14 留可拆板。'),
    ('左墙双键','S05 从地台前沿向窗 205，中心 H1300（地台）／H1420（客厅）。该高度只测到面板中心。第 40 页有立面。'),
    ('两幅帘独立','M4 客厅帘盒、M5 外窗百叶各留电源，终端避帘堆窗把，两组开合停分测。')]),
11: ((2320,2300,5865,5060),'15 16','S04 S06 S07',[
    ('柜门朝次卫一侧','洗烘正面朝西，餐厅侧为封板。灯位按过道 15A、15B 保留，两点纵距 785；15C 柜门前灯撤销。'),
    ('16 台盆补光','镜上灯 16 保留，与 15A 同 Y3735，横向中距 460。优先试人脸与镜面反光。'),
    ('17 取消','次卫干区柜下原夜灯及 D17 撤销。A3 旧感应点只留记录，清除联动。基站、台盆和洗烘电源按水电册。'),
    ('面板和空调避让','柜南端面对北，左 S06、右 S04。由左侧试距 120、240，中心 H1300，空调面板用实物模板。第 19 页有立面。')]),
12: ((2470,1015,4340,3450),'18 BH02','S07',[
    ('淋浴区 · BH02','取消 18A 淋浴筒灯，BH02 智能浴霸占原淋浴预排区，中心暂 X3290、Y1760。'),
    ('厕位 · 18B','原位保留，X3590、Y2850。S07 按厕位单路计算，原 17 按键留空。'),
    ('开孔和控制','先核对机型外框、成品吊顶、龙骨、排风及检修，使用原厂控制面板。现场把厕所灯与浴霸照明分别试到位。'),
    ('放线基准','相对次卫西北内角 X2820、Y1330；浴霸中心约东 470、南 430，厕位灯约东 770、南 1520。')]),
15: ((3410,4870,4930,6270),'21','S13',[
    ('库灯照通道','灯心 X4040、Y5500，宽光样品直径约 150-200。检查开门时遮挡、出光到插头与设备标牌。'),
    ('洞洞板侧定位','开关建议在入口内侧固定板，模型 X3640、Y5240、H1150。图面入口内缘向里约 105，按柜体排孔确认。第 40 页为立面。'),
    ('门磁和检修','A4 开门点亮 21，关门后延时。检修时暂停自动灭灯，S13 保留就地开关。'),
    ('设备层板与光纤','右侧设备层板原约 820 × 350、H1350，F/N 面板 H1550。弱电设备使用常电，接口见水电 V7.2 第 72–74 页。')]),
17: ((2495,7240,4880,9670),'24 25 32','S10 S12',[
    ('24 两灯对盆与通道','同轴 X3680，Y8340 与 8900，相距 560。保留台盆前照度，实测镜柜出挑和水点。'),
    ('25 外盆柜下面','靠外盆柜前内收，光口向下。灯口 H250，长约 800。D25 设相邻干格，A6 只控制这一组。'),
    ('新增 32 隔墙留线','在外盆背墙南侧干面，预排 X3680、Y8000；高度等镜柜和灯带槽确认。只留灯线，封端可检修，J3 保留现有四路。'),
    ('门边和半墙限制','S10 位于背墙北侧，S12 留在主卫门外。半墙 H1100 不装 H1300 面板。新线先核龙头和原给排水。')]),
18: ((2840,8780,4940,12260),'26 27 BH01','S12',[
    ('26A 与 BH01','厕位 26A 保留，X3800、Y9990。原 26B 改浴霸 BH01，暂沿原灯心 X3800、Y10680。两点相距 690。'),
    ('原厂控制与检修','S12 第一键管厕位 26A，第二键管干区柜下 25。浴霸另按机型确定控制、电源、排风与成品吊顶。'),
    ('浴缸 27','沿用干侧空管与牵引线，检修边可及。浴缸内及湿区暂不增灯。'),
    ('下游施工条件','保留管井查漏条件。排水与渗漏详见水电 V7.2 第 85–91 页，测完再定施工封板。')]),
}

def height(record):
    if record.get('heightLabel'):
        return record['heightLabel']
    if record.get('z'):
        return 'H'+str(record['z'])
    return '待复尺'

REGION_ACTION = {
    7:('S02 厨房三键','左键水槽吊灯，中键通道与水槽筒灯，右键岛台顶灯。切配柜底由 K 单控。',
       '31 岛台下只留线','柜内检修侧 H820 试位。台面尺寸、灯下净高与吊灯节点见第 39 页。'),
    8:('07 餐吊双控','厨房 S14 主控，客厅 S04.4 副控。S03.3 管环槽，S03.4 管客厅主灯。',
       '茶吧灯带独立','09 走 T 键，灯口高度随层板。与 RO 和管线机的立面接口见第 19 页。'),
    9:('10、11、12 分别点亮','从沙发、电视与通道边看反射。S04 前三键分别开这三组。',
       '旧灯孔优先复尺','第 21 页查原孔取舍，第 27 页查 28 四角驱动与更换空间。'),
    10:('S05 左墙，两种起尺面','距地台前沿 205，地台上 1300。量客厅地面时，中心标高是 1420。',
        '14、M4 和 M5 分开','踏步带右端能检修。客厅电帘和外窗百叶各有电源端，详见第 40、43 页。'),
    11:('S06 与 S04 相邻','面对洗烘柜南端，左起 120 是干区开关，左起 240 是客厅开关。',
        '机门朝西','干区开关分别控制 15A/B 与 16。餐厅侧封板及两个底盒见第 19 页。'),
    12:('厕位灯和浴霸分别操作','S07 第一键控制 18B，第二键留空。次卫浴霸 BH02 用设备原厂面板。',
        '确认成品顶后再放样','机型外框、吊顶龙骨、排风和检修走向一起复核。第 38 页记录实测。'),
    15:('S13 在洞洞板侧','靠入口内侧固定安装面试位，门磁与手动键都只控制库灯 21。',
        '设备照常供电','光猫、路由器和中枢取自常电。洞洞板、层板、门扇碰撞见第 40 页。'),
    17:('外盆灯分两组','S10.2 管 24A/B，S12.2 管柜下 25。A6 只联动 25。',
        '32 隔墙出线','随镜柜与灯槽复尺，当前只留线。既有给排水、检修格位置一起复核。'),
    18:('内卫照明','S12.1 管 26A 厕位灯，淋浴由 BH01 照亮。浴霸使用原厂面板。',
        '浴缸与管井','27 仅干侧空管。主卫排水和渗漏待核记录在水电册第 85–91 页。'),
}

def region(book,n):
    bounds,codes,switches,notes=REGIONS[n]
    inventory=members(codes)+[BY_ID[s] for s in switches.split()]
    extras={7:('G',),10:('M4','M5'),11:('A3',),15:('A4','HUB'),17:('A6',)}
    overlay=[BY_ID[s] for s in extras.get(n,())]
    origin,datum=detail.DATUM[n]
    open_chapter(book,n,'局部原点 O：'+datum+'。尺寸 mm，H 自对应完成面量。')
    front.section(book,39,132,'平面放大','顺着尺寸线量到灯心或面板中心',689)
    front.section(book,712,132,'放线坐标','X 向东 · Y 向南',1154)
    detail.plan_detail(book,n,bounds,inventory+overlay)
    def position_info(record):
        if record['category']=='灯具':
            return f'{record["control"]} · {record["cct"]} K'
        if record['category']=='灯带':
            return f'净长 {record["length"]:g} · {record["control"]}'
        if record['id']=='S05':
            return '地台 H1300 / 客厅 H1420'
        if record['category']=='浴霸':
            return '顶装 · 实物开孔'
        return height(record)
    rows=[]
    for r in inventory+overlay:
        name=LIGHT_NAMES.get(r.get('group',r['id'])) or DEVICE_NAMES.get(r['id'],r['name'])
        rows.append((r['id'].upper(),name,f'{r["x"]-origin[0]:g}',f'{r["y"]-origin[1]:g}',position_info(r)))
    step=20
    book.table(712,149,[53,111,62,65,151],('点号','用途','X','Y','按键、色温或标高'),rows,step=step,size=10.45)
    y=149+step*(len(rows)+1)+26
    for title,content in notes:
        book.t(712,y,title,13,TEAL,bold=True)
        y=book.paragraph(712,y+19,content,442,11.5,16.5)+12
    h1,t1,h2,t2=REGION_ACTION[n]
    book.band(39,716,650,62,h1,t1)
    book.band(712,716,442,62,h2,t2,amber=True)
    assert y-12<716,(n,y)

def switch_rows(book,n,ids):
    records=controls_at(ids)
    open_chapter(book,n,'原点 X0 取主卧西墙室内面，Y0 取厨房北墙室内面。开关标高量完成地面至面板中心。')
    anchors={
        'S01':'由入户北侧完成面向南 380',
        'S02':'沿用原厨房入口固定端面',
        'S03':'由厨房南分界向南 300',
        'S04':'面对洗烘南端由左干区边量 240',
        'S05':'由地台北侧前沿向窗 205',
        'S06':'面对洗烘南端由左干区边量 120',
        'S07':'从盆背墙向东 430，盆北端外 130',
        'S08':'门套北侧外约 180，避空调面板',
        'S09':'北柜东端固定面，距北端 275',
        'S10':'背墙北面，离西端 150，避 H1100 半墙与帘轨',
        'S11':'面对床头，从床头左沿外量 130',
        'S12':'从门洞东沿向东约 140',
        'S13':'入口内侧暂取 105，按洞洞板固定面复尺',
        'S14':'距厨房返墙东端 80，与 S02 分盒',
    }
    y=165
    for r in records:
        rid=r['id']
        _,where,_,keys,kind,_=light.swlist[int(rid[1:])-1]
        book.box(40,y,1111,58,PALE)
        book.t(52,y+22,rid+'  '+where,15,TEAL)
        h=f'X{r["x"]:g}  Y{r["y"]:g}  H{r["z"]:g}'
        if rid=='S05':
            h+='（客厅）'
        book.t(52,y+44,h,12,TEXT)
        book.t(306,y+21,keys,14,INK)
        book.paragraph(306,y+44,kind+'。'+anchors[rid]+'。',826,13,16)
        y+=68
    extra={
        22:('面板和完成面','S05 以地台面为 H1300，换算客厅完成面 H1420。S14 为厨房另设餐吊主控，避开门边及设备检修范围。K 与 T 各自控制柜下用灯。'),
        23:('无线贴键及柜内安装','F01 沙发侧、F02 床头侧首装，F03 电竞桌可后加。S13 洞洞板侧表中为预排，柜体先打样。J3 控制输入与 R23 分开。')
    }[n]
    book.block(40,733,*extra,1104)

def circuit_table(book,n,groupids):
    rows=[]
    circuits={group:line for line,groups in light._BRANCHES.items() for group in groups}
    for i in groupids:
        group=light.g[i]
        records=members(f'{i:02}')
        tag=f'{i:02}'
        if i in (18,26):
            tag=records[0]['id'].upper()
        qty=f'{len(light.pts[i])} 套' if i in light.pts else f'{sum(r["length"] for r in records)/1000:g} m'
        rows.append((tag,circuits[i],group[1],qty,group[5].replace('H150 至','H1500 至')))
    open_chapter(book,n,'Q 为受控灯线或驱动输出标识。浴霸和未接入的灯线预留独立列出，电工按实际设备核定。')
    book.table(40,165,[64,68,200,82,697],('灯组','分路','控制端','用量','去向与协调点'),rows,step=33,size=12.5)
    if n==25:
        book.block(40,727,'两处浴霸与预留线','BH02 与 BH01 按原厂设备要求做电源、控制和排风。31（岛台柜下）与 32（主卫隔墙）只留线；27 保留空管及牵引线。',1105)
    else:
        book.block(40,630,'餐吊 07 与水槽吊灯 30','07 属客餐照明 L2，控制端 S14 在厨房内，底盒和回线单独标识。30 属厨房 L1，由厨房 S02 第 1 键操作。',1105)

def paired_sections(book,n,subtitle,sections):
    open_chapter(book,n,subtitle)
    ypos=[185,185]
    for i,(heading,description) in enumerate(sections):
        column=i%2
        x=40 if column==0 else 613
        y=ypos[column]
        book.box(x,y-21,538,34,PALE)
        book.heading(x+11,y+2,heading)
        ypos[column]=book.paragraph(x+11,y+39,description,512,14,23)+28
    assert max(ypos)<780

def drivers(book):
    open_chapter(book,27,'8 个灯带组，发光净长 26.97 m。W/m 与电源为设计参考，旧灯槽先实测。')
    guides={
      2:('D02','展示上柜','墙口 H1500，柜内 H1380'),
      6:('D06','备餐上柜左延格','墙口 H1800，下引至 H1500'),
      9:('D09','茶吧上柜可拆干格','沿柜左 1200 预排，随层板'),
      14:('D14','地台右侧可拆板','右端低压，客厅 H80'),
      23:('D23','床架外侧可抽换处','原 C 常电，两侧分送'),
      25:('D25','外盆相邻干格','H250，避水口与溅水'),
      28:('D28A-D','旧槽旁可检修位','四角分段，四边中点分隔'),
      29:('D29','衣帽东柜 J3 旁干格','北柜 460、东柜 1660，分别送电')}
    rows=[]
    for i,spec in guides.items():
        amount=sum(r['length'] for r in members(f'{i:02}'))/1000
        watts=light.g[i][3]
        rows.append((f'{i:02}',spec[0],f'{amount:g}',f'{watts:g}',f'{amount*watts:.2f}',spec[1],spec[2]))
    book.table(40,164,[66,100,90,100,101,225,429],('组','驱动','净长 m','W/m','负载 W','检修位置','安装锚点'),rows,step=35)
    book.heading(40,518,'28 原环槽  /  四角分送')
    for x,y,label in ((93,553,'D28A'),(467,553,'D28B'),(467,704,'D28C'),(93,704,'D28D')):
        book.circle((x,y),7,TEAL)
        book.t(x,y-13,label,13,TEXT,'center')
    for a,b in (((100,553),(460,553)),((467,560),(467,697)),((460,704),(100,704)),((93,697),(93,560))):
        book.line(a,b,AMBER,2,True)
    book.t(280,627,'短边 2570  /  长边 5600',16,TEAL,'center')
    book.t(280,651,'每角发光约 4.085 m',14,TEXT,'center')
    y=book.block(620,525,'先验旧槽，再选驱动','沿用原槽时，先记录电压、色温、暗段、遮光深度及取换路径。更新时核分段长度、压降及输入总负载。',518)
    book.block(620,y,'31 和 32 的工程边界','两处只留线，套管及线端可检修。待选灯带以后再核驱动位置、发光和供电方式。',518)

def signal_page(book,n,bounds,ids,switches,relationship,notes):
    open_chapter(book,n,'实线为灯组关系，紫虚线为控制信号。平面用于找端点，接线与敷管以型号和现场复核为准。')
    signals=[]
    for _,num,path in light._SIGNAL_LINES:
        if num in relationship:
            match=next((item for item in INDEX['paths'] if f'{num:02}' in item['groups']),None) if isinstance(num,int) else None
            signals.append({'pts': [light._mm(p) for p in path], 'color':'#70569D' if not isinstance(num,int) else (match or {'color':'#266355'})['color'], 'signal':not isinstance(num,int)})
    book.plan(bounds,(40,160,680,590),members(ids)+controls_at(switches),signals,furniture=True,zoom=True,draft=True)
    y=188
    for title,desc in notes:
        y=book.block(744,y,title,desc)
    anchors={
        33: ('现场找线','S01 → 01 / 02；S02 → 30 / 03＋04 / 05；K → 06；T → 09；S14 → 07。',37),
        34: ('现场找线','S03.3 → 28；S04.1–3 → 10 / 11 / 12；S05 → 13 / 14。M4、M5 独立取电。',40),
        35: ('现场找线','S06 → 15A/B / 16；S07 → 18B；S08 → 19；S13 → 21。浴霸照明走原厂。',41),
        36: ('现场找线','J3 → 20 / 22 / 24 / 29；R23 → 23；S12 → 26A / 25。32 只留线。',26),
    }
    title,body,target=anchors[n]
    book.box(741,566,411,108,PALE,RULE)
    book.heading(754,591,title)
    book.paragraph(754,617,body,381,12.5,19)
    book.t(744,711,f'查看对应节点 › 第 {target} 页',13,TEAL)
    book.links.append((n-1,pdf.Rect(740,690,940,719),target))

def supplement_checks(book):
    open_chapter(book,38,'本页记录 新增及移位的定位复尺。旧复尺表仍在第 32 页，实际测量用毫米。')
    checks=[
        ('S14', '厨房返墙可装净宽与门边', '中心距东端 80，H1450', '确认底盒、设备检修、与 S02 错位'),
        ('S04.4','客厅面板与主控配对','S04 H1300','核本地/断网操作、状态反馈和空调面板'),
        ('S05','阳台左墙、地台和帘堆','205，地台 H1300','同量地台和客厅基准及面板净空'),
        ('S13','洞洞板侧固定安装面','暂入内 105，H1150','核排孔、柜门、层板和检修前方空间'),
        ('30','吊灯与水槽、龙头','两盏筒灯间中点','记录盆轴、灯罩径、喷水和站位'),
        ('31','岛台留线出口与抽换空间','柜内暂 H820','核设备、板厚及侧格检修路线'),
        ('32','主卫外盆隔墙线口','镜柜立面定 H','核给排水及灯槽干侧出线'),
        ('BH','两处浴霸型号与开孔','沿原淋浴区协调','记录风管、龙骨、检修及原厂面板'),
    ]
    book.table(40,163,[60,239,233,103,476],('编号','实测对象','预排','实测 mm','复核条件'),
               [(a,b,c,'',d) for a,b,c,d in checks],step=36,size=12.5)
    for i, (ident,*_) in enumerate(checks):
        field=pdf.Widget()
        field.field_type=pdf.PDF_WIDGET_TYPE_TEXT
        field.field_name='v5_check_'+ident.replace('.','_')
        field.rect=pdf.Rect(577,204+36*i,667,230+36*i)
        field.field_value=''
        field.text_font='Helv'
        field.text_fontsize=10
        field.fill_color=color('E8F5F0')
        field.border_color=color(RULE)
        book.p.add_widget(field)
    y=book.block(40,531,'订货数量和比价口径','14 个固定面板位置、2 个首装无线键及 1 个选配键。新增 S14、S04 四键组合与两处浴霸按选样询价。原有面板、旧孔和原环槽可复用时先扣除。',1107)
    book.block(40,y,'签认','电工、木作和吊顶依据同一套完成面确认底盒、开孔及检修条件。旧价格表留在 V4 档案，采购以实际型号报价。',1107)

def full_book():
    original=pdf.open(ORIGINAL)
    book=StudioBook(TITLE,COUNT,TOC,VERSION)
    pending=[]
    for n in range(1,COUNT+1):
        if n in KEPT:
            copy_old(book,original,n,pending)
            continue
        if n in REGIONS:
            region(book,n)
            continue
        if n==1:
            open_chapter(book,n,f'长沙  /  万科金色梦想 2103  ·  中古风住宅  ·  米家控制  ·  A3 横向  ·  共 {COUNT} 页')
            front.cover(book)
        elif n==2:
            open_chapter(book,n,'编号对应灯组。筒灯为绿圆点，主灯和吊灯为叉圆，灯带为橙线。')
            front.lights(book)
        elif n==3:
            open_chapter(book,n,'按图找固定墙键与无线键，再到右侧查各键对应的灯组。')
            front.switches(book)
        elif n==4:
            open_chapter(book,n,'A 是感应器，M 是窗帘电源，W 是水浸探头。各点包含安装侧和测试动作。')
            front.sensors(book)
        elif n==5:
            open_chapter(book,n,'从玄关与厨房交界的配电箱看四条照明分路。路径用于协调走向。')
            front.circuits(book)
        elif n==19:
            open_chapter(book,n,'墙角、柜端和完成面为起尺位置。沙发墙高位 A 撤销，低位 B 见水电 V7.2 第 30 页。')
            detail.elevations(book)
        elif n in (22,23):
            switch_rows(book,n,'S01 S02 S14 S03 S04 S05 S06 S07' if n==22 else 'S08 S09 S10 S11 S12 S13')
        elif n in (24,25):
            numbers=(1,2,3,4,5,6,7,9,10,11,12,30) if n==24 else (13,14,15,16,18,19,20,21,22,23,24,25,26,28,29)
            circuit_table(book,n,numbers)
        elif n==26:
            open_chapter(book,n,'按键、控制模块和灯组的功能关系。设备接线及兼容情况按选样复核。')
            detail.control_flows(book)
        elif n==27:
            drivers(book)
        elif n==28:
            open_chapter(book,n,'32 套灯具、8 组灯带另加两处浴霸。几何规格与所选设备同验。')
            front.inventory(book)
        elif n==29:
            open_chapter(book,n,'与 Demo 的 12 个场景逐项对应。表中编号为灯组，触发条件另看第 42 页。')
            detail.scenes(book)
        elif n==30:
            open_chapter(book,n,'光纤、路由器与中枢集中在 800 库。网络和照明各按对应图纸验收。')
            front.network(book)
        elif n==31:
            paired_sections(book,n,'按区试灯与通行，记录安装方、电工、吊顶、定制和用户的交接结果。',[
                ('玄关和厨房试光','关门、开门、站镜前各试一次。厨房分别点亮 30、03＋04、05 和 06，核工作台影子、吊灯灯罩、龙头及风管。'),
                ('客餐厅与屏幕','两处操作 07，看开关反馈。桌椅归位后试坐，检查吊灯视线。电视亮屏和熄屏均试 11、12 和环槽。'),
                ('阳台与过道','晚间走踏步。S05 从左墙可触及、无挡帘；取消 15C 后试滚筒装卸，过道两灯和盆上灯照明须达到使用要求。'),
                ('两卫灯和浴霸','厕位灯和浴霸照明分别试。检查浴霸原厂面板、排风、检修与所需保护，先完成设备验收再封板。'),
                ('衣帽和主卧多控','门口、床头各试 22，从衣帽两端各试 20。分别按 23 与 29，检查投影光路和衣柜区暗处。'),
                ('800 库检修','关门测网络与本地控制。开门、合门和检修模式测试 21，手能操作 S13，洞洞板上挂件不盖住面板。'),
                ('线路、标识和交接','逐回路编号并记录照片。31、32 在可检修位置封端并标识，水电待复尺及已撤销点不得混入现行施工。'),
                ('外网与恢复','按设备能力测试断外网、恢复供电和反馈。记录厨房主控的本地手动、智能副控依赖以及撤销动作。'),
            ])
        elif n in (33,34,35,36):
            args={
                33:((3690,-270,8030,4830),'01 02 03 04 05 06 07 09 30 31','S01 S02 S03 S04 S14 K T',(1,2,3,4,5,6,7,30,'K','T','s4'),[
                    ('S02 三键分组','30 单控，03 与 04 同键，05 单控。06 保留 K，31 只留线。'),
                    ('餐吊两处控制','S14 厨房端为有线主控；S04 第 4 键从客厅发出联动指令。'),
                    ('原 08 撤销','餐区东墙 S03 留 28 和客厅 10 副控。茶吧 T 仍连 R09。')]),
                34:((4140,2290,7920,12050),'10 11 12 13 14 28','S03 S04 S05 F01',(10,11,12,13,14,28),[
                    ('S04 客厅端','原三组灯独立控制，第四键的餐吊副控见第 33 页。'),
                    ('S05 阳台左墙','两键对 13 和 14，中心地台上 1300。D14 在踏步右侧检修。'),
                    ('28 环槽','四段同控，发光位置以原槽复尺。低压和驱动见第 27 页。')]),
                35:((110,1070,4910,6270),'15 16 18 19 21 BH02','S06 S07 S08 S13 F03',(15,16,18,19,21),[
                    ('干区和洗烘','S06 两键尾线分别至通道 15A/B、镜上 16。17 和 15C 取消。'),
                    ('次卫和电竞','S07 对厕位 18B，淋浴接浴霸原厂控制。S08 对电竞主灯 19。'),
                    ('800 库','S13 在洞洞板侧固定面，S13 与门磁都只操作 21。')]),
                36:((-350,4990,4970,12380),'20 22 23 24 25 26 29 32 BH01','S09 S10 S11 S12 J3 R23 F02',(20,22,23,24,25,26,29,'s9','s10','s11','c'),[
                    ('J3 四组分开','S09、S10、S11 到 J3，控制分组 20、22、24、29。'),
                    ('床下供电独立','S11 另一键到 R23，原 C 插座常电。外盆 32 只留线。'),
                    ('主卫与外盆','S12 仍控 26A 与 25。原 26B 改 BH01，按原厂面板操作。')]),
            }[n]
            signal_page(book,n,*args)
        elif n==37:
            open_chapter(book,n,'按键图以正视方向与功能顺序阅读。图形用于交底，实际外框按样品。')
            detail.switch_faces(book)
        elif n==38:
            supplement_checks(book)
        elif n==39:
            open_chapter(book,n,'水槽两筒灯与吊灯同轴，柜下装饰灯 31 只留线。标注明确的尺寸为预排。')
            point=book.plan((3920,365,6740,2470),(108,196,581,303),
                            members('03 04 05 30 31')+controls_at('S02 S14'),furniture=True,zoom=True,draft=True)
            detail.chain(book,point,4560,('04a','30','04b'),82,'y')
            y=book.block(729,179,'04A、30、04B 共用 X4560',
                         '从厨房北墙完成面向南依次为 750、1150、1550。吊灯到两筒灯各 400，盆轴按水电图及实物核。',416)
            y=book.block(729,y,'吊灯先验灯罩、龙头和站位',
                         '沿用 30 的预排吊点。灯罩尺寸和下缘高到场试挂确认。S02 第 1 键控制 30；第 2 键控 03＋04。',416)
            book.block(729,y,'31 柜内检修侧',
                       '模型坐标 X6440、Y2200，H820 为预排。随柜体定侧板、板厚和驱动检修。',416)
            detail.sink_section(book)
        elif n==40:
            open_chapter(book,n,'S05 使用地台完成面。S13 与外盆留线随柜体和镜柜深化。')
            detail.wet_and_platform_details(book)
        elif n==41:
            open_chapter(book,n,'按面板编号逐键验收。已撤销的灯组不会出现在现行功能键。')
            detail.other_switch_faces(book)
        elif n==42:
            open_chapter(book,n,'传感器范围、无线键功能及异常状态在入住前逐项实测。')
            detail.sensor_checks(book)
        elif n==43:
            open_chapter(book,n,'按设备分辨安装点、供电条件、智能平台和实际操作。')
            detail.smart_devices(book)
        elif n==44:
            open_chapter(book,n,'逐区交底时从这里追溯本册纳入的设计决定、待核点和图页。')
            detail.revisions(book)
        else:
            raise AssertionError(n)
    book.links.extend(pending)
    book.finish(DEST)
    assert len(original)==38

def embed_document():
    path=SOURCE/'docs.json'
    old=json.loads(path.read_text())
    detail={'name':DEST.stem,'count':COUNT,'data':base64.b64encode(DEST.read_bytes()).decode()}
    path.write_text(json.dumps({key:old[key] for key in ('图纸','V7')}|{'详照':detail},
                               ensure_ascii=False,separators=(',',':')))

if __name__=='__main__':
    full_book()
    embed_document()
    with pdf.open(DEST) as document:
        assert len(document)==COUNT and len(document.get_toc())==COUNT
        assert sum(len(list(p.widgets())) for p in document)==21
        for page in document:
            for link in page.get_links():
                if link['kind']==pdf.LINK_GOTO:
                    assert 0<=link['page']<COUNT
        whole=' '.join(''.join(page.get_text() for page in document).split())
        assert 'S14' in whole and 'BH01' in whole and '26.97 m' in whole
        print(DEST,len(document),sum(len(p.get_links()) for p in document),'links and 21 fillable fields')
