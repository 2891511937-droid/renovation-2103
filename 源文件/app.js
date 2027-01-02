(()=>{'use strict';
const $=id=>document.getElementById(id),q=(s,el=document)=>el.querySelector(s);
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const data=JSON.parse($('projectData').textContent),R=data.records,SS=data.meta.scenes,D=window.__designer,A=D.app,S=D.S3,V=D.view,P=()=>A.plan;
const bar=$('hmbar'),nav=$('hmnav'),dock=$('hmdock'),map=$('hmmap'),pdf=$('hmpdf'),debug=location.search.includes('debug');
const all='全部',windows=new Map(),$bar=(id,name,on='',cl='')=>'<button data-a="'+id+'" class="'+(on?'active ':'')+cl+'">'+esc(name)+'</button>';
const native=r=>r&&r.nativeId?P().elec.find(e=>e.ref2103===r.nativeId):null;
const struct=r=>r?.structRef?P().structs.find(t=>t.ref2103===r.structRef):null;
const coords=r=>{const st=struct(r);if(st)return[st.x,st.y,0];const e=native(r),v=P().site2103?.[r.source+r.id];return e?[e.x,e.y,e.h]:v||[r.x,r.y,r.z]};
const color=r=>({'灯具':'#c77623','灯带':'#c47724','开关':'#2364a4','给水':r.name.includes('热')?'#c65340':'#197f9c','排水':'#2d7d68','待复核':'#b23e31','网络':'#7d559f','信号':'#7d559f','感应':'#77449e','无线键':'#84519a','水浸':'#06899a','窗帘':'#916c39','窗帘电源':'#916c39','配电':'#b24029','电源':'#a05135','插座':'#236154'}[r.category]||'#516765');
const pathColor={power:'#b15034',weak:'#7950a2',cold:'#146ea3',hot:'#c63231',drain:'#258068',ro:'#008795',light:'#c27c15'};
let mode='home',chosen=null,typ=all,zone=all,search='',activeLines='power',scene=-1,viewGoal='2d',showNames=true,stamp='',timer,lightPreview=false,docSource='V7',docPage=1,ready=0,gen=0,showDims=false;
function say(t){$('hmtoast').textContent=t;clearTimeout(timer);timer=setTimeout(()=>$('hmtoast').textContent='',3800)}
const lightingSheets={
 '01':6,'02':6,'03':7,'04':7,'05':7,'06':7,'07':8,'09':8,'10':9,'11':9,'12':9,'13':10,'14':10,
 '15':11,'16':11,'18':12,'19':13,'20':14,'21':15,'22':16,'23':16,'24':17,'25':17,'26':18,
 '28':9,'29':14,'30':39,
};
const deviceSheets={
 S01:37,S02:37,S03:37,S04:37,S05:40,S06:19,S07:41,S08:41,S09:41,S10:41,S11:20,
 S12:41,S13:40,S14:37,K:7,T:8,BH01:18,BH02:12,'27':18,'31':39,'32':40,J3:26,R23:26,HUB:43,
};
// Original V7 record anchors are retained in the model data.
function waterPage(page) {
 if(page>=67&&page<=74)return page-37;
 if(page>=30&&page<=66)return page+8;
 return page;
}
function recordSheet(record) {
 if(record.source==='V7')return ['V7',waterPage(record.page)];
 if(record.source!=='V5')return [record.source,record.page];
 if (record.category==='感应'||record.category==='无线键') return ['详照',42];
 if (['窗帘','水浸'].includes(record.category)||record.id==='G') return ['详照',43];
 return ['详照',deviceSheets[record.id]??lightingSheets[record.group]??4];
}
function openDoc(src,n=1){
 if(!windows.has(src)){const obj=JSON.parse($('booksData').textContent)[src],b=atob(obj.data),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);windows.set(src,{url:URL.createObjectURL(new Blob([u],{type:'application/pdf'})),count:obj.count,name:obj.name})}
 const obj=windows.get(src);docSource=src;docPage=Math.max(1,Math.min(obj.count,+n||1));
 pdf.hidden=false;pdf.innerHTML='<div class="hp">'+[['图纸','原设计'],['V7','水电 V7.2'],['详照','照明详细']].map(([k,n])=>$bar('doc:'+k+':1',n,src===k)).join('')+'<span style="flex:1"></span>'+$bar('prev','上一页')+'<input id="pageNo" type="number" min="1" max="'+obj.count+'" value="'+docPage+'" aria-label="跳至页码"> / '+obj.count+$bar('next','下一页')+'<a href="'+obj.url+'" download="'+esc(obj.name)+'.pdf">保存 PDF</a>'+$bar('close','关闭')+'</div><iframe title="'+esc(obj.name)+'" src="'+obj.url+'#page='+docPage+'&view=Fit"></iframe>';
 $('pageNo').onchange=e=>openDoc(src,e.target.value)
}
function fit(){
 if(A.view==='3d')return;
 D.fit2D();if(mode!=='edit'&&!showDims&&V.W>100&&V.H>100){const b=A.geo.bounds;V.s=Math.min((V.W-65)/b.w,(V.H-115)/b.h);V.ox=V.W/2-(b.x+b.w/2)*V.s;V.oy=V.H/2+19-(b.y+b.h/2)*V.s;D.requestDraw()}stamp=''
}
function focus(r){
 const [x,y]=coords(r);
 if(!Number.isFinite(x)||!Number.isFinite(y))return;
 V.s=Math.min(.32,Math.max(.125,Math.min(V.W,V.H)/3800));V.ox=V.W/2-x*V.s;V.oy=V.H/2-y*V.s;D.emit('view');D.requestDraw();stamp=''
}
function changeView(goal,after){
 const my=++gen;viewGoal=goal;
 function run(){
  if(my!==gen)return;
  if(A.transitioning){setTimeout(run,90);return}
  if(A.view!==goal){try{if(mode==='edit')D.setView(goal);else D.quickView2103(goal)}catch(err){viewGoal='2d';D.quickView2103('2d');topbar();fit();say('当前浏览器未能启动 3D，请启用图形加速，或继续用 2D 查看。');return}setTimeout(run,175);return}
  if(goal!=='2d'&&S.ready&&!S.fp.active){const pose=S.birdPose();if(!S.isColorPlan()){pose.p=.47;pose.t=-.105;pose.r*=Math.max(1.05,.86/Math.max(.2,$('pane3d').clientWidth/$('pane3d').clientHeight));pose.target.y=.65;S.setPose(pose);S.renderNow()}}
  requestAnimationFrame(()=>{if(my!==gen)return;fit();after?.();topbar();if(goal!=='2d'&&S.ready)S.renderNow()})
 }
 requestAnimationFrame(run)
}
const oakSet=[['oakPale','浅木色','#e0cbad'],['oak','暖棕木色','#a57552'],['oakHoney','深茶色','#895d44']];
const nutSet=[['light','浅胡桃','#91684c'],['mid','经典胡桃','#704b37'],['deep','深胡桃','#51382c']];
const wet2103=e=>['次卫','主卫'].includes(e.name);
function finishes(){
 const p=P(),fm=p.rooms.find(x=>x.name==='客餐厅')?.mat,cm=p.furniture.find(e=>e.opt?.walnut2103)?.color;
 const row=(list,key,cur)=>'<div class="samples">'+list.map(([id,label,c])=>'<button data-a="'+key+':'+id+'" class="'+(cur===(key==='floors'?id:c)?'chosen':'')+'"><i style="--tone:'+c+'"></i>'+label+'</button>').join('')+'</div>';
 const wet=p.rooms.filter(wet2103).every(e=>e.mat==='bath');
 body(head('MATERIALS　/　2103','木作配色','换一组色样，直接看平面和 3D 的变化。'),
 '<div class="matblock"><b>通铺木地板</b>'+row(oakSet,'floors',fm)+'<p>入户至阳台纵向直铺。开放厨房、过道与房间统一板向，阳台保持抬高 12 厘米。</p></div>'+
 '<div class="matblock"><b>胡桃木定制柜</b>'+row(nutSet,'walnuts',cm)+'<p>同步调整柜门、侧板和开放格。保留台面、亚克力展示层、五金及电器原有材质。</p></div>'+
 '<div class="matblock"><b>两间卫浴内部</b><div class="pair">'+$bar('wet:tile','防滑砖',wet)+$bar('wet:wood','同色木纹预览',!wet)+'</div><p>外盆干区已通铺。内部湿区暂按防滑砖，木纹仅作色彩对比。铺装材料、防滑与防水做法需另定。</p></div>'+
 '<div class="pair">'+$bar('palette:default','恢复本版配色')+$bar('palette:back','返回全屋',true)+'</div>',
 '屏幕仅供比色，最终以现场地板、柜门实样为准。')
}
function finishSet(k,a){
 if(k==='palette'&&a==='back'){enter('home');return}
 const plan=P(),reset=k==='palette',raw=plan.rooms.find(r=>r.name==='客餐厅')?.mat||'oak';
 const oak=oakSet.find(i=>i[0]===(k==='floors'?a:reset?'oak':raw))||oakSet[1];
 const nut=nutSet.find(i=>i[0]===a)||nutSet[1];
 for(const r of plan.rooms){
   if(wet2103(r)){if(k==='wet'||reset){r.mat=a==='wood'?oak[0]:'bath';delete r.tile}
   else if(k==='floors'&&r.mat.startsWith('oak'))r.mat=oak[0]}
   else if(k==='floors'||reset){r.mat=oak[0];delete r.tile}
 }
 for(const f of plan.furniture){
  if((k==='floors'||reset)&&f.opt?.oak2103){f.opt.oak2103=oak[0];f.color=oak[2]}
  if((k==='walnuts'||reset)&&f.opt?.walnut2103)f.color=nut[2]
 }
 D.commit();D.requestDraw();stamp='';finishes()
}


let nearChoice='',nearJob=0;
const nearOpts=()=>'<select id="close2103" aria-label="分区近看"><option value="">分区近看</option>'+data.views.map(([k,label])=>'<option value="'+k+'" '+(nearChoice===k?' selected':'')+'>'+esc(label)+'</option>').join('')+'</select>';
function near2103(key){
 const dest=data.views.find(v=>v[0]===key),task=++nearJob;
 if(!dest){enter('home');return}
 const [id,label,x,y,tx,ty,pitch]=dest;
 nearChoice=id;
 const show=()=>{
  if(task!==nearJob||mode!=='home'||A.view!=='3d')return;
  if(S.isColorPlan()){say('先在「风格」里选择写实，再打开近景。');return}
  D.inside3(x,y,Math.atan2(ty-y,tx-x),pitch);topbar()
 };
 if(mode!=='home'){enter('home');nearChoice=id}
 changeView('3d',show);topbar()
}
bar.addEventListener('change',e=>{if(e.target.id==='close2103')near2103(e.target.value)});


function topbar(){
 nav.querySelectorAll('[data-mode]').forEach(b=>b.classList.toggle('active',b.dataset.mode===mode));
 const btn=(key,name)=>$bar('view:'+key,name,viewGoal===key);
 bar.innerHTML=btn('2d','2D 平面')+btn('split','分屏')+btn('3d','3D 鸟瞰')+'<i class="barsep"></i>'+$bar('fit','全屋')+(mode==='home'?nearOpts():'')+(['home','finishes'].includes(mode)?$bar('wood','木作配色',mode==='finishes'):'')+(mode==='home'||mode==='ref'?$bar('dims',showDims?'收起尺寸':'显示尺寸',showDims)+$bar('overlay','原图叠合',A.underlay?.visible):'')+(['electric','lights','sensors'].includes(mode)?$bar('names',showNames?'收起编号':'显示编号',showNames):'')+(mode==='lines'?$bar('perspective','3D 管线透视'):'')+'<div class="tail"><span class="sub">'+((mode==='home'||mode==='finishes')?'木地板通铺 · 胡桃木柜 · 绿箭头为正面':mode==='lines'?'图集预排路径 · 按分图复核':mode==='scene'?'灯效模拟 · 未连接实际设备':'点位以毫米存储 · 以图册标注为准')+'</span>'+$bar('doc:图纸:5','设计原图',false,'doc')+$bar('doc:V7:1','水电 95 页',false,'doc')+$bar('doc:详照:1','照明 V6.1 · 44 页',false,'doc')+'</div>'
}
function head(k,t,x){return '<div class="head"><div class="kicker">'+k+'</div><h2>'+t+'</h2>'+(x?'<div class="desc">'+x+'</div>':'')}
function body(h,b,f=''){document.body.classList.add('hmDocked');dock.hidden=false;dock.innerHTML=h+'</div><div class="body" id="list2103">'+b+'</div>'+(f?'<div class="foot">'+f+'</div>':'')}
function options(rows,current){return [all,...new Set(rows)].map(t=>'<option '+(t===current?'selected':'')+'>'+esc(t)+'</option>').join('')}
function inMode(r){
 if(mode==='electric')return r.source==='V7';
 if(mode==='lights')return r.source==='V5'&&['灯具','灯带','开关','无线键','浴霸','预留'].includes(r.category);
 if(mode==='sensors')return r.source==='V5'&&!['灯具','灯带','开关','无线键','浴霸','预留'].includes(r.category);
 return false
}
function rows(){return R.filter(r=>inMode(r)&&(typ===all||r.category===typ)&&(zone===all||r.zone===zone)&&(!search||[r.name,r.category,r.zone,r.id,r.detail].join(' ').toLowerCase().includes(search.toLowerCase())))}
function pickList(){
 const rr=R.filter(inMode);
 const cfg=mode==='electric'?['POWER & WATER    /    V7','全屋水电','插座、给排水、网络与预留口。点编号看具体用途，柜内电源按检修位置预排。']:mode==='lights'?['LIGHTING    /    V6.1','照明与开关','32 套灯具、8 组灯带，另有两处浴霸。选开关可按键试灯。']:['SMART HOME    /    V6.1','感应与窗帘','门磁判断开关门，传感器判断明暗和经过。感应点可单独编辑坐标。'];
 body(head(...cfg)+'<input id="search2103" aria-label="搜索点位" placeholder="搜索编号、房间或用途" value="'+esc(search)+'"><div class="pair"><select id="zone2103" aria-label="分区">'+options(rr.map(r=>r.zone),zone)+'</select><select id="type2103" aria-label="类别">'+options(rr.map(r=>r.category),typ)+'</select></div>','','左上为入户方向 · X 向右，Y 向下 · H 为标高');
 $('search2103').oninput=e=>{search=e.target.value;chosen=null;drawList()};
 $('zone2103').onchange=e=>{zone=e.target.value;chosen=null;drawList();fit()};
 $('type2103').onchange=e=>{typ=e.target.value;chosen=null;drawList();fit()};
 drawList()
}
function drawList(){
 const matches=rows(),r=chosen;
 let detail='';
 if(r){
  const e=native(r),gone=!!r.nativeId&&!e,[x,y,z]=coords(r),autoH=(!z&&r.source==='V5')?r.heightLabel||(['灯带','灯具','感应'].includes(r.category)?'顶装':'待定'):(!z&&r.category==='待复核'?'待复测':''),h=autoH||(r.heightLabel&&r.z===z?r.heightLabel:z==null?'待量':('H '+z+' mm'));
  const control=[...(r.controls||[]),...(r.wirelessGroups||[])];
  const g=control.length?control:r.group?[r.group]:[];
  const [sheet,number]=recordSheet(r);
  detail='<div class="card '+(r.category==='待复核'?'warn':'')+'"><div class="kicker">'+esc(r.id)+' &nbsp;／&nbsp; '+esc(r.zone)+'</div><h3>'+esc(r.name)+'</h3><p>'+esc(r.detail)+'</p><div class="pair">'+$bar('doc:'+sheet+':'+number,'查图 · '+number+' 页',1)+$bar('goto','定位')+'</div>';
  if(r.id==='S01')detail+='<div class="pair">'+$bar('scene:1','左上 · 回家')+$bar('scene:11','右上 · 离家')+'</div>';
  if(r.keys) {
   const keys=r.keys.map((values,index)=>{
    const label='第 '+(index+1)+' 键';
    if(!values.length)return '<p>'+label+' · 空</p>';
    const names=values.map(id=>R.find(v=>v.group===String(id).padStart(2,'0'))?.name||id);
    const target=values.map(id=>String(id).padStart(2,'0')).join(',');
    return $bar('key:'+target,label+' · '+names.join('＋')+(r.wirelessGroups?.includes(target)?' · 无线':''));
   });
   detail+='<div class="stack">'+keys.join('')+'</div>';
  } else if(g.length)detail+='<div class="stack">'+g.map(t=>$bar('lamp:'+t,t+' '+(R.find(a=>a.group===t)?.name||'灯组').replace(/灯带$/,'')+(r.wirelessGroups?.includes(t)?' · 无线':''))).join('')+'</div>';
  detail+='<p>'+esc(h)+(e?.pts?' · 可在精细编辑中拖动折点':'')+'</p>';
  if(gone)detail+='<p>此点已在当前方案中删除，图集保留为历史基准。</p>';
  else if(Number.isFinite(x)&&Number.isFinite(y)){
   detail+='<div class="coords">'+[['X',x],['Y',y],['H',z]].map(([t,v])=>'<label>'+t+' / mm<input type="number" id="pos'+t+'" value="'+(t==='H'&&autoH?'':Math.round(v??0))+'" placeholder="'+(t==='H'?esc(autoH):'')+'" '+(t==='H'&&(v==null||r.structRef)?'disabled':'')+'></label>').join('')+'</div><div class="pair">'+$bar('apply','应用坐标',1)+(e?$bar('inspect','精细编辑'):'')+$bar('reset','撤销')+'</div>';
  }
  detail+='</div>'
 }
 $('list2103').innerHTML=detail+'<p style="margin-left:5px">匹配 '+matches.length+' 条 · 已选 '+esc(r?.id||'无')+'</p>'+matches.map(a=>'<button class="item '+(a===r?'chosen':'')+'" data-a="pick:'+R.indexOf(a)+'"><span class="tag" style="--ink:'+color(a)+'">'+esc(a.id)+'</span><span><b>'+esc(a.name)+'</b><small>'+esc(a.zone)+' · '+esc(a.category)+' · 第 '+a.page+' 页</small></span></button>').join('');
 $('list2103').scrollTop=0;stamp=''
}
function updatePoint(){
 const r=chosen,e=native(r),[x,y,h]=['X','Y','H'].map(t=>t==='H'&&$('posH').value===''?0:$('pos'+t).valueAsNumber);
 if(![x,y,h].every(Number.isFinite)||x< -1000||x>9100||y< -1300||y>13600||h< -500||h>3200){say('请检查坐标和标高，输入毫米数值');return}
 if(e){if(e.pts)e.pts=e.pts.map(p=>({x:p.x+x-e.x,y:p.y+y-e.y}));Object.assign(e,{x,y,h})}
 else if(struct(r)){Object.assign(struct(r),{x,y})}else{P().site2103??={};P().site2103[r.source+r.id]=[x,y,h]}
 D.commit();D.requestDraw();drawList();focus(r);say('已更新当前方案。图集原页保持原样。')
}
function picked(n){
 chosen=R[n];drawList();if(viewGoal==='3d'||A.transitioning)changeView('2d',()=>focus(chosen));else focus(chosen)
}
function routes(){
 const buttons={power:'强电',weak:'网络',water:'冷热水',drain:'排水及浓水',light:'照明主线',signal:'灯控关系',all:'全部'};
 let lines=getLines();
 const seen=new Set();
 const list=lines.map((p,i)=>'<button class="item" data-a="route:'+i+'"><span class="tag" style="--ink:'+p.color+'">'+esc(p.short)+'</span><span><b>'+esc(p.title)+'</b><small>'+esc(p.meta)+'</small></span></button>').join('');
 body(head('REFERENCE LINES    /    2103','管线与控制关系','图集走向仅供协调，虚线含待核路线或信号。网线与强电、冷水与照明线两处并行段需现场复核。')+'<div class="stack">'+Object.keys(buttons).map(k=>$bar('system:'+k,buttons[k],activeLines===k)).join('')+'</div><div class="pair">'+$bar('doc:V7:2','V7.2 走线总图')+$bar('doc:详照:5','照明回路')+'</div>','<div class="card warn">原图参考层保留图集折点。精细编辑里的管线可单独改，待测的主卫排水只作参考。电竞桌网线与强电、冷水与照明的部分平行段需分开复核，勿按示意折线开槽。</div>'+list,'选一条查看范围 · 3D 透视查看已建模的线路');
 stamp=''
}
function getLines(){
 const arr=[];
 if(activeLines==='signal'){
  for(const l of data.signals)arr.push({pts:l.pts,color:l.color,dash:l.signal,short:l.name,title:l.groups.map(g=>R.find(e=>e.group===g)?.name||g).join('、'),meta:'照明详图 · 第 '+l.id.split('-')[1]+' 页 · '+(l.signal?'信号':'灯控关系')});
  return arr
 }
 for(const r of data.routes){
  if(activeLines!=='all'&&activeLines!==r.sys&&!(activeLines==='water'&&['cold','hot'].includes(r.sys)))continue;
  arr.push({pts:r.pts,color:pathColor[r.key]||pathColor[r.sys],dash:r.dashed,short:r.circuit,title:r.label,meta:'V7 · 第 2 页 · '+(r.via==='ceil'?'走顶':'走地')+(r.dashed?' · 原图虚线':'')})
 }
 if(['light','all'].includes(activeLines))for(const p of data.paths)for(const [j,pts] of [p.pts,...p.branches].entries())arr.push({pts,color:p.color,short:p.id,title:p.name+(j?' 支线':''),meta:'照明详图 · 第 5 页 · 走顶'});
 return arr
}
let selectedLine=-1;
function showLine(i){
 selectedLine=i;const p=getLines()[i],xs=p.pts.map(z=>z[0]),ys=p.pts.map(z=>z[1]),a=Math.min(...xs),b=Math.max(...xs),c=Math.min(...ys),d=Math.max(...ys);
 changeView('2d',()=>{V.s=Math.min((V.W-80)/(b-a+1300),(V.H-80)/(d-c+1300));V.ox=V.W/2-(a+b)/2*V.s;V.oy=V.H/2-(c+d)/2*V.s;D.requestDraw();stamp=''});
 dock.querySelectorAll('.item').forEach((b,j)=>b.classList.toggle('chosen',j===i))
}
function groupLight(g,on){
 for(const r of R)if(r.group===g){const e=native(r);if(e){S.lampLevel.set(e.id,on?1:0);if(r.cct)S.lampCCT.set(e.id,r.cct)}}
}
function lightSet(){
 return [...new Set(R.filter(r=>r.group&&(S.lampLevel.get(native(r)?.id)||0)>0).map(r=>r.group))]
}
function lampPreview(index){
 const sc=SS[index];if(!sc)return;
 scene=index;
 function go(){
  if(!lightPreview){S.lighting.time=19.5;S.setLighting();S.setAllLamps(false);lightPreview=true}
  sc.off.forEach(g=>groupLight(g,false));sc.on.forEach(g=>groupLight(g,true));D.markLights();S.renderNow();scenes();stamp=''
 }
 if(mode!=='scene')enter('scene',go);else if(!S.ready||A.view==='2d'||A.transitioning)changeView('split',go);else go()
}
function scenes(){
 const sel=SS[scene],on=lightSet();
 body(head('MI HOME    /    12 SCENES','米家场景模拟','只在网页内试灯，不操作实际设备。首次从夜间熄灯开始，未指定灯组保留上一次状态。')+'<div class="pair">'+$bar('dark','夜间全熄')+$bar('day','白天')+$bar('doc:详照:29','查场景表')+'</div>',
 (sel?'<div class="card"><b>'+esc(sel.name)+'</b><p>'+esc(sel.detail)+'</p><small>当前点亮　'+esc(on.join('、')||'无')+'</small></div>':'')+'<div class="stack">'+SS.map((v,i)=>$bar('scene:'+i,v.name,i===scene)).join('')+'</div><h3>逐组试灯</h3><div class="stack">'+[...new Set(R.map(r=>r.group).filter(Boolean))].sort().map(g=>$bar('lamp:'+g,g+' '+R.find(e=>e.group===g).name,false,on.includes(g)?'isOn':'')).join('')+'</div>',
 '本页按照明册第 29 页分组模拟 · 通用 3D 开关只演示整组')
}
function lamp(g){
 const targets=g.split(',');
 const go=()=>{if(!lightPreview){S.lighting.time=19.5;S.setLighting();S.setAllLamps(false);lightPreview=true}
  const lit=lightSet(),on=!targets.every(id=>lit.includes(id));
  targets.forEach(id=>groupLight(id,on));D.markLights();S.renderNow();stamp='';if(mode==='scene'){scene=-1;scenes()}else say(targets.join('、')+' 组已'+(on?'点亮':'关闭')+'，切到 3D 可查看灯效')
 };
 if(!S.ready||A.view==='2d'||A.transitioning)changeView('split',go);else go()
}
function docs(){
 const index=[['原设计 · 9 页','图纸',[[1,'原始结构与尺寸'],[3,'原始吊顶'],[5,'家具布置与原始选型'],[9,'新建墙体']]],['全屋水电 V7.2 · 95 页','V7',[[1,'点位平面'],[2,'走线与走水'],[3,'全册目录'],[4,'玄关'],[5,'岛台与烟灶'],[12,'水槽柜与设备'],[16,'厨下水路串联'],[27,'洗烘一体柜与茶吧 RO 联查'],[28,'中柜电源与冷水墙口'],[31,'茶吧 RO 位与接口'],[32,'冷水去、浓水回俯视'],[33,'地面走管剖面'],[34,'中柜双排定位'],[35,'RO 排水节点'],[37,'取水回排放样与验收'],[38,'次卫干区'],[43,'电竞房'],[50,'衣帽间'],[55,'主卧'],[69,'主卫外盆与马桶'],[72,'800 库'],[75,'电视墙'],[79,'阳台'],[85,'主卫排水待测'],[92,'备选存档 · 不计入本版']]],['照明与智能控制 V6.1 · 44 页','详照',[[1,'施工目录'],[2,'全屋灯位'],[3,'开关定位'],[4,'感应与窗帘'],[5,'分路走向'],[6,'玄关'],[7,'厨房'],[8,'餐厅茶吧'],[9,'客厅灯槽'],[10,'阳台'],[11,'洗烘与次卫干区'],[12,'次卫湿区'],[13,'电竞房'],[14,'衣帽间'],[15,'800 库'],[16,'主卧'],[17,'主卫外盆'],[18,'主卫淋浴'],[19,'立面定位'],[22,'面板定位'],[26,'餐吊双控与 J3'],[27,'灯带与驱动'],[28,'设备清单'],[29,'米家场景'],[31,'验收'],[32,'复尺填写'],[33,'分区控制大样'],[37,'面板按键详图'],[38,'增补复尺'],[39,'水槽吊灯与岛台留线'],[40,'阳台、800 库与主卫隔墙'],[41,'阳台、家政与卧室按键'],[42,'感应与无线键验收'],[43,'智能设备接入与供电'],[44,'设计决定与待核事项']]]];
 body(head('DRAWINGS    /    2103','图纸与待核项','原设计用于对照。全屋照明和全屋水电分别按专业查阅。'),
 '<div class="card warn"><b>本版是设计预览</b><p>主卫外盆排水、坑距及渗漏需现场复核。隐藏门朝内开，门轴和门套暂排。房间净面积由模型计算，不作为产权数据。</p>'+$bar('doc:V7:85','查看排水待核页')+'</div>'+
 index.map(([n,src,ls])=>'<h3>'+n+'</h3>'+ls.map(([p,n])=>'<button class="item" data-a="doc:'+src+':'+p+'"><span class="tag">'+String(p).padStart(2,'0')+'</span><b>'+n+'</b></button>').join('')).join('')+'<h3>建模说明</h3>'+[...P().comments.map(v=>v.text),...data.notes].map(t=>'<p>'+esc(t)+'</p>').join(''),
 '原图与图集已内置，可离线查看和保存')
}
function enter(m,cb){
 nearChoice='';nearJob++;
 if(lightPreview&&m!=='scene'&&S.ready){S.lighting.time=14;S.setLighting();S.setAllLamps(false);D.markLights();lightPreview=false;scene=-1}
 if(S.ready&&S.fp.active)S.exitFP(true);
 if(mode==='lines'&&m!=='lines'&&$('mepBtn')?.classList.contains('on'))$('mepBtn').click();
 const last=chosen;mode=m;chosen=null;typ=zone=all;search='';stamp='';selectedLine=-1;
 document.body.classList.toggle('hmEditing',m==='edit');document.body.classList.remove('hmDocked');
 dock.innerHTML='';dock.hidden=true;
 window.__clean2103=m!=='edit';window.__noDim2103=m!=='edit'&&!showDims;
 D.setTool('select');D.select(null);D.setLayer('layout');
 if(A.underlay){A.underlay.visible=false;D.emit('underlay')}
 if(m==='edit'){
   ++gen;viewGoal=A.view;topbar();D.requestDraw();
   if(last&&native(last)){D.setLayer('mep');q('#leftPanel [data-tab="mep"]')?.click();D.mepState.on=false;D.select('elec',native(last).id);D.requestDraw();say(last.id+' · '+last.name+'　｜　符号为通用型，接线与分键查 '+recordSheet(last)[0]+' 第 '+recordSheet(last)[1]+' 页');changeView('2d',()=>focus(last))}
   else{setTimeout(fit,180);if(cb)cb()}
   return
 }
 if(m==='finishes')finishes();if(m==='scene')scenes();
 if(m==='lines')routes();
 if(m==='ref')docs();
 if(['lights','electric','sensors'].includes(m))pickList();
 const goal=(m==='home'||m==='scene'||m==='finishes')&&innerWidth>870?'split':m==='scene'?'3d':'2d';
 changeView(goal,cb);topbar();D.requestDraw()
}
function render(){
 if(mode==='edit'||mode==='ref'||A.view==='3d'){if(map.childNodes.length)map.innerHTML='';return}
 const k=[mode,chosen?.id,activeLines,selectedLine,showNames,showDims,V.s,V.ox,V.oy,V.W,V.H].join('|');if(stamp===k)return;stamp=k;
 const X=x=>+(V.ox+V.s*x).toFixed(1),Y=y=>+(V.oy+V.s*y).toFixed(1);
 const line=(pts,col,w=2,dash=false,opacity=1)=>'<polyline points="'+pts.map(p=>X(p[0])+','+Y(p[1])).join(' ')+'" fill="none" stroke="'+col+'" stroke-width="'+w+'" stroke-linejoin="round" stroke-linecap="round" opacity="'+opacity+'" '+(dash?'stroke-dasharray="6 4"':'')+'/>';
 let html='';
 if(mode==='home'||mode==='finishes'){
  if(!A.underlay?.visible)for(const [n,x,y] of [['玄关',7070,1690],['厨房',5340,1340],['次卫',3330,2320],['电竞房',1510,4200],['餐厅',6210,3610],['800 库',4060,5580],['衣帽间',2440,6610],['客厅',5680,6840],['主卧',2090,9110],['主卫',3730,10660],['阳台',5850,10130]]){
   const a=X(x),b=Y(y),w=n.length*12+14;
   html+='<g><rect x="'+(a-w/2)+'" y="'+(b-10)+'" width="'+w+'" height="20" rx="5" fill="#fffffc" opacity=".9"/><text x="'+a+'" y="'+(b+4)+'" text-anchor="middle" fill="#244539" style="stroke:none">'+n+'</text></g>'
  }
 }else if(mode==='lines'){
  getLines().forEach((p,i)=>{const sel=selectedLine===i,op=selectedLine<0||sel?1:.16;html+=line(p.pts,'#fff',sel?6:4,p.dash,op*.88)+line(p.pts,p.color,sel?3.5:2.3,p.dash,op)});
 }else{
  const sceneOn=mode==='scene'?lightSet():null;
  if(chosen){const groups=chosen.group?[chosen.group]:[...(chosen.controls||[]),...(chosen.wirelessGroups||[])];for(const l of data.signals)if(l.groups.some(g=>groups.includes(g)))html+=line(l.pts,l.color,2,l.signal,.8)}
  const occupied=[];
  const vis=sceneOn?R.filter(r=>r.group):rows();
  if(chosen){vis.sort((a,b)=>Number(b===chosen)-Number(a===chosen))}
  for(const r of vis){
   const obj=native(r);if(r.nativeId&&!obj)continue;
   const [x,y]=coords(r);if(!Number.isFinite(x)||!Number.isFinite(y))continue;
   const a=X(x),b=Y(y);if(a< -30||a>V.W+30||b< -30||b>V.H+30)continue;
   const on=sceneOn?.includes(r.group),c=sceneOn?(on?'#db8519':'#a19c90'):color(r),sel=r===chosen,rad=sel?7:on?6:4.5;
   if(obj?.pts)html+=line(obj.pts.map(p=>[p.x,p.y]),c,sel?5:3);
   if(on||sel)html+='<circle cx="'+a+'" cy="'+b+'" r="'+(sel?15:12)+'" fill="'+c+'" opacity=".26"/>';
   html+='<g data-p="'+R.indexOf(r)+'"><title>'+esc(r.id+' '+r.name)+'</title><circle cx="'+a+'" cy="'+b+'" r="'+rad+'" fill="'+c+'" stroke="white" stroke-width="1.5"/>';
   if(!sceneOn&&(showNames||sel)){
    const width=7*r.id.length+4;
    for(const [dx,dy] of [[8,4],[-width-6,4],[8,-9],[-width-6,17],[8,18],[-width-6,-10]]){
     const u=a+dx,v=b+dy;
     if(u<0||u+width>V.W||v<12||v>V.H||occupied.some(([i,j,w])=>Math.abs(j-v)<13&&i<u+width&&u<i+w))continue;
     occupied.push([u,v,width]);html+='<text x="'+u+'" y="'+v+'" fill="'+c+'">'+esc(r.id)+'</text>';break
    }
   }
   html+='</g>'
  }
 }
 map.innerHTML=html
}
function event(e){
 const el=e.target.closest('[data-mode],[data-a],[data-p]');if(!el)return;
 if(el.dataset.mode){enter(el.dataset.mode);return}
 if(el.dataset.p){const r=R[+el.dataset.p];if(mode==='scene')lamp(r.group);else picked(+el.dataset.p);return}
 const [k,a,b]=el.dataset.a.split(':');
 if(k==='save'){
  const a=document.createElement('a'),url=URL.createObjectURL(new Blob([JSON.stringify(P(),null,2)],{type:'application/json'}));a.href=url;a.download='万科金色梦想2103-我的方案.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),6000);say('已导出当前方案。可在精细编辑的更多菜单中导入 JSON。');return
 }
 if(k==='wood')enter(mode==='finishes'?'home':'finishes');
 else if(['palette','floors','wet','walnuts'].includes(k))finishSet(k,a);
 else if(k==='doc')openDoc(a,+b);
 else if(k==='prev'||k==='next')openDoc(docSource,docPage+(k==='next'?1:-1));
 else if(k==='close'){pdf.innerHTML='';pdf.hidden=true}
 else if(k==='view'){nearChoice='';nearJob++;if(S.ready&&S.fp.active)S.exitFP(true);changeView(a);topbar()}
 else if(k==='fit'){nearChoice='';nearJob++;if(S.ready&&S.fp.active)S.exitFP(true);selectedLine=-1;changeView(A.view)}
 else if(k==='overlay'){if(!A.underlay){say('正在加载底图，请稍候');return}A.underlay.visible=!A.underlay.visible;A.underlay.opacity=.8;D.emit('underlay');D.requestDraw();stamp='';if(A.view!=='2d')changeView('2d');topbar()}
 else if(k==='dims'){showDims=!showDims;window.__noDim2103=!showDims;D.requestDraw();fit();topbar()}
 else if(k==='pick')picked(+a);
 else if(k==='goto'){if(A.view==='3d')changeView('2d',()=>focus(chosen));else focus(chosen)}
 else if(k==='apply')updatePoint();
 else if(k==='reset'){D.undo();drawList();stamp=''}
 else if(k==='inspect')enter('edit');
 else if(k==='scene')lampPreview(+a);
 else if(k==='lamp'||k==='key')lamp(a);
 else if(k==='day'||k==='dark'){
  const go=()=>{scene=-1;lightPreview=k==='dark';S.lighting.time=lightPreview?20.5:14;S.setLighting();S.setAllLamps(false);D.markLights();scenes();stamp=''};
  if(A.view==='2d'||!S.ready)changeView('3d',go);else go()
 }
 else if(k==='names'){showNames=!showNames;stamp='';topbar()}
 else if(k==='system'){activeLines=a;selectedLine=-1;routes();if(A.view==='3d')changeView('2d');else fit()}
 else if(k==='route')showLine(+a);
 else if(k==='perspective'){
  if(activeLines==='signal'){say('灯控关系只在 2D 叠加，3D 请选照明主线。');return}
  D.mepView(activeLines);changeView('3d',()=>{if(!$('mepBtn').classList.contains('on'))$('mepBtn').click();S.syncMep3D();S.renderNow();say('仅显示可建模的管线。原图虚线和未确定走法请看 2D。')})
 }
}
[nav,bar,map,dock,pdf].forEach(el=>el.addEventListener('click',event));
for(const panel of [pdf,dock])for(const k of ['keydown','keyup','keypress'])panel.addEventListener(k,e=>{if(e.key==='Escape'&&!pdf.hidden){pdf.innerHTML='';pdf.hidden=true}e.stopPropagation()});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!pdf.hidden){pdf.innerHTML='';pdf.hidden=true;e.stopImmediatePropagation()}},true);
D.on2103('commit',()=>{stamp=''});D.on2103('underlay',()=>{stamp='';topbar()});
D.on2103('select',()=>{if(mode==='edit'||!A.sel?.id||A.sel.kind!=='elec')return;const e=P().elec.find(t=>t.id===A.sel.id);if(e?.ref2103){const r=R.find(t=>t.nativeId===e.ref2103);if(r)say(r.id+' · '+r.name)}});
const pin=document.createElement('div');pin.id='hmpin';$('pane3d').appendChild(pin);
const compare=document.createElement('img');compare.id='hmunder';compare.alt='第 5 页设计原图';$('pane2d').appendChild(compare);
let lastPin='',lastUL='',lastView='';
function auxiliaries(){
 const lays=A.underlay,vis=lays?.visible&&mode!=='edit'&&A.view!=='3d';
 if(vis){
  if(compare.getAttribute('src')!==lays.src)compare.src=lays.src;
  const track=[V.ox,V.oy,V.s,lays.x,lays.y,lays.mmPerPx].join('/');
  if(track!==lastUL){lastUL=track;Object.assign(compare.style,{left:(V.ox+V.s*lays.x)+'px',top:(V.oy+V.s*lays.y)+'px',width:(V.s*lays.mmPerPx*lays.imgW)+'px',height:(V.s*lays.mmPerPx*lays.imgH)+'px'})}
 }
 if(compare.hidden===!!vis)compare.hidden=!vis;
 const ok=chosen&&S.ready&&A.view!=='2d'&&mode!=='edit'&&!S.fp.active;
 if(!ok){if(!pin.hidden)pin.hidden=true;return}
 const camera=S.sceneRefs().camera,[x,y,z]=coords(chosen);if(![x,y].every(Number.isFinite)){pin.hidden=true;return}
 const altitude=Number(z)||(['灯具','感应','灯带','窗帘'].includes(chosen.category)?P().height-80:20);
 const v=camera.position.clone().set(x/1000,altitude/1000,y/1000).project(camera);
 if(Math.abs(v.x)>1||Math.abs(v.y)>1||Math.abs(v.z)>1){pin.hidden=true;return}
 const pane=$('pane3d'),pos=[Math.round((1+v.x)*pane.clientWidth/2),Math.round((1-v.y)*pane.clientHeight/2)];
 const key=pos.join('/')+chosen.id;
 if(lastPin!==key){pin.textContent=chosen.id+' · '+chosen.name;pin.style.left=pos[0]+'px';pin.style.top=pos[1]+'px';pin.style.background=color(chosen);lastPin=key}
 pin.hidden=false
}


function loop(){render();auxiliaries();requestAnimationFrame(loop)}
window.home2103={data,enter,openDoc,lightSet,picked,render,coords,native,fit,mode:()=>mode,view:()=>viewGoal};
if(!debug){enter('home');loop()}else{mode='edit';document.body.classList.add('hmEditing');topbar();loop()}
})()
