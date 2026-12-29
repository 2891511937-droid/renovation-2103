from pathlib import Path
import json, math, sys, subprocess, importlib.util
here=Path(__file__).resolve().parent
s=Path(sys.prefix).parent
def load(f):
    return json.loads((here/f).read_text(encoding='utf-8-sig'))
def save(f,data):
    (here/f).write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
def part(name):
    if not (here/(name+'.py')).exists() or '--skeleton' in sys.argv and name!='lighting':
        return {}
    return __import__(name).build()
m=load('structure.json')
walls=[]
def op(kind,start,end,head=2100,sill=0,**extra):
    return dict(type=kind,**{'from':start,'to':end},head=head,sill=sill,**extra)
def wall(name,a,b,t,ops=None,bearing=False,new=False):
    d=dict(name=name,a=a,b=b,t=t,flush="C",openings=ops or [])
    if bearing is not None:
        d.update(bearing=bearing,bearingFrom='drawing')
    if new:d['status']='new'
    walls.append(d)
    return d
skip=['w-study-east','w-master-north','w-vanity-half','w-master-east-lower','w-balcony-north','w-vanity-north']
for w in m['walls']:
    id=w['id']
    if id in skip:continue
    a,b,t=w['a'],w['b'],w['thickness']
    if id=='w-kitchen-west-s':
        a,b,t=[3890,1210],[3890,2075],240
    if id=='w-kitchen-south':a=[3890,2075]
    if id=='w-bath-east':a=[4710,9400]
    if id=='w-bath-north':a,b=[3065,9400],[4710,9400]
    if id=='w-bath-west':a=[3065,9400]
    if id=='w-east':b=[7790,9400]
    if id=='w-se-step':a,b=[7085,9400],[7790,9400]
    if id=='w-balcony-east':a=[7085,9400]



    if id=='w-dressing-west':a=[1025,5115]


    if id=='w-bay-east':t=50
    ops=[]
    for j in m['openings']:
        if j['wall']!=id:continue
        q=w['a'][int(a[0]==b[0])]+j['offset']
        typ={'door':'door','doorway':'hole','window':'window'}[j['kind']]
        extra={'name':j['name']}
        if j.get('entry'):extra.update(entry=True,hinge='from',into=[6900,-900])
        if j['id']=='o-bath-door':extra.update(hinge='from',into=[3450,10100])
        if j['id']=='o-balcony-east':q=10320
        if j['id']=='o-bay-access':q=420
        ops.append(op(typ,q,q+j['width'],j['head'],j['sill'],**extra))
    wall(w['name'],a,b,t,ops,True if w['kind']=='bearing' else None if w['kind']=='exterior' else False)
wall('主卧北隔墙与套间入口',[1025,5115],[3610,5115],120,[op('door',2810,3590,hinge='to',into=[3200,5700],name='套间入口')])
study=wall('电竞房门与梁下敞开段',[2700,2550],[2700,5115],180,[op('hole',2660,4150,2250,name='梁下开放段'),op('door',4170,4890,hinge='to',into=[1900,4600],name='电竞房门')])
study['flush']='E'
wall('次卫东侧轻质隔墙',[4105,2075],[4105,3260],70,new=True)
wall('次卫干湿分隔及入门',[2700,3260],[4105,3260],120,[op('door',3370,4070,hinge='to',into=[3670,2650],name='次卫内开门')],new=True)
wall('洗烘柜南端短墙',[4070,4170],[4740,4170],120,new=True)
wall('厨房配电箱固定短墙',[6185,-120],[6185,600],150,new=True)
wall('库房西侧柜板',[3610,5115],[3610,5975],40)
wall('库房北侧柜门',[3610,5115],[4680,5115],40,[op('door',3790,4300,hinge='from',into=[4090,4540],name='800 库柜门')])
wall('库房东侧柜板',[4680,5115],[4680,5975],40)
wall('库房背板',[3610,5975],[4680,5975],40)
wall('外盆新砌背墙',[3030,7940],[4295,7940],120,new=True)
wall('外盆侧半墙',[3030,7940],[3030,8605],60,[op('hole',7940,8605,2700,1100,name='半墙以上通透')])
divider=wall('电视墙南段内开隐藏门',[4295,8145],[4295,9400],120,[op('door',8510,9240,hinge='from',into=[3760,9030],name='隐藏门·门轴暂拟')])
divider['flush']='E'
wall('阳台无门通口',[4710,9400],[7085,9400],240,[op('hole',4950,6965,2200,name='阳台梁下无门')])
rooms=[]
def room(n,x,y,mat,ceil='none',drop=0,**kw):
    rooms.append(dict(at=[x,y],name=n,mat=mat,wallMat="wallTile" if mat=="bath" else "latexWarm",ceil=dict(type=ceil,drop=drop,**kw)))
room("客餐厅",5960,5520,"oak","none")
room("厨房",5240,1340,"oak")
room("玄关",7070,1830,"oak")
room("过道",3640,4610,"oak")
room("电竞房",1320,4090,"oak")
room("次卫",3270,2460,"bath","alu",450)
room("800 库",4040,5490,"oak")
room("衣帽间",2450,6750,"oak")
room("主卧",2060,9250,"oak")
room("主卫",3740,10530,"bath","alu",450)
room("阳台",6090,10180,"oak")
room("飘窗",1330,12390,"oak")
beams=[dict(a=b['a'],b=b['b'],w=b['width'],depth=2700-b['bottom'],name=b['name']) for b in m['beams']]
structs=[dict(kind='shaft',at=[4135,125],w=250,d=250,name='厨房管位·暂估')]
for k,x,y,n in [('drain',4270,3259,'L 茶吧浓水'),('drain',4520,3259,'M 洗衣机'),('drain',4345,10075,'原地漏1'),('drain',4510,10965,'原地漏2'),('drain',4230,11525,'原地漏3'),('sewer',4285,9995,'马桶排口·暂估'),('sewer',3320,2850,'次卫蹲便口·图读估位'),('drain',3650,1730,'次卫排水·图读')]:
    structs.append(dict(kind=k,at=[x,y],name=n))
arch=[]
def block(key,n,x,y,width,depth,height,z=0,col='#b48b69',mat='wood'):
    arch.append(dict(key=key,name=n,at=[x,y],w=width,d=depth,h=height,z=z,color=col,opt={'mat':mat}))
block('freePlatform','阳台整铺地台 +120',5897.5,10527.5,2135,1965,120,col='#b99068')
block('freePlatform','主卧转角飘窗台 +500',1270,12305,1700,710,500,col='#c9a47d')
block('freeGlassScreen','镜后墙顶透光带·与门套复核',4415,8730,1060,22,200,2100,'#c3d9d6','frosted')
arch[-1]['rot']=90
for n,x1,y1,x2,y2,z in [('客餐西侧边吊',4400,2200,4750,8150,2380),('客餐东侧边吊',7320,2200,7670,8500,2380),('餐区北侧边吊',4750,2200,7320,2550,2380),('客厅南侧边吊',4750,8150,7320,8500,2380),('厨房顶面',4010,0,6160,1950,2450),('玄关顶面',6260,0,7670,1970,2330),('次卫干区与过道顶面',2800,3330,4040,5020,2300),('窗帘盒内沿',4830,9180,6965,9230,2530)]:
    block('ceilZone',n,(x1+x2)/2,(y1+y2)/2,x2-x1,y2-y1,2700-z,z,'#f4eee6','paint')
comments=[]
def note(x,y,t):comments.append(dict(at=[x,y],text=t))
note(4310,8800,'电视墙南端按 V7 内开隐藏门试排。门宽、铰侧及与外盆右墙、镜后透光带的关系待量，先不据此做门套。')
note(3940,11380,'主卫三个原圆点均为地漏。新马桶坑距暂估 305 mm。排水支管、地面构造及渗漏复验未闭合，外盆排水走法未定。')
note(6020,9640,'地台全铺抬高 120 mm，南窗原窗台 160 mm。临窗防护和净高须现场复核。')
note(2730,3470,'电竞房东侧按业主确认保留梁下敞开，房门单独建模。次卫隔墙与门套按新建图试排，先现场复核边界。')
note(4060,5200,'800 库以柜板围合，北口为柜门。白模只确认下方短段承重，薄板仅表达柜体边界。')
note(3440,1940,'次卫西窗下端 Y1920 与相邻厨房南墙内面 Y1950 各有独立基准，差 30 mm，不合并刻度。')
note(4215,855,'墙厚、窗高和设备进深取原图或既有白模。承重属性只作保护性显示，拆改须查结构图。')
note(5860,2810,'主灯及灯槽按米家 V5，吊顶和风口结合原天花图估位。图内管线为协调示意，切勿据模型自动排布开槽。')
dims=[]
def dim(name,line,at,start,segments):
    dims.append({'name':name,'line':line,'at':at,'from':start,'segs':segments,'ref':'face','tol':30})
dim('北侧内净宽','y=2830',[2830,4490],470,[7200])
dim('卧室至客厅横向总净宽','y=8700',[8800,8670],0,[7670])
dim('全屋纵深','x=5300',[5300,2600],0,[11950])
dim('北侧至配电短墙 • 按现柜位校核','y=1700',[1700,3000,900,3850,400],230,[240,2110,240,940,250,2100,150,1410])
dim('南侧房间与阳台','y=10600',[10600,8770,11200],-240,[240,3000,130,1460,240,2135,240,465])
dim('中段台阶和客厅','y=6970',[6970,8720],-240,[240,905,240,3045,210,3270])
dim('厨墙纵向净深','x=4460',[4460],-240,[240,1950,250])
dim('主卫与南窗','x=3760',[3760,4050],9300,[240,2410,240])
dim('套间西侧窗','x=1025',[1025],5800,[1445])
dim('电竞房西窗','x=350',[350],3345,[1140])
dim('次卫西窗','x=2700',[2700],1410,[510])
dim('厨房西窗','x=3890',[3890],430,[600])
dim('主卫南窗','y=12070',[12070],3430,[500])
dim('阳台南窗','y=11630',[11630],4830,[2135])
dim('阳台东窗','x=7085',[7085],10320,[1190])
f=part('furnishings')
u=part('utilities')
l=part('lighting')
elec=u.get('elec',[])+l.get('elec',[])
recs=u.get('records',[])+l.get('records',[])
for r in recs:
    if r['source']=='V5':
        v={'M1':'uE08M','M2':'uE09M','M3':'uE11M','M4':'uE19M','M5':'uE19N','G':'uE03D'}.get(r['id'])
        if v:r['nativeId']=v
import lighting
custom=[]
for z in u.get('custom',[]):
    code=z['circuit']
    if code in ['V7-39','V7-55','V7-56','V7-57','V7-58']:
        continue
    item=dict(z,label=code+' · 图集预排')
    if code=='V7-08':
        item['pts']=[[5330,2520],[4120,2520],[4120,3000]]
    if code=='V7-09':
        item['pts']=[[5330,2810],[4510,2810],[4510,3280],[4120,3280]]
    if code=='V7-34':
        item['pts']=[[5330,9000],[4930,9000],[4930,9160]]
    if code=='V7-53':
        item['pts']=[[7670,4440],[7350,4440],[7310,4400],[7310,3220],[7270,3180],[4310,3180],[4270,3220],[4270,3259]]
        item['label']='RO 浓水套管 · 接至 L 地漏上方留空气间隙'
    custom.append(item)

for trunk in l.get('paths',[]):
    for j,path in enumerate([trunk['pts']]+trunk.get('branches',[])):
        if j and trunk['id'] in ('L3','L4'):continue
        custom.append(dict(pts=path,sys='light',via='ceil',label='V5 · '+trunk['id']+' '+trunk['name']+(' 支线' if j else ''),circuit=trunk['id']))
spec=dict(name='万科金色梦想 2103 · 中古住宅 V3 · 照明 V5',height=2700,phase='renovate',walls=walls,rooms=rooms,structs=structs,beams=beams,underlay=load('ref.json'),comments=comments,dims=dims,autoElec=False,furniture=arch+f.get('furniture',[]),elec=elec,look={'style':'real','palette':'midcentury','round':True,'labels':True},mep={'power':'floor','water':'floor','floorStyle':'ortho','custom':custom})
for i,ident in enumerate(['','E05L','E05M','E15F1','E15F2','E15F3','E14D']):
    if ident:structs[i]['ref2103']=ident
for r in recs:
    if r['id'] in ('E05L','E05M','E15F1','E15F2','E15F3','E14D'):r['structRef']=r['id']
u.setdefault('notes',[]).append('管线页保留 V7 原图 66 条参考折线及 V5 四条主线、支线。3D 端点按洗烘、帘机、浓水分图校准，未把地台低压接入、四条设备短接、待核虚线和穿结构示意的两条支线直接当成管线。')
wood='#704b37'
board='#cdb291'
for el in spec['furniture']:
    name=el.get('name','')
    kind=el['key']
    panel=kind in ('cabBase','cabWall','cabTall','cabWardrobe','counter','kitchenIsland','vanity','mirrorCabinet','chest','nightstand','dresser')
    aux=kind in ('freeBox','wallPanel') and el.get('opt',{}).get('mat','wood')=='wood' and name.startswith(('玄关','岛台','冰箱顶柜','洗烘','茶吧','800 库','衣帽间'))
    if (panel or aux) and '货架挂衣' not in name:
        el['color']=wood
        el.setdefault('opt',{})['walnut2103']=True
    if kind=='freePlatform' and name.startswith('阳台'):
        el['color']=board
        el['opt']['oak2103']='oak'
    if kind=='freePlatform' and name.startswith('主卧'):
        el['color']=board
f['notes'][:0]=['屋主确认全屋通铺木地板、定制柜为胡桃木色。地板暂用暖自然木色，直铺方向顺入户至阳台。具体色号、板宽及拼法待选样。','开放厨房、外盆干区和阳台地台与客餐厅同色同向。主次卫内部暂留防滑砖，可在「木作配色」切换地面预览。','定制柜与木侧板统一胡桃木。台面、五金、镜面、玻璃、拉帘和电器各自保留。']
import revise
revise.apply(spec,recs,f['notes'])
save('spec.json',spec)
save('project.json',dict(views=load('views.json'),records=recs,signals=lighting.signal_lines(),routes=u.get('routes',[]),paths=l.get('paths',[]),notes=f.get('notes',[])+u.get('notes',[])+l.get('notes',[]),meta={k:v for k,v in l.items() if k not in ('notes','elec','records','paths')}))
print('N furniture, elec, records',len(spec['furniture']),len(elec),len(recs))
subprocess.run([sys.executable,'-X','utf8','-B',str(s/'scripts/build.py'),str(here/'spec.json'),'--template',str(here/'base.html'),'-o',str(here/'base.html')],check=True)

