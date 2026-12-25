from pathlib import Path
from pypdf import PdfReader
import pypdfium2 as pdfium
import re,math,sys,subprocess,shutil
from PIL import Image
from math import hypot
s=Path('work/mi4');o=Path('outputs');old=next(o.glob('*V3*.pdf'));new=next(s.glob('*V4*.pdf'))
a=PdfReader(str(old));b=PdfReader(str(new))
assert len(a.pages)==36 and len(b.pages)==len(b.outline)==38
assert len(a.get_fields())==13 and len(b.get_fields())==22 and set(a.get_fields())<=set(b.get_fields())
assert all(x.title==y.title for x,y in zip(a.outline,b.outline))
def links(d):
 dest={p.indirect_reference.idnum:i+1 for i,p in enumerate(d.pages)}
 totals=[]
 for i,p in enumerate(d.pages,1):
  for obj in p.get('/Annots',[]):
   an=obj.get_object()
   if an['/Subtype']!='/Link':continue
   if '/Dest' in an:tar=dest[an['/Dest'][0].idnum]
   else:tar=str(an['/A']['/URI'])
   totals.append((i,tar))
 return totals
ll=links(b)
assert set(links(a))-{(36,36)}<=set(ll)
for i in range(1,39):
 for dest in (1,2,6,11,19,22,24,28,29,31,33,37,min(i+1,38),max(i-1,1)):
  assert (i,dest) in ll,(i,dest)
print('pages 38, bookmarks 38, links',len(ll),'fields',len(b.get_fields()))
newtxt=[]
for i,p in enumerate(b.pages,1):
 txt=p.extract_text();newtxt.append(txt)
 assert '读图' in txt and 'V4 开关优化版' in txt and ('%02d / 38'%i) in txt,i
 assert '�' not in txt
 assert not re.search('F04|F05|玄关双键|餐区三键|S03 右键|S01 左键|S01 右键|五处副控|(?<!原 )5 只无线|无线副键 5|玄关左键|玄关右键',txt),i
 if i<=36:assert a.pages[i-1].mediabox==p.mediabox
 if i in range(6,19):
  def coor(t):
   ss=t.split('放线坐标')[-1]
   return [st.strip() for st in ss.splitlines() if re.fullmatch(r'-?\d+(?:\.\d+)?(?: K)?',st.strip())]
  src=a.pages[i-1].extract_text()
  assert coor(src)==coor(txt),(i,coor(src),coor(txt))
for n,st in [(3,['S01','玄关四键','餐区四键','桌边键选配']),(6,['小米智能屏显开关2','A2','人体＋光线感应器','入户门磁','S01.1 左下','01c 归家通道灯','右下']),(8,['第 4 键','S03.1 第1键']),(19,['S01 一块四键','D1 净水器插座']),(22,['双开四键','三有线＋一无线']),(24,['S01.2 右下','S03.3 第3键']),(28,['无线首装 2']),(29,['S01 左上','S01 右上','选配 F03']),(37,['linp.switch.e5dbw4','只绑定长按','客厅主灯']),(38,['149','179','127','306','88'])]:
 for item in st:assert item in re.sub(r' +',' ',newtxt[n-1]),(n,item)
def model(d):
 g={'hypot':hypot,'num':str}
 exec(Path('work',d,'data.py').read_text(encoding='utf-8'),g)
 return g
before=model('mi3');after=model('mi4')
for k in ['pts','strips','seg','sw','sensors','motors','leaks','g','aux','groups','N','ML']:assert before[k]==after[k],k
assert before['wirefree']=={**after['wirefree'],4:(767,50),5:(767,262)}
assert len(after['wirefree'])==3 and len(after['sw'])==13
print('13 fixed stations, 3 wireless locations incl. 1 deferred; old entry/dining tags removed. All original luminaires, groups, circuits, dimensions, sensors checked.')
d=pdfium.PdfDocument(new)
for i,p in enumerate(d):
 bitmap=p.render(scale=.51)
 assert bitmap.width>500 and bitmap.height>350
 bitmap.close();p.close()
d.close()
print('All pages rendered')
if '--export' in sys.argv:
 target=o/new.name
 shutil.copyfile(new,target)
 assert target.read_bytes()==new.read_bytes()
 print(target.resolve(),target.stat().st_size)
