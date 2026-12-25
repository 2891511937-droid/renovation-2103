def apply(spec,records,notes):
    import fixtures,laundry
    laundry.apply(spec)
    fixtures.apply(spec)
    spec['name']='万科金色梦想 2103 · 中古住宅 V3'
    tone={'sofa':'#373432','loveseat':'#887971','chair':'#7b4933','armchair':'#926048',
          'fridgeFrench':'#eeeef0','washerTower':'#e4e7e9','roundTable':'#dedad3',
          'deskBench2':'#794f36','bed18':'#e6e3dd','blinds':'#ebece9','curtain':'#d5d2cf',
          'mobileDisplay':'#1d2328','dishwasher':'#aeb1b2','gamingChair':'#444345','bathtub':'#f1f1ef'}
    for item in spec['furniture']:
        key=item['key']
        if key in tone:item['color']=tone[key]
        if key=='counter':item['kit']['top']='#e6e6e3'
        if '通长台面' in item['name']:item['color']='#e3e4e3'
        if key=='freePlatform':item['color']='#9f7454'
        if key=='bed18':
            item.get('opt',{}).pop('style',None)
        if key=='sofa':
            item.get('opt',{}).pop('style',None)
        if key in ['mobileDisplay','washerTower','fridgeFrench','bed18','roundTable','deskBench2']:
            item.setdefault('opt',{})['home3']=True
        if item['name'].startswith('电竞房 · 屏幕'):item['color']='#20252b'
        if item['name'].startswith('主卧 · 床头外宽'):item['color']='#674630'
    for name,art,x,y,width,height,z,rot in [('床头装饰画','bed',15,10355,560,670,1280,270),('沙发背景画组','living',7655,7200,1480,635,1230,90)]:
        spec['furniture'].append(dict(key='freeBox',name=name+' · 软装试配',at=[x,y],w=width,d=30,h=height,z=z,rot=rot,color='#734c37',opt={'mat':'wood','art3':art}))
    notes[:0]=['V3 按屋主确认，洗烘机与顶柜朝西，对着次卫洗手台；餐厅看到的是胡桃木封板。冰箱朝东。原 V7 第 27–29 页用于核对设备和接口，旧立面朝向以本次修正为准。','洗烘机按 595 × 600 × 1704 模拟，柜内净深暂计 650，V7 预留要求 651。封板、软管、插接、散热和设备开门净空仍需厂家复核，不能按预览下单。','800 库的光纤入口和网线毛刷口在右柜内侧。客厅 75 英寸和电竞房 55 英寸移动电视各一台。电竞双人桌另有两个显示器，后墙洞洞板尺寸及层架样式为试排。','床品、台面、冰箱、洗烘及窗帘用中性白灰。中等深浅的木地板、胡桃木柜、深色沙发与餐吊灯按参考搭配，床头和沙发墙画作为可移除的软装示意。未变更家电选型。']
    for item in records:
        if item.get('id') in ('E16F','E16N'):item['detail']+=' 图纸坐标以右柜板为基准，出线口朝柜内。'
        if item.get('id') in ('E05A','E05B','E05C','E05S','E05M','E05L','15c'):
            item['detail']+=' V3 洗烘面向次卫洗手台，餐厅侧为封板。原图接线及灯位保留，操作侧补光与检修须再核对。'

