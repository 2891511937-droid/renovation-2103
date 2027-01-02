"""Reorder the V7 water drawings so E05 and E17 can be checked together."""
import base64
import json
from pathlib import Path

import pymupdf as fitz

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / '图纸' / '全屋水电图集-V7-含厨下串联详图.pdf'
DEST = ROOT / '图纸' / '全屋水电图集-V7.1-洗烘与茶吧RO联查.pdf'

# Original book page numbers (one-based). The sheet numbers within E05/E17 stay unchanged.
ORDER = [*range(1, 30), *range(67, 75), *range(30, 67), *range(75, 96)]
PAGE = {old: new for new, old in enumerate(ORDER, 1)}
BLUE = (0.08, 0.25, 0.34)
TEAL = (0, 0.36, 0.32)
MUTED = (0.24, 0.36, 0.42)
PALE = (0.89, 0.96, 0.94)
AMBER = (0.59, 0.27, 0.10)
CREAM = (0.99, 0.95, 0.89)
WHITE = (1, 1, 1)
FONT = fitz.Font('china-s')

def text(page, x, y, label, size=16, color=BLUE, right=False):
    if right:
        x -= FONT.text_length(label, fontsize=size)
    page.insert_font(fontname='watercn',fontbuffer=FONT.buffer)
    page.insert_text((x, y), label, fontname='watercn', fontsize=size, color=color)

def button(page, box, label, dest, fill=PALE, color=TEAL, size=16):
    rect = fitz.Rect(box)
    page.draw_rect(rect, fill=fill, color=None, overlay=True)
    text(page, rect.x0+12, rect.y0+rect.height*.66, label, size, color)
    pending.append((page.number,{'kind':fitz.LINK_GOTO,'from':rect,'page':dest-1,'to':fitz.Point(0,0)}))

def toc_for(original):
    items = original.get_toc()
    toc = [[1, name, old] for _,name,old in items[:3]]
    for level,name,old in items[3:]:
        if old in range(67,75):
            continue
        if old==27:
            if level==1:
                toc.append([1,'03  洗烘一体柜、茶吧与 RO 联查',27])
            else:
                toc.append([2,'E05-V5  洗烘一体柜与冰箱：柜体、电源、双控龙头和双排',27])
                toc.extend([[3,title,page] for title,page in (
                    ('柜体与设备立面',27), ('中柜电源与给排水定位',28), ('中柜柜底双地漏、冰箱上柜',29)
                )])
                toc.append([2,'E17-V5  沙发墙与茶吧：RO 进水、浓水回排及中柜',30])
                toc.extend([[3,title,page] for title,page in (
                    ('沙发墙插座',30), ('茶吧与柜内 RO',31), ('冷水去、浓水回：地面走管俯视',32),
                    ('分管敷设侧剖面',33), ('洗烘中柜一进双排',34), ('RO 排水节点与挂板',35),
                    ('中柜侧剖面',36), ('放样与验收',37)
                )])
        else:
            if old==75:
                toc.append([1,'10   客厅电视墙及 800 库外侧',PAGE[old]])
            toc.append([level,name,PAGE[old]])
    return toc

def index_page(page):
    text(page,40,39,'万科金色梦想 2103    /    全屋水电  V7.1',17,TEAL)
    button(page,(1175,20,1290,51),'点位总图',1)
    button(page,(1303,20,1440,51),'走线走水图',2)
    text(page,1643,42,'03  /  95',17,BLUE,right=True)
    text(page,40,93,'按区域查图与现场定位',31)
    text(page,40,126,'点击分区或定位项跳转。尺寸与接管方案沿用原分图，顶部页码为 V7.1 合册页码。',19,MUTED)
    page.draw_line((40,147),(1644,147),color=BLUE,width=1)
    chapter_lists = [
        [(4,4,'01','玄关'),(5,26,'02','厨房  /  岛台、烟灶、水槽与厨下串联'),
         (27,37,'03','洗烘一体柜、茶吧与 RO 联查'),(38,42,'04','次卫干区'),
         (43,49,'05','电竞房'),(50,54,'06','衣帽间')],
        [(55,68,'07','主卧'),(69,71,'08','主卫干区与马桶'),(72,74,'09','800 库'),
         (75,78,'10','客厅电视墙'),(79,84,'11','阳台'),
         (85,91,'12','待复核  /  主卫排水与渗漏'),(92,95,'13','备选  /  垃圾处理器')],
    ]
    for col,chapters in enumerate(chapter_lists):
        x=40+816*col
        y=181
        for start,end,num,name in chapters:
            fill,color=(CREAM,AMBER) if start>=85 else (PALE,TEAL) if start==27 else ((.94,.96,.97),BLUE)
            button(page,(x,y,x+786,y+56),num+'   '+name,start,fill,color,20)
            text(page,x+758,y+37,f'{start:02}' + (f'-{end:02}' if end!=start else '')+' 页',19,color,True)
            y+=69
    y=694
    text(page,40,y,'27-37 页  /  洗烘一体柜与茶吧 RO 定位联查',28,TEAL)
    text(page,40,y+35,'现场先对两端柜体完成面和墙地口，再从中柜追 S → W 冷水，从茶吧追 R → L 浓水回排。',19,MUTED)
    quick = [
        (28,'中柜插座与冷水墙口'),(29,'柜底 RO / 洗衣双排点'),(31,'茶吧 RO 位与接口'),(32,'冷水去 / 浓水回俯视'),
        (33,'地面走管剖面'),(34,'中柜一进双排定位'),(35,'RO 排水与挂板节点'),(36,'中柜剖面'),
        (37,'放样与验收'),(16,'厨下软水串联'),
    ]
    for j,(dest,label) in enumerate(quick):
        column=j%5
        row=j//5
        x=40+322*column
        b=y+58+64*row
        button(page,(x,b,x+303,b+48),f'{dest:02}   {label}',dest,size=17)
    for j,(label,detail) in enumerate([
        ('柜体朝向','洗烘正面朝次卫干区，餐厅侧为封板。原 E05 立面用于核点，左右与柜内操作面按 V3 确认朝向和现场完成面复尺。'),
        ('章内编号','E05、E17 图上自行编号及尺寸沿用原分图。跨册旧引用先看 E 图号，详图顶部为本次重排后的合册页码。'),
        ('定位前核对','核设备模板、柜板和止水坎、两端进排水标高及暗管路径。主卫排水仍待复测，备选不纳入本次定位。'),
    ]):
        yy=947+j*47
        text(page,40,yy,label,18,TEAL if j<2 else AMBER)
        text(page,175,yy,detail,18,MUTED)
    page.draw_line((40,1135),(1644,1135),color=(.78,.84,.86),width=1)
    text(page,40,1168,'V7.1 联查重排    /    各页沿用原标注单位，定位以完成面复尺为准',15,MUTED)

def band(page, old, new):
    if old<=2:
        # Revise only the small version line. Existing overall plan bodies and links survive.
        zone=fitz.Rect(39,22,465,44)
        page.add_redact_annot(zone,fill=WHITE)
        page.apply_redactions(images=0,graphics=0,text=0)
        text(page,40,38,'全屋水电  /  '+('点位总览' if old==1 else '管线总览')+'    •    V7.1',16,TEAL)
        button(page,(1040,20,1242,48),'洗烘与茶吧 RO 联查',27,size=15)
        return
    if old==3:
        return
    # Replace the existing collection banner; do not touch sheet body or original dimensions.
    zone=fitz.Rect(0,0,page.rect.width,19)
    original_lines=page.get_textbox(zone).splitlines()
    title=original_lines[0].strip() if original_lines else '全屋水电详图'
    if old in range(27,30):
        title='03 洗烘·茶吧联查    /    E05-V5 洗烘柜体、双控龙头和双排    /    洗烘正面朝次卫'
    if old in range(67,75):
        title='03 洗烘·茶吧联查    /    E17-V5 茶吧 RO 供水、浓水回排'
    if old in range(75,79):
        title=title.replace('客餐厅与茶吧台','客厅电视墙及 800 库外侧')
    page.add_redact_annot(zone,fill=BLUE)
    page.apply_redactions(images=0,graphics=0,text=0)
    text(page,20,14,title,10.5,WHITE)
    if old in range(27,30) or old in range(67,75):
        other_page=32 if old in range(27,30) else 28
        label='RO 走管 32 页' if old in range(27,30) else '中柜接口 28 页'
        button(page,(667,0,805,18),label,other_page,TEAL,WHITE,10.5)
    elif old in range(85,92):
        text(page,665,14,'暂停放样   /   等待复尺',10.5,(1,.88,.68))
    elif old>=92:
        text(page,665,14,'备选页   /   施工见普通下水',10.5,(1,.88,.68))
    for label,x,dest in [('点位图',815,1),('走向图',893,2),('目录',971,3)]:
        # Use the original link rectangles, recreated below for verification.
        page.draw_rect((x,0,x+72,18),fill=TEAL,color=None)
        text(page,x+19,14,label,10,WHITE)
    text(page,page.rect.width-23,14,f'{new:02}  /  95',11,WHITE,True)

def build():
    with fitz.open(SOURCE) as original:
        assert len(original)==95
        out=fitz.open()
        # Copy each sheet as vector data and relink against the reordered book.
        for old in ORDER:
            if old==3:
                index_page(out.new_page(width=1684,height=1191))
                continue
            out.insert_pdf(original,from_page=old-1,to_page=old-1,links=False,widgets=True,final=0)
            page=out[-1]
            band(page,old,PAGE[old])
            for previous in original[old-1].get_links():
                data={k:v for k,v in previous.items() if k not in ('xref','id')}
                if data['kind']==fitz.LINK_GOTO:
                    data['page']=PAGE[data['page']+1]-1
                assert data['kind'] in (fitz.LINK_GOTO,fitz.LINK_URI)
                # Some destination pages are not yet in out. Save and add links after copying all sheets.
                pending.append((PAGE[old]-1,data))
        for page,data in pending:
            out[page].insert_link(data)
        out.set_toc(toc_for(original))
        out.set_metadata({'title':'2103 全屋水电图集 V7.1 · 洗烘与茶吧 RO 联查',
                          'subject':'整合 E05 和 E17 的查图顺序，沿用 V7 技术图页'})
        out.subset_fonts()
        out.save(DEST,garbage=4,deflate=True,use_objstms=1)
        out.close()

def verify():
    with fitz.open(SOURCE) as before, fitz.open(DEST) as after:
        assert len(after)==95
        for old,new in PAGE.items():
            if old!=3:
                # Compare the plan area independent of the editorial top banner.
                source=before[old-1]
                box=fitz.Rect(0,60 if old<=2 else 21,source.rect.width,source.rect.height)
                ray=fitz.Matrix(.5,.5)
                assert source.get_pixmap(matrix=ray,clip=box).samples==after[new-1].get_pixmap(matrix=ray,clip=box).samples,(old,new)
            for link in after[new-1].get_links():
                if link['kind']==fitz.LINK_GOTO:
                    assert 0<=link['page']<95,(new,link)
        assert all(PAGE[i]==i for i in (27,28,29,75,79,85))
        for new,expected in {27:'洗烘、窄柜与冰箱',31:'柜内 RO',32:'地面走管俯视图',35:'排水节点',37:'放样与验收'}.items():
            assert expected in after[new-1].get_text(),new
        assert all(any(l.get('page')==dst-1 for l in after[2].get_links()) for dst in (1,2,27,28,31,32,34,35,37,85))
        print('95 pages,',len(after.get_toc()),'bookmarks,',sum(len(p.get_links()) for p in after),'links')

def embed():
    path=ROOT/'源文件'/'docs.json'
    books=json.loads(path.read_text())
    books['V7']={'name':DEST.stem,'count':95,
                'data':base64.b64encode(DEST.read_bytes()).decode('ascii')}
    path.write_text(json.dumps(books,ensure_ascii=False,separators=(',',':')))

if __name__=='__main__':
    pending=[]
    build()
    verify()
    embed()
