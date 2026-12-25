function focal3(g,t){
 const w=t.w/1000,h=t.h/1000,d=t.d/1000;
 const make=(k,x,y,a,b)=>{
  const tex=print3('paper-'+k,480,590,(c,W,H)=>{
   c.scale(W/480,H/590);c.fillStyle=['#e7dfc5','#e6dcc8','#eae4d9','#f3ebdc'][k];c.fillRect(0,0,480,590);
   const rect=(x,y,w,h,C)=>{c.fillStyle=C;c.fillRect(x,y,w,h)};
   const circle=(x,y,r,C)=>{c.fillStyle=C;c.beginPath();c.arc(x,y,r,0,2*Math.PI);c.fill()};
   const poly=(pts,C)=>{c.fillStyle=C;c.beginPath();pts.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.closePath();c.fill()};
   if(k===0){
    circle(276,222,125,'#bf5b3e');rect(93,194,123,311,'#354c41');circle(155,195,62,'#354c41');rect(216,364,172,141,'#202f43');circle(309,364,78,'#202f43')
   }else if(k===1){
    for(let j=0;j<7;j++)rect(56+j*54,66,24,458,'#325046');
    circle(240,286,118,'#e9dcc0');circle(232,283,84,'#d69234')
   }else if(k===2){
    rect(50,55,380,470,'#22435e');circle(257,203,106,'#bf4835');poly([[60,381],[183,244],[300,354],[408,290],[408,497],[60,497]],'#dbb264');
    poly([[72,409],[212,312],[338,423],[408,385],[408,497],[72,497]],'#486b55')
   }else{
    circle(170,249,146,'#d2a164');poly([[50,370],[162,279],[290,378],[438,257],[438,520],[50,520]],'#6c7257');
    poly([[50,457],[162,357],[313,455],[438,332],[438,520],[50,520]],'#a95837');
    circle(290,159,58,'#9f492d')
   }
   const rr=v0(343);for(let j=0;j<4200;j++)rect(rr()*480,rr()*590,1.5,1.5,rr()>.5?'#fff1':'#1915120d')
  });
  O(g,a,b,d*.8,x,y-b/2,-d*.10,C(k===1?'#4e4036':'#754930'),false);
  O(g,a-.027,b-.027,d*.18,x,y-b/2+.013,d*.39,tex,false)
 };
 if(t.opt.art3==='bed')make(3,0,h*.5,w,h);
 else{make(1,-w*.378,h*.6,w*.24,h*.72);make(0,-.026*w,h*.47,.345*w,.94*h);make(2,.339*w,h*.55,w*.29,h*.8)}
}
function uv3(mesh,kind){
 const geo=mesh.geometry.clone(),p=geo.attributes.position;geo.computeBoundingBox();
 const b=geo.boundingBox,r=b.max.clone().sub(b.min),uv=[];
 for(let i=0;i<p.count;i++){
  const x=(p.getX(i)-b.min.x)/r.x,y=(p.getY(i)-b.min.y)/r.y,z=(p.getZ(i)-b.min.z)/r.z;
  uv.push(x,kind==='back'?y:1-(z*.82+y*.18)*(r.z/r.x))
 }
 geo.setAttribute('uv',new dt(uv,2));mesh.geometry=geo;return mesh
}

