
from pathlib import Path
import sys
for sub in ['base','data','draw','front','room','detail','back','wires','zh','update']:
 fp=Path('work/mi4')/(sub+'.py')
 if fp.exists():exec(compile(fp.read_text(encoding='utf-8'),str(fp),'exec'))
front()
if 'rooms' in globals():rooms()
if 'detail' in globals():detail()
if 'back' in globals():back()
if 'wires' in globals():wires()
mergepages()
print('completed',page)
for n in range(page+1,39):c.bookmarkPage('P'+str(n));c.showPage()
c.save();print('missing',missing,'compression',checks)
for j in sys.argv[2:]:
 subprocess.run([shutil.which('pdftoppm'),'-png','-singlefile','-scale-to',sys.argv[1],'-f',j,'-l',j,str(dest),str(w/f'pg{j}')],check=True)
