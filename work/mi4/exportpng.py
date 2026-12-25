from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from concurrent.futures import ThreadPoolExecutor
from pypdf import PdfReader
from PIL import Image
import subprocess,shutil
out=Path('outputs')
f=next(out.glob('*V4*.pdf'))
r=PdfReader(str(f))
names=[x.title.strip().replace('   ','-').replace(' ','') for x in r.outline]
dest=out/'2103-米家智能照明-V4-全册38张开关优化图.zip'
folder=Path('work/mi4/逐页图')
folder.mkdir(exist_ok=True)
def convert(i):
 pic=folder/('%02d.png'%i)
 subprocess.run([shutil.which('pdftoppm'),'-png','-singlefile','-scale-to','2400','-f',str(i),'-l',str(i),str(f),str(pic.with_suffix(''))],check=True)
 if i in (3,6,8,37,38):
  lbl={3:'全屋开关布局',6:'玄关屏显四键',8:'餐区四键',37:'玄关与餐区按键详图',38:'开关取舍与费用'}[i]
  shutil.copyfile(pic,out/f'2103-V4-{lbl}.png')
 with Image.open(pic) as im:
  assert im.width==2400 and 1690<im.height<1710
  im.verify()
 return pic
with ThreadPoolExecutor(max_workers=4) as ex:
 pics=list(ex.map(convert,range(1,39)))
with ZipFile(dest,'w',compression=ZIP_DEFLATED,compresslevel=2) as z:
 for idx,pic in enumerate(pics):z.write(pic,arcname=names[idx]+'.png')
with ZipFile(dest) as z:
 assert z.testzip() is None and len(set(z.namelist()))==38
 print(z.namelist()[:6]);print(z.namelist()[-2:])
print(dest.resolve(),dest.stat().st_size)

