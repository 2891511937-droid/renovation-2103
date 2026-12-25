
// Continuous floor texture. Indexed by the physical plan, including the raised balcony.
function plank2103(ctx,tones){
 const rand=v0(187),S=512,count=12,b=S/count;
 ctx.save();ctx.fillStyle=tones[0];ctx.fillRect(0,0,S,S);
 for(let j=0;j<count;j++){
  const x=j*b,a=Math.round(rand()*281),step=210+Math.round(rand()*92);
  for(let half=0;half<2;half++){
   const top=a+(half?step:0),height=half?S-step:step;
   const tone=tones[Math.floor(rand()*tones.length)],grain=Math.floor(rand()*16380);
   for(const dy of [0,-S]){
    const y=top+dy;if(y>S||y+height<0)continue;
    ctx.save();ctx.beginPath();ctx.rect(x,y,b+.25,height+.3);ctx.clip();
    ctx.fillStyle=tone;ctx.fillRect(x-.5,y-.5,b+1,height+1);
    const ran=v0(grain),bend=(ran()-.5)*4.5,mid=y+height*(.25+ran()*.5);
    for(let h=0;h<46;h++){
     const xx=x+ran()*b;
     ctx.strokeStyle=ran()<.5?'rgba(101,67,35,.101)':'rgba(255,240,212,.19)';
     ctx.lineWidth=.35+ran()*.8;
     ctx.beginPath();ctx.moveTo(xx,y);
     ctx.bezierCurveTo(xx+bend,mid-65,xx-1.3+bend+ran()*3,mid+67,xx+(ran()-.5)*2,y+height);ctx.stroke()
    }
    ctx.fillStyle='rgba(86,63,38,.38)';ctx.fillRect(x,y,b,.79);ctx.fillRect(x,y,.79,height);
    ctx.fillStyle='rgba(255,249,237,.2)';ctx.fillRect(x+.9,y,.7,height);
    ctx.restore();
   }
  }
 }
 ctx.restore()
}
const wood2103=new Map();
function walnut2103(mesh,item){
 if(!mesh.isMesh||!item.opt?.walnut2103||!mesh.material?.isMeshStandardMaterial)return;
 const m=mesh.material,h={};m.color.getHSL(h,It);
 if(m.metalness>.24||m.transparent||m.emissiveMap||m.map||h.h*360<8||h.h*360>52||h.s<.13||h.l<.095||h.l>.78)return;
 const id=item.color+'|'+m.color.getHexString();
 if(!wood2103.has(id)){
  const m2=m.clone(),can=document.createElement('canvas');can.width=256;can.height=512;
  const ctx=can.getContext('2d'),rand=v0(803);
  ctx.fillStyle=item.color;ctx.fillRect(0,0,256,512);
  for(let i=0;i<650;i++){
   const xx=rand()*256,off=Math.sin(xx*.04)*5.2+rand()*.9;
   ctx.strokeStyle=rand()<.5?'rgba(221,184,150,.045)':'rgba(36,20,12,.071)';
   ctx.lineWidth=.25+rand()*1.3;ctx.beginPath();ctx.moveTo(xx,0);
   ctx.bezierCurveTo(xx-3+off,120,xx+5+off,368,xx,512);ctx.stroke();
  }
  const tex=new Si(can);tex.wrapS=tex.wrapT=D0;tex.colorSpace=It;tex.anisotropy=4;
  m2.map=tex;m2.color.setScalar(Math.min(1.12,Math.max(.63,.96+(h.l-.33)*.85)));
  m2.roughness=.62;m2.metalness=0;wood2103.set(id,m2)
 }
 mesh.material=wood2103.get(id);mesh.userData.noTheme=true;mesh.userData.walnut2103=true;
}

