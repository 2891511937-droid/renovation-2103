"""Build the single detailed lighting book and update the drawings inside the V3 demo."""
import base64
import json

import pymupdf as pdf

from draw import (ALL, AMBER, BLUE, BY_ID, FONT, INDEX, INK, PALE, POINTS, RECORDS,
                  ROOT, RULE, SOURCE, SWITCHES, TEAL, TEXT, Book, color,
                  controls_at, draw_controls, draw_lights, light, members, switch_table)

TITLE = '照明详细图集'
DEST = ROOT / '图纸' / '2103-全屋照明详细图集-V5.pdf'
ORIGINAL = ROOT / '图纸' / '2103-米家智能照明施工图集-V4-开关优化版.pdf'
NAMES = [
    '施工读图目录', '全屋灯位总图', '全屋开关与动线', '感应、窗帘与安全', '照明分路与主干',
    '玄关与展示柜', '厨房、水槽与岛台', '餐桌、过渡区与茶吧', '客厅与原有灯槽', '阳台与地台',
    '洗烘与次卫干区', '次卫湿区', '双人电竞房', '衣帽间与梳妆台', '800 库与网络层板',
    '主卧与床下', '主卫外盆与隔墙', '主卫淋浴与浴缸', '玄关、茶吧与洗烘立面', '床头与投影光路',
    '餐吊剖面、灯槽与原灯孔', '开关定位表 A', '开关定位表 B', '灯控线表 A', '灯控线表 B',
    '餐吊双控、零火开关与 J3', '灯带驱动及检修', '灯具与材料统计', '米家场景与测试', '设备接入与家庭网络',
    '试光、检修与验收', '现场复尺填写表', '玄关、厨房和餐厅控制关系', '客厅和阳台控制关系',
    '次卫、电竞与 800 库控制关系', '主卧套区与多控关系', '玄关与餐客按键详图', '点位增补复尺与采购核对',
    '水槽吊灯与岛台留线节点', '阳台、800 库与主卫隔墙节点',
]
KEPT = {6,13,14,16,20,21,32}
# Keep all established regional page numbers. The final two pages are new details.
TOC = list(enumerate(NAMES, 1))
BY_NUMBER = dict(TOC)

def pages_table(book, x, y, numbers, spacing=49):
    for n in numbers:
        book.box(x,y,340,spacing-5,PALE,RULE)
        book.t(x+12,y+spacing*.59,BY_NUMBER[n],15,TEAL)
        book.t(x+323,y+spacing*.59,str(n)+' ›',15,TEAL,'right')
        book.links.append((book.p.number,pdf.Rect(x,y,x+340,y+spacing-5),n))
        y += spacing

def open_chapter(book, n, subtitle):
    assert len(book.doc) == n - 1, (n,len(book.doc))
    book.page(BY_NUMBER[n], subtitle)
    if n != 1:
        book.links.append((n-1,pdf.Rect(760,785,915,828),2))
        book.t(908,814,'全屋灯位总图',12,TEAL,'right')

def copy_old(book, original, n, pending):
    assert len(book.doc)==n-1
    source = original[n-1]
    book.doc.insert_pdf(original,from_page=n-1,to_page=n-1,links=False,widgets=True,final=0)
    page=book.doc[-1]
    # Replace the short version labels in the margin; retain the detailed drawings and live form.
    flag=pdf.Rect(33,18,426,33)
    page.add_redact_annot(flag,fill=(1,1,1))
    # Text only: neither the top rule/geometry nor widgets are affected.
    page.apply_redactions(images=0,graphics=0,text=0)
    page.insert_font(fontname='cn',fontbuffer=FONT.buffer)
    page.insert_text((35,30),'万科金色梦想 2103  /  照明详细图集 V5  /  原详图沿用',fontname='cn',fontsize=11,color=color(TEAL))
    # The old navigation rectangles are re-anchored after all pages exist.
    for link in source.get_links():
        if link['kind'] == pdf.LINK_GOTO and 0<=link['page']<38:
            pending.append((n-1,link['from'],link['page']+1))
        elif link['kind'] == pdf.LINK_URI:
            page.insert_link(dict(kind=pdf.LINK_URI,**{'from':link['from']},uri=link['uri']))
    old_footer=[r for r in page.search_for(f'{n:02d} / 38') if r.y0>795]
    for hit in old_footer:
        zone=pdf.Rect(hit.x0-2, hit.y0-.5,hit.x1+4,hit.y1+.6)
        page.add_redact_annot(zone,fill=(1,1,1))
        page.apply_redactions(images=0,graphics=0,text=0)
        page.insert_text((hit.x0,hit.y1-1.5),f'{n:02d} / 40',fontname='cn',fontsize=9,color=color(INK))

def copy_new(book, source, source_n, n, subtitle):
    open_chapter(book,n,subtitle)
    # Reuse the verified V5 layout body while replacing its header and navigation.
    body=pdf.Rect(31,149,1163,778)
    book.p.show_pdf_page(body,source,source_n-1,clip=body)
    if n==2:
        for row,target in enumerate((7,8,10,13,14,17,28)):
            book.links.append((n-1,pdf.Rect(741,199+49*row,1081,241+49*row),target))

REGIONS = {
7: ((3830,-330,6940,2410),'03 04 05 06 30 31','S02 S14 K',[
    ('水槽两灯与单吊','04A、04B 同轴 X4560，Y750 与 Y1550。吊灯 30 在 Y1150，中点到两筒灯各 400。'),
    ('从厨房内角放线','以烟灶墙和水槽侧墙完成面交点为局部 O，约 X4010、Y0。水槽台深 700，灯心相对 O 往东 550。通道灯 X5335、岛台灯 X6190。'),
    ('柜下及岛台留线','06 保留 K 独立控制，柜底发光段 560。31 在岛台柜内检修侧留线，H820 为预排。第 39 页有立面。'),
    ('三个实体键','① 30；② 03＋04；③ 05。厨房内 S14 专控餐桌 07，底盒定位与燃气检修空间同验。')]),
8: ((4270,2110,8050,5650),'07 09','S03 S04 S14 T',[
    ('07 圆桌与吊盘同轴','圆桌直径 900，灯心 X6035、Y2900，较厨房南分界向客厅 700。桌高试取 750，灯罩下缘高出台面 700-800。'),
    ('吊点固定与走道','门厅、岛台与餐桌协调时先放桌边。岛台和圆桌之间的窄缝保留，主通道从东侧走。吊盘与吊点固定按实物。'),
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
    ('设备层板与光纤','右侧设备层板原约 820 × 350、H1350，F/N 面板 H1550。弱电设备使用常电，网络接口尺寸见水电 V7 第 64-66 页。')]),
17: ((2495,7240,4880,9670),'24 25 32','S10 S12',[
    ('24 两灯对盆与通道','同轴 X3680，Y8340 与 8900，相距 560。保留台盆前照度，实测镜柜出挑和水点。'),
    ('25 外盆柜下面','靠外盆柜前内收，光口向下。灯口 H250，长约 800。D25 设相邻干格，A6 只控制这一组。'),
    ('新增 32 隔墙留线','在外盆背墙南侧干面，预排 X3680、Y8000；高度等镜柜和灯带槽确认。只留灯线，封端可检修，J3 保留现有四路。'),
    ('门边和半墙限制','S10 位于背墙北侧，S12 留在主卫门外。半墙 H1100 不装 H1300 面板。新线先核龙头和原给排水。')]),
18: ((2840,8780,4940,12260),'26 27 BH01','S12',[
    ('26A 与 BH01','厕位 26A 保留，X3800、Y9990。原 26B 改浴霸 BH01，暂沿原灯心 X3800、Y10680。两点相距 690。'),
    ('原厂控制与检修','S12 第一键管厕位 26A，第二键管干区柜下 25。浴霸另按机型确定控制、电源、排风与成品吊顶。'),
    ('浴缸 27','沿用干侧空管与牵引线，检修边可及。浴缸内及湿区暂不增灯。'),
    ('下游施工条件','保留管井查漏条件。排水与渗漏详见水电 V7 第 85-91 页，测完再定施工封板。')]),
}

def height(record):
    if record.get('heightLabel'):
        return record['heightLabel']
    if record.get('z'):
        return 'H'+str(record['z'])
    return '待复尺'

def region(book,n):
    bounds,codes,switches,notes=REGIONS[n]
    inventory=members(codes)+[BY_ID[s] for s in switches.split()]
    overlay=[]
    if n in (10,11,12,15,17,18):
        overlay=[r for r in RECORDS if r['id'] in {
            10:('M4','M5'), 11:('A3',), 12:(),15:('A4','HUB'),17:('A6',),18:()
        }[n]]
    open_chapter(book,n,'尺寸以毫米计。X 向东，Y 向南，H 量完成面。坐标表和局部放线说明交叉核对。')
    book.plan(bounds,(39,157,664,606),inventory+overlay,furniture=True,zoom=True)
    y=184
    for title,content in notes:
        book.heading(724,y,title)
        y=book.paragraph(724,y+22,content,422,12.8,18.7)+19
    y+=2
    widths=[64,70,70,221]
    rows=[(r['id'].upper(),round(r['x']),round(r['y']),height(r)) for r in inventory]
    assert y+18*(len(rows)+1)<778,(n,y,len(rows))
    book.table(724,y,widths,('编号','X','Y','标高或安装'),rows,step=18,size=11)

def switch_rows(book,n,ids):
    records=controls_at(ids)
    open_chapter(book,n,'原点 X0 取主卧西墙室内面，Y0 取厨房北墙室内面。开关标高量完成地面至面板中心。')
    y=165
    for r in records:
        rid=r['id']
        _,where,offset,keys,kind,note=light.swlist[int(rid[1:])-1]
        book.box(40,y,1111,58,PALE)
        book.t(52,y+22,rid+'  '+where,15,TEAL)
        h=f'X{r["x"]:g}  Y{r["y"]:g}  H{r["z"]:g}'
        book.t(52,y+44,h,12,TEXT)
        book.t(306,y+21,keys,14,INK)
        book.paragraph(306,y+44,kind+'。'+offset+'。'+note,826,12.5,15)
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
        rows.append((tag,circuits[i],group[1],qty,group[5]))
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

def key_card(book,x,y,width,title,labs):
    book.heading(x,y,title)
    for index,label in enumerate(labs):
        top=y+17+index*51
        book.box(x,top,width,42,PALE,RULE)
        book.t(x+10,top+27,label,14,TEXT)

def side_view(book,x,y,width,title,datum_text,marks):
    """A local elevation with actual H-value dimension lines; X positions are diagrammatic."""
    book.heading(x,y,title)
    book.t(x,y+24,datum_text,12,TEXT)
    left=x+46
    top=y+60
    bottom=y+267
    book.box(left,top,width-66,bottom-top,'F8FAFB',RULE)
    book.line((left-11,bottom),(x+width-10,bottom),INK,1.5)
    book.t(left,bottom+19,'完成面 0',11,TEXT)
    for frac,h,label in marks:
        px=left+(width-66)*frac
        py=bottom-h*.105
        book.line((px,py),(px,bottom),TEAL,1,True)
        book.circle((px,py),4,BLUE)
        book.t(px+8,py-9,label,12,TEAL)
        book.t(px+8,(py+bottom)/2,'H'+str(h),12,TEXT)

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
    book.plan(bounds,(40,160,680,590),members(ids)+controls_at(switches),signals,furniture=True,zoom=True)
    y=188
    for title,desc in notes:
        y=book.block(744,y,title,desc)

def supplement_checks(book):
    open_chapter(book,38,'本页记录 V5 新移动和增加的位置。旧复尺表仍在第 32 页，实际测量用毫米。')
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
    book.block(40,y,'签认','电工、木作和吊顶依据同一套完成面确认底盒、开孔及检修条件。旧价格表留在 V4 档案，V5 采购以实际型号报价。',1107)

def full_book():
    short_light=draw_lights().doc
    short_control=draw_controls().doc
    original=pdf.open(ORIGINAL)
    book=Book(TITLE,40,TOC)
    pending=[]
    for n in range(1,41):
        if n in KEPT:
            copy_old(book,original,n,pending)
            continue
        if n in REGIONS:
            region(book,n)
            continue
        if n==1:
            open_chapter(book,n,'独立照明分册  ·  安装与开关控制共 40 页  ·  水电详图另册查阅')
            book.heading(40,185,'按专业工序查阅')
            pages_table(book,40,207,[2,3,4,5,19,20,21,24,25,26,27,28,30],42)
            book.heading(426,185,'按空间查阅')
            pages_table(book,426,207,[6,7,8,9,10,11,12,13,14,15,16,17,18],42)
            book.heading(812,185,'深化与交付')
            pages_table(book,812,207,[22,23,29,31,32,33,34,35,36,37,38,39,40],42)
            book.t(40,769,'插座、网络、给排水见独立水电 V7。',13,TEXT)
        elif n==2:
            open_chapter(book,n,'全屋灯位与灯线预留  ·  灯具数量与选样见第 28 页')
            book.plan(ALL,(39,158,679,591),POINTS)
            book.heading(741,182,'灯位与分区')
            pages_table(book,741,198,(7,8,9,10,11,12,15,17,18,28))
            book.t(741,731,'圆点为灯位，实线为灯带，方框为浴霸或预留。',13,TEXT)
        elif n==3:
            open_chapter(book,n,'开关统一编号，完整按键及坐标见 22-23、37 页。')
            book.plan(ALL,(39,158,679,591),SWITCHES)
            pages_table(book,741,184,(22,23,26,33,34,35,36,37,40))
            book.block(741,660,'本次新增和移位','厨房新增 S14，阳台 S05 移至左墙，800 库 S13 移到洞洞板一侧。')
        elif n==4:
            open_chapter(book,n,'A 感应、M 窗帘、W 水浸分别编号。A3 原灯控动作撤销。')
            rs=[r for r in RECORDS if r['id'] in ('G','HUB','J3') or r['category'] in ('感应','窗帘','水浸')]
            book.plan(ALL,(40,160,647,589),rs)
            book.table(705,164,[75,176,195],('编号','安装区域','动作或状态'),[
              ('A1/A2','入户门框 / 玄关顶','入户、展示分别触发'),
              ('A3','次卫干区','取消原 17 场景动作'),
              ('A4','800 库门框','21 库灯，检修暂停'),
              ('A5/A9','主卧床两侧','23 低位灯'),
              ('A6','主卫外盆前','25 柜下灯'),
              ('A7/A8','衣帽间两端','29 夜路'),
              ('M1-M5','电竞、衣帽、主卧、双帘','供电及窗侧详见水电册'),
              ('W1-W5','厨下、洗烘、茶吧、两盆','水浸报警和通知'),
              ('G','厨房','原燃气报警独立'),
              ('HUB','800 库','常电网关'),
            ],step=33)
            book.block(705,565,'家电、窗帘和安全设备','窗帘端位详见水电 V7 第 41、46、54-57、82-83 页。水浸探头放可取出的低点。浴霸、燃气设备保留原厂及专业验收。',443)
        elif n==5:
            copy_new(book,short_control,5,n,'灯控分路按 L1-L4 划分。走向与设备安装边界以现场交接为准。')
        elif n==19:
            open_chapter(book,n,'正视关系示意。以面板中心为尺寸基准，底盒及多联框按厂家模板复核。')
            side_view(book,40,185,523,'玄关东墙与展示柜','从入户北墙向内量：S01 中心 380；展示柜从柜端左边量 60。',[(.25,1300,'S01'),(.68,1380,'02 灯带')])
            side_view(book,611,185,534,'洗烘柜南端面','面对北方，由左边量：S06 左 120，S04 左 240；空调约左 460。',[(.175,1300,'S06'),(.375,1300,'S04'),(.70,1300,'空调试位')])
            y=book.block(40,515,'茶吧立面尺寸','柜宽 1400，灯带段长 1200，两端各内退 100。柜左起 1200 为灯线试位；台面 H900，灯线与电源、层板分层确认。',527)
            book.block(40,y,'展示柜','柜体地柜 H900，镂空约 360，展示带 140 高。墙口 H1500 转至柜内 H1380，驱动可拆换。',526)
            book.block(611,515,'两块面板分路','S06 对干区，控 15A/B 与 16。S04 对客厅，前三键照明，第 4 键副控餐吊。面板中心距 120，柜内空间按实物复尺。',532)
        elif n in (22,23):
            switch_rows(book,n,'S01 S02 S14 S03 S04 S05 S06 S07' if n==22 else 'S08 S09 S10 S11 S12 S13')
        elif n in (24,25):
            numbers=(1,2,3,4,5,6,7,9,10,11,12,30) if n==24 else (13,14,15,16,18,19,20,21,22,23,24,25,26,28,29)
            circuit_table(book,n,numbers)
        elif n==26:
            paired_sections(book,n,'两处控制同一灯组的关系图说明。配线及端子以设计复核和所选设备接线要求为准。',[
                ('餐吊：厨房有线主控 → 07','厨房内 S14 负责 07 的唯一受控输出，归入 L2。面板 H1450 预排，开关移位后检查现有供电与回线。'),
                ('餐吊：客厅 S04 第四键 → S14','客厅原 S04 增第四键作为智能副控。按实物验样配对、双端状态、断外网及停网关时的基本手动操作。'),
                ('J3 四路输出','保留 R20 衣帽顶灯、R22 主卧主灯、R24 外盆顶灯、R29 衣帽夜路。J3 位于衣帽东柜可检修干格，原中心 H1800。'),
                ('J3 原有输入','S09 从衣帽入口控 20、29。S10 从卧室入口控 22、24、20。S11 床头第一键也控 22。各键输入按原脉冲方案验样。'),
                ('R23 床下与隔墙留线','S11 第二键独立到 R23，原 C 插座常电提供床下灯电源。32 只是隔墙留灯线，31 也是柜内只留线。'),
                ('厨房三键和柜下轻触键','S02 第 2 键合控 03 与 04，03、04 组内灯位分别标识。K 经 R06，T 经 R09，各自独立操作。'),
                ('感应与原厂控制','A3 的点灯动作撤销。两处浴霸从照明组中单列，控制和合规接法使用选定机型原厂要求。'),
                ('验样后确认落地','向安装方交付面板型号、配套网关、逐组灯与驱动、原线路信息及实测安装条件。按适用的 GB 55024-2022 等规范复核。'),
            ])
            book.heading(40,620,'J3 与床下模块  /  相同灯组保留多处操作')
            for xpos, label in ((40,'S09 · 20 / 29'),(295,'S10 · 22 / 24 / 20'),(550,'S11 · 22 / 23')):
                book.box(xpos,647,190,32,PALE)
                book.t(xpos+12,669,label,14,TEAL)
                book.line((xpos+94,680),(xpos+94,708),TEAL,1,True)
            book.box(40,710,660,36,PALE)
            book.t(52,733,'J3 输入 → 20 衣帽 / 22 主卧 / 24 外盆 / 29 夜路',15,TEAL)
            book.line((698,664),(821,664),BLUE,1,True)
            book.box(826,647,322,99,PALE)
            book.t(841,672,'S11 第二键 → R23',15,BLUE)
            book.t(841,698,'原 C 常电 → D23 → 床下 23',13,TEXT)
            book.t(841,724,'R23 和 J3 各自验样',13,TEXT)
        elif n==27:
            drivers(book)
        elif n==28:
            copy_new(book,short_light,8,n,'32 套灯具、8 组灯带另加两处浴霸。几何规格与实际设备确认后才作为采购数量。')
        elif n==29:
            copy_new(book,short_control,6,n,'12 个场景按 V5 灯组模拟。30 当前可手动控制，自动化按现场配置；31、32 不接入。')
        elif n==30:
            paired_sections(book,n,'先保留本地和原厂操作，再按实际型号接入米家。网络和水电详图在独立水电册。',[
                ('800 库网络中心','F 为入户光纤终端，P 为常电，N 为两根六类网线穿出点。光猫、主路由、中枢都使用常电，灯控只管 21。'),
                ('入户与照明','A1、A2 管入户与展示。先试玄关 S01，厨房 S14 和客厅 S04.4 的手动与联动，再配置语音。'),
                ('两组客厅、阳台窗帘','M4 内帘、M5 外百叶分别测试开、合、停及限位。其他窗帘端按 V7，保留本地手动优先。'),
                ('两卫浴霸','BH02 与 BH01 按实际型号验样。取暖、排风、照明和故障操作查原厂说明；不纳入离家自动关灯。'),
                ('净水与安全设备','漏水探头低点可取换，独立报警及通知。燃气报警与阀按原系统，净水、洗烘与排风额外动作逐项验样。'),
                ('影音与生活设备','电视、投影、主机和喂食器保持常供电。观影场景优先只调灯和帘。家庭账户权限交付时核对。'),
            ])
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
            open_chapter(book,n,'按键示意以功能顺序阅读，实际面板方向与外框按样品。')
            key_card(book,40,186,532,'S01 · 玄关双路四键',['左上 · 回家 01＋10','右上 · 长按离家','左下 · 01 入户灯','右下 · 02 展示带'])
            key_card(book,609,186,542,'S04 · 客厅端三路＋餐吊副控',['第 1 键 · 10 客厅主灯','第 2 键 · 11 电视侧','第 3 键 · 12 沙发侧','第 4 键 · 07 餐吊智能副控'])
            key_card(book,40,440,532,'S03 · 餐厅东墙',['第 1、2 键 · 空','第 3 键 · 28 环槽','第 4 键 · 10 客厅主灯副控'])
            key_card(book,609,440,542,'S14 · 厨房内主控',['单键 · 07 餐桌吊灯有线主控'])
            book.block(609,571,'面板组合按实物验样','厨房 S02 独立三键装在原厨房入口端；S14 单键另置。S04 第 4 键可选支持兼容控制的组合，安装前试双端反馈。',537)
        elif n==38:
            supplement_checks(book)
        elif n==39:
            open_chapter(book,n,'北墙与水槽侧墙完成面交点为现场放线基准。图中灯型为协调示意。')
            book.plan((3920,365,6740,2470),(40,160,658,420),members('03 04 05 30 31')+controls_at('S02 S14'),furniture=True,zoom=True)
            y=book.block(732,183,'水槽吊灯以两筒灯中点预排','04A / 30 / 04B 共用 X4560，Y750 / 1150 / 1550，两个中距各 400。对照水电盆轴约 X4365，吊点东偏约 195。',413)
            y=book.block(732,y,'吊灯下缘按实物试挂','优先核龙头高、转动和喷水，以及吊灯罩径与人站位。模型显示为单吊灯示意，现场净高复尺后再定吊线高度。',413)
            book.block(732,y,'岛台下柜内线口','31 预排 X6440、Y2200、H820。与蒸烤区和抽屉避让，线头停在可拆板侧；驱动和接入方式等实物。',413)
            book.table(40,605,[72,150,150,739],('编号','X','Y','放线或开关'),[
                ('04A',4560,750,'水槽筒灯，S02 第二键。'),
                ('30',4560,1150,'独立吊灯，S02 第一键。'),
                ('04B',4560,1550,'水槽筒灯，S02 第二键。'),
                ('31',6440,2200,'岛台下只留灯线 H820 预排。'),
            ],step=32)
        elif n==40:
            open_chapter(book,n,'阳台按地台完成面量 H。800 库和主卫外盆隔墙按柜体及镜柜放样成果修正。')
            side_view(book,40,186,526,'S05 阳台左墙','从地台前沿向外窗量 205，中心定位。',[(.22,1300,'S05 双键')])
            side_view(book,610,186,538,'S13 800 库洞洞板侧','从入口内缘往里暂量 105，取可装固定板。',[(.24,1150,'S13 单键')])
            y=book.block(40,522,'阳台两个标高','地台相对客厅高 120，S05 地台面 H1300＝客厅 H1420；踏步灯口为客厅 H80。先试门帘和手部操作距离。',518)
            book.block(40,y,'主卫 32 外盆隔墙','外盆背墙南干面 X3680、Y8000，留线高度 H 由镜柜与灯槽构造共同给出。避龙头与原管，线头封端检修。',518)
            book.block(610,522,'与暖通、柜门和挂件碰撞检查','S13 和 800 库洞洞板的实际安装面随柜体深化，避开活动板、铰链和层板。主卫隔墙留线的位置不得替代既有 24、25。',528)
        else:
            raise AssertionError(n)
    book.links.extend(pending)
    book.finish(DEST)
    assert len(original)==38

def embed_document():
    path=SOURCE/'docs.json'
    old=json.loads(path.read_text())
    detail={'name':DEST.stem,'count':40,'data':base64.b64encode(DEST.read_bytes()).decode()}
    path.write_text(json.dumps({key:old[key] for key in ('图纸','V7')}|{'详照':detail},
                               ensure_ascii=False,separators=(',',':')))

if __name__=='__main__':
    full_book()
    embed_document()
    with pdf.open(DEST) as document:
        assert len(document)==40 and len(document.get_toc())==40
        assert sum(len(list(p.widgets())) for p in document)==21
        for page in document:
            for link in page.get_links():
                if link['kind']==pdf.LINK_GOTO:
                    assert 0<=link['page']<40
        whole=''.join(page.get_text() for page in document)
        assert 'S14' in whole and 'BH01' in whole and '26.97 m' in whole
        print(DEST,len(document),sum(len(p.get_links()) for p in document),'links and 21 fillable fields')
