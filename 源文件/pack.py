from pathlib import Path
import json,re,sys
here=Path(__file__).resolve().parent
def read(n):return (here/n).read_text(encoding='utf-8-sig')
html=read('base.html')
def sub(a,b):
    global html
    if html.count(a)!=1:raise RuntimeError((a,html.count(a)))
    html=html.replace(a,b)
sub('location.search.includes("debug")&&(window.__designer={sizeUi:Wz,','(window.__designer={inside3:(x,y,yaw,pitch)=>{ys=null;Object.assign(he,{x,y,yaw,pitch,z:0,ez:0,active:true});zt.enabled=false;tz();bh(true);ui.time=14;u1=0;Va();fu();sz(0);Fr=true;ic()},on2103:w0,mepState:a0,quickView2103:t=>{if(t!==k.view){if(t!=="2d")qT();if(he.active)_o(!0);A2.dataset.view=t;k.view=t;document.querySelectorAll("#viewSeg button").forEach(e=>e.classList.toggle("on",e.dataset.view===t));Nt("view");ct()}},markLights:()=>{P3=!0;em.clear();J8();if(L0)sB(kt,lt.position)},sizeUi:Wz,')
sub('return{id:h,kind:u.kind,x:p[0],y:p[1],rot:u.rot??0,h:u.h??yt[u.kind].h,','return{id:h,ref2103:u.id,kind:u.kind,x:p[0],y:p[1],rot:u.rot??0,h:u.h??yt[u.kind].h,')
sub('t.mep&&(n.mep={...t.mep.power?', 't.mep&&(n.mep={only2103:true,...t.mep.power?')
sub('o=t.runs.filter(w=>!i.has(w.key)).map','o=t.runs.filter(w=>!e.mep?.only2103&&!i.has(w.key)).map')
sub('u&&((Z=a.comments)!=null&&Z.length)', 'u&&!window.__clean2103&&((Z=a.comments)!=null&&Z.length)')
sub('function tT(t){const e=k.plan.comments||[];', 'function tT(t){if(window.__clean2103)return null;const e=k.plan.comments||[];')
sub('if(!Rr(D)||!D.labels.length)continue;const $=D.labels[0]', 'if(!Rr(D)||!D.labels.length||u&&window.__clean2103)continue;const $=D.labels[0]')
sub('u=o.ui,h=o.mode;$t=o.textScale', 'u=o.ui,h=o.mode;if(u&&window.__noDim2103)o={...o,noDims:!0};$t=o.textScale')
sub('showIssues:!0,showPassage:!1','showIssues:!1,showPassage:!1')
sub('t.fillStyle=u?"#eef0f3":"#ffffff"', 't.fillStyle=u?"#f3f3ef":"#ffffff"')
sub('Math.max(t.w,t.h)/1e3*1.45),p:.88,t:0','Math.max(t.w,t.h)/1e3*1.60),p:.48,t:-.09')
sub('u&&k.opts.showIssues)for(const D of k.issues)D.level','u&&!window.__clean2103&&k.opts.showIssues)for(const D of k.issues)D.level')
sub('u&&k.opts.showIssues)for(const D of k.issues){if','u&&!window.__clean2103&&k.opts.showIssues)for(const D of k.issues){if')
sub('if(h==="layout"&&u){for(const z of a.furniture)if((G=z.opt)','if(h==="layout"&&u&&!window.__clean2103){for(const z of a.furniture)if((G=z.opt)')
sub('id:jt(),kind:u.kind,x:u.at[0],y:u.at[1],w:u.w??wn','id:jt(),ref2103:u.ref2103,kind:u.kind,x:u.at[0],y:u.at[1],w:u.w??wn')
sub('qn.intensity=c?.1:.22+u*.3','qn.intensity=c?.48:.22+u*.3')
sub('t.intensity=.55;else','t.intensity=1.1;else')
sub('s.transparent=!0,s.opacity=.18,s.depthWrite=!1','s.transparent=!0,s.opacity=.12,s.depthWrite=!1')
sub('function nc(){L0&&(QU(ch),','function nc(){L0&&(Fr=!0,QU(ch),')
sub('const f=o(c.sys),u=z9[c.sys]*(c.sw?.7:1)','const f=o(c.sys),u=z9[c.sys]*(c.sw?.7:1)*(window.__clean2103?2.6:1)')
sub('Math.max(12,Math.max(t.w,t.h)/1e3*1.60),p:.48,t:-.09','Math.max(12,Math.max(t.w,t.h)/1e3*1.60),p:.48,t:-.09')
sub('Yi(jo(),1400,','Yi(jo(),570,')
sub('Yi(Qu(o,n.width,n.height),1100,s)','Yi(Qu(o,n.width,n.height),480,s)')
sub('const So={oak:{name:"橡木地板",tile:1200,rough:.7,make:t=>L2(t,8,["#d4b28c","#caa47c","#d8b893","#c9a57f","#d1ad86"],"#a07c58",7)},',read('wood.js')+"""
const So={
oak:{name:"自然木色",tile:2160,rough:.72,make:t=>plank2103(t,["#986a4b","#a97854","#af7c57","#9e7052","#986947","#aa7d59","#a36e4e"])},
oakPale:{name:"浅木色",tile:2160,rough:.72,make:t=>plank2103(t,["#dfc9af","#e5ceb1","#decaaf","#dbc2a3","#e0cbad","#e8d4b8"])},
oakHoney:{name:"深茶木色",tile:2160,rough:.72,make:t=>plank2103(t,["#81583e","#8b5f43","#885d40","#95674b","#8c6148","#895740"])},
""")
sub('XU=["oak","walnut","herring"]','XU=["oak","oakPale","oakHoney","walnut","herring"]')
sub('case"floor":c(B9(lu(n.mat),"f"+n.mat,YU(i,n.mat)));break;', 'case"floor":c(n.mat?.startsWith("oak")&&i.id==="midcentury"?WB(n.mat):B9(lu(n.mat),"f"+n.mat,YU(i,n.mat)));break;')
sub('const u=Number(Lt(e,"rx",0)),h=Number(Lt(e,"ry",0));',"""
if(e.key==="freePlatform"&&e.opt?.oak2103){
 const code=e.opt.oak2103,span=So[code].tile/1000,q=new eo(n,i).rotateX(-Math.PI/2),p=q.attributes.position,uv=q.attributes.uv;
 for(let j=0;j<p.count;j++)uv.setXY(j,(p.getX(j)+e.x/1000)/span,-(p.getZ(j)+e.y/1000)/span);
 const m=new fe(q,new s0({map:WB(code),roughness:.72}));m.position.y=s+.00075;m.receiveShadow=true;m.userData.role="floor";m.userData.mat=code;f.add(m)
}
const u=Number(Lt(e,"rx",0)),h=Number(Lt(e,"ry",0));""")
sub('t.fillStyle=U?"rgba(188,216,234,.35)":N==="water"','t.fillStyle=e.opt?.oak2103?"rgba(0,0,0,0)":U?"rgba(188,216,234,.35)":N==="water"')
assert html.count('n.traverse(u=>u.userData.fid=t.id)')==2
html=html.replace('n.traverse(u=>u.userData.fid=t.id)','n.traverse(u=>{u.userData.fid=t.id;walnut2103(u,t)})')


sub('function yU(t,e){',read('details.js')+'\n'+read('fixtures.js')+'\n'+read('model3.js')+'\nfunction yU(t,e){')
sub('if(t.type==="free"||c&&oO(n,t,c))return','if(newFurniture3(n,t))return n;if(t.type==="free"||c&&oO(n,t,c))return')
assert html.count('walnut2103(u,t)')==2
html=html.replace('walnut2103(u,t)','walnut2103(u,t);originalSurface3(u,t)')
sub('const r=-.054,l=s.h/1e3;if(o.wall){','const r=["uE16F","uE16N"].includes(s.ref2103)?.046:s.ref2103?.startsWith("V5-S")?.006:-.054,l=s.h/1e3;if(o.wall){')
sub('const d=s.kind==="panel"||s.kind==="weak",p=bs.includes(s.kind);','const d=s.kind==="panel"||s.kind==="weak"&&s.ref2103!=="uE16F",p=bs.includes(s.kind);')
sub('case"mobileDisplay":l(-o,-a,i,Math.min(100,s),4,"#293443"),c(0,-a+100,0,a),c(-o*.65,a-30,o*.65,a-30);break;', '''case"mobileDisplay":{const z=e.w>1400?-64:-33;l(-o,z-23,i,46,5,"#24282b");for(const x of [-i*.261,i*.261])l(x-19,-a,38,s,9,"#71777b");t.fillStyle="#147464";t.beginPath();t.moveTo(-60,z+60);t.lineTo(60,z+60);t.lineTo(0,z+125);t.closePath();t.fill();break}''')
sub('case"washerTower":return c(-o,-a,i,s,20,r),u(0,s*.05,l*.3),u(0,s*.05,l*.18),f(-o,-a+60,o,-a+60),!0;','''case"washerTower":return c(-o,-a,i,s,20,r),u(0,s*.05,l*.3),u(0,s*.05,l*.18),f(-o,a-32,o,a-32),t.fillStyle="#147464",t.beginPath(),t.moveTo(-62,a-103),t.lineTo(62,a-103),t.lineTo(0,a-40),t.closePath(),t.fill(),!0;''')
sub('kt.environment=es.env&&s>.45?es.env:null;const l=new B(he.x','kt.environment=es.env&&s>.45?es.env:null;if(es.env){qn.intensity=1.39+.20*s;qn.color.set("#fffefb");qn.groundColor.set("#e4e1dd");Pr.intensity=.36;kt.environment=es.env;kt.environmentIntensity=.39}else{kt.environmentIntensity=1}const l=new B(he.x')
sub(',!he.active){qn.intensity=es.hemi',',!he.active){kt.environmentIntensity=1;qn.intensity=es.hemi')
sub('t.color.setRGB(1,.95-v*.33,.88-v*.55),t.intensity=.9+u*3.1','t.color.setRGB(1,.973-v*.23,.939-v*.4),t.intensity=.82+u*2.6')
sub('const d=le(a,.06,.28,.22,0,c-.92,0,C("#1f2226",.4,.6,{side:Gt}));d.castShadow=!1,le(a,.2,.2,.01,0,c-.93,0,f,24).castShadow=!1,h=10','''const d=new fe(new ni(.232,48,16,0,Math.PI*2,0,Math.PI/2),C("#eeeae4",.37,0,{side:Gt}));d.position.y=c-.96;d.userData.noTheme=true;a.add(d);const red=new fe(new ni(.056,24,14),C("#a53526",.3));red.position.y=c-.687;red.userData.noTheme=true;a.add(red);le(a,.225,.225,.009,0,c-.965,0,f,48).castShadow=!1;h=10''')


sub('O(t,n+.02,.04,i+.02,0,s-.04,0,C("#e9e6e1",.3))','O(t,n+.02,.04,i+.02,0,s-.04,0,C("#e6e6e3",.3))')
sub('fabric:["#d9a441","#2f7470","#b8582f","#8c6f4e"]','fabric:["#e0dfdc","#52645e","#995245","#846c56"]')
sub('<body>','<style>'+read('skin.css')+'</style><body>')
nav="""<div id="hmnav"><div class="sig"><svg viewBox="0 0 32 32" fill="none" stroke-width="1.7"><path d="M2 29V11L16 3l14 8v18H2Zm6-1V13l8-5 8 5v15M8 17h9v12m0-8h7"/></svg><div><b><span class="long">万科金色梦想　</span>2103</b><small>V3 / LIGHTING V6.1</small></div></div><nav>"""
for mid,label in [('home','全屋预览'),('lights','灯位与开关'),('electric','水电点位'),('sensors','感应与窗帘'),('lines','管线'),('scene','试灯'),('ref','图集与说明')]:
    nav+='<button data-mode="'+mid+'">'+label+'</button>'
nav+='</nav><div class="sep2103"></div><button data-a="save" class="hmSave">保存方案</button><button data-mode="edit" class="hmEdit">精细编辑</button></div><div id="hmbar"></div>'
sub('<div class="app">\n<header>', '<div class="app">\n'+nav+'<header>')
sub('<canvas id="c2d" tabindex="0"></canvas>', '<canvas id="c2d" tabindex="0"></canvas><svg xmlns="http://www.w3.org/2000/svg" id="hmmap"></svg>')
sub('<aside class="right" id="inspector"></aside>', '<aside class="right" id="inspector"></aside><div id="hmdock" hidden></div>')
def data(k,n):
    return '<script type="application/json" id="'+k+'">'+read(n).replace('<',r'\u003c')+'</script>'
sub('</body>', '<div id="hmtoast"></div><div id="hmpdf" hidden></div>'+data('projectData','project.json')+data('booksData','docs.json')+'<script>window.addEventListener("DOMContentLoaded",function(){\n'+read('app.js')+'\n});</script></body>')
html+='\n<!-- house-plan-designer · https://github.com/ZWD11/house-plan-designer\n'+read('house-plan-designer-LICENSE.txt')+'\n-->\n'
out=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else here/'home.html'
out.write_text(html,encoding='utf8')
print('2103',out.stat().st_size)

