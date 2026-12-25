
// 2103. All local models face +Z. Dimensions are metres, bases are at y=0.
const finishes3=new Map();
function print3(key,w,h,make,rough=.76,metal=0){
 if(finishes3.has(key))return finishes3.get(key);
 const can=document.createElement("canvas");can.width=w;can.height=h;make(can.getContext("2d"),w,h);
 const tex=new Si(can);tex.colorSpace=It;tex.anisotropy=6;tex.wrapS=tex.wrapT=D0;
 const mat=new s0({map:tex,color:"#ffffff",roughness:rough,metalness:metal});
 finishes3.set(key,mat);return mat
}
function weave3(type){
 return print3(type,512,512,(c,w,h)=>{
  c.fillStyle=type==="plaid"?"#e6dfd4":"#dcdad4";c.fillRect(0,0,w,h);
  if(type==="plaid"){c.fillStyle="rgba(101,68,49,.50)";
    for(let i=0;i<w;i+=32){c.fillRect(0,i,w,16);c.fillRect(i,0,16,h)}
  }else{c.fillStyle="#bfb8ad";for(let i=0;i<w;i+=42)c.fillRect(i,0,7,h)}
  const rand=v0(415);for(let i=0;i<2000;i++){c.fillStyle=rand()<.5?"#fff1":"#0001";c.fillRect(rand()*w,rand()*h,2,1)}
 })
}
function newFurniture3(g,t){
 const w=t.w/1000,h=t.h/1000,d=t.d/1000,z=d/2,r=w/2;
 const shell=(a,b,c,x,y,z,mat,rad)=>wt(g,a,b,c,x,y,z,mat,rad??.008);
 const disk=(x,y,z,rad,thick,mat)=>{const m=le(g,rad,rad,thick,0,0,0,mat,64);m.rotation.x=Math.PI*.5;m.position.set(x,y,z);return m};
 const steel=C("#9a9ca0",.32,.66),dark=C("#232526",.5,.21),silver=C("#bfc1c0",.39,.42);
 const tag=(m,label)=>{m.userData.face2103=label;return m};
 const finish=()=>{g.traverse(m=>{m.userData.fid=t.id;if(m.isMesh)m.userData.noTheme=true});return g};
 if(t.opt?.art3){focal3(g,t);return finish()}
 if(fixture2103(g,t))return finish();
 if(t.key==="mobileDisplay"){
   const a=w*.5625+.015,base=h-a,screenZ=t.w>1400?-.064:-.033,postZ=screenZ-.09;
   for(const x of [-w*.261,w*.261]){
     for(const foot of [-z+.042,z-.042]){
      const tyre=disk(0,0,0,.026,.021,dark);tyre.rotation.set(0,0,Math.PI/2);tyre.position.set(x,.026,foot);
      le(g,.009,.009,.021,x,.038,foot,steel)
     }
     shell(.043,.034,d,x,.054,0,steel,.009);
     shell(.036,base+a*.64-.083,.038,x,.083,postZ,steel,.007)
   }
   O(g,w*.554,.05,.044,0,base+.245,postZ+.025,dark);
   O(g,w*.554,.05,.044,0,base+.467,postZ+.025,dark);
   O(g,w*.61,.32,.038,0,base+a*.29,screenZ-.04,dark);
   shell(w,a,.046,0,base,screenZ,C("#17181a",.37,.24),.013);
   const glass=print3("tvGlass",768,432,(c,x,y)=>{
    const grad=c.createLinearGradient(0,0,x*.78,y);grad.addColorStop(0,"#2b3034");grad.addColorStop(.45,"#14191e");grad.addColorStop(.92,"#101418");c.fillStyle=grad;c.fillRect(0,0,x,y);
    for(let j=0;j<7;j++){c.fillStyle="rgba(230,240,251,"+(.035-j*.003)+")";c.beginPath();c.moveTo(9+j*46,0);c.lineTo(45+j*46,0);c.lineTo(-130+j*46,y);c.lineTo(-166+j*46,y);c.fill()}
   },.23,.05);
   tag(O(g,w-.023,a-.027,.004,0,base+.016,screenZ+.024,glass,false),'screen');
   O(g,.012,.002,.002,w*.42,base+.008,screenZ+.024,C("#b54933"),false);
   return finish()
 }
 if(t.key==="washerTower"){
   // Closed doors and controls stay inside the overall model envelope.
   const porcelain=C(t.color,.39,.045),glass=C("#222c34",.18,.24),band=C("#5b6369",.31,.4);
   for(let j=0;j<2;j++){
     const hh=h/2,y=j*hh;
     O(g,w-.02,.024,d-.066,0,y,-.016,dark);
     shell(w,hh-.018,d-.05,0,y+.016,-.025,porcelain,.012);
     shell(w-.012,hh-.159,.016,0,y+.03,z-.044,porcelain,.005);
     const cy=y+hh*.452;
     disk(0,cy,z-.032,w*.395,.018,band);disk(0,cy,z-.019,w*.379,.013,C("#16191c",.28,.35));
     tag(disk(0,cy,z-.011,w*.342,.011,glass),'drum');
     const rim=new fe(new ci(w*.345,.0035,7,64),steel);rim.position.set(0,cy,z-.004);g.add(rim);
     shell(w-.014,.107,.017,0,y+hh-.121,z-.043,porcelain,.006);
     O(g,w*.27,.043,.009,.17,y+hh-.089,z-.033,dark,false);
     O(g,.123,.0018,.002,-.178,y+hh-.07,z-.032,band,false);
     disk(.004,y+hh-.068,z-.029,.034,.02,silver);disk(.004,y+hh-.068,z-.017,.027,.005,band)
   }
   return finish()
 }
 if(t.key==="fridgeFrench"){
   const enamel=C(t.color,.42,.05),inside=C("#c4c6c6",.53,.1),pull=C("#837973",.42,.38);
   O(g,w-.042,.055,d-.05,0,0,0,dark);shell(w,h-.046,d-.067,0,.046,-.0335,inside,.012);
   for(const row of [[.054,h*.19],[h*.19+.014,h*.42],[h*.42+.017,h-.003]]){
    const top=row[0]>.40*h;
    const width=top?(w-.012)/2:w-.006;
    for(const x of (top?[-w/4,w/4]:[0])){
     tag(shell(width,row[1]-row[0],.064,x,row[0],z-.032,enamel,.009),'fridge');
     O(g,width-.01,.01,.008,x,top?row[0]+.002:row[1]-.012,z-.009,pull,false)
    }
   }
   O(g,.071,.011,.002,-.126,h*.932,z+.001,steel,false);
   return finish()
 }
 if(t.key==="deskBench2"){
   shell(w,.03,d,0,h-.03,0,C(t.color,.54),.007);
   for(const x of [-r+.063,r-.063]){
    for(const p of [-z+.068,z-.068])O(g,.038,h-.03,.042,x,0,p,dark);
    O(g,.04,.032,d-.098,x,h-.063,0,dark)
   }
   O(g,w-.14,.031,.03,0,h-.066,-z+.07,dark);
   return finish()
 }
 if(t.key==="bed18"){
   const walnut=C("#684332",.56),flax=C("#dedbd4",.92),quilt=C("#f0eeea",.92);
   for(const x of [-r+.084,r-.084])for(const p of [-z+.11,z-.11])le(g,.03,.023,.165,x,0,p,walnut);
   shell(w,.17,d-.04,0,.135,.02,walnut,.025);shell(w-.024,.234,d-.082,0,.294,.039,flax,.055);
   uv3(shell(w-.014,.52,.088,0,.416,-z+.097,weave3("bedStripe"),.038),"back");
   shell(w-.024,.102,d*.69,0,.512,z-d*.355,quilt,.047);
   uv3(shell(w-.016,.053,d*.225,0,.6,z-d*.14,weave3("plaid"),.022),"top");
   for(const a of [-1,1]){
    const pi=shell(w*.41,.165,.392,a*w*.228,.518,-z+.369,quilt,.078);pi.rotation.x=.13;
    uv3(shell(w*.358,.096,.248,a*w*.229,.575,-z+.547,weave3("bedStripe"),.045),"top").rotation.x=.15
   }
   return finish()
 }
 if(t.key==="roundTable"){
   const rad=Math.min(r,z);
   le(g,rad*.38,rad*.41,.025,0,0,0,steel,48);le(g,.083,.087,h-.06,0,.023,0,C("#69412e"),36);
   le(g,rad,rad,.032,0,h-.04,0,C("#7c5138",.45),64);le(g,rad-.002,rad-.002,.009,0,h-.009,0,C("#dedbd3",.4),64);
   return finish()
 }
 return null
}
function originalSurface3(mesh,item){
 if(!mesh.isMesh)return;
 if(['curtain','blinds','bed18','mobileDisplay','fridgeFrench','washerTower','sofa','loveseat','armchair','counter','kitchenIsland','vanity','dishwasher','mirrorCabinet','mirror','ledMirror','waterDispenser','deskBench2','roundTable','gamingChair','smartToilet','bathHeater','squatToilet','gasHeater','purifier','showerScreen','showerSet','projector','chair','plant','litterBox'].includes(item.key)||item.type==="free"||item.opt?.walnut2103)mesh.userData.noTheme=true
}

