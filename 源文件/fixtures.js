
// Custom fitted fixtures. World directions are local +X right, +Y up, +Z toward the user.
function fixture2103(n,t){
 const peg=!!t.opt?.peg2103,tub=t.key==="bathtub"||!!t.opt?.tub2103;
 if(!peg&&!tub)return false;
 const w=t.w/1000,d=t.d/1000,h=t.h/1000;
 const group=new bt;n.add(group);
 const mesh=(geo,mat,tag)=>{
  geo.computeVertexNormals();
  const obj=new fe(geo,mat);
  obj.name=tag;obj.castShadow=obj.receiveShadow=true;group.add(obj);
  return obj
 };
 if(tub){
  const a=w/2,b=d/2,scale=Math.min(1,w/1.08,d/.77,h/.59);
  // Closed exterior, rounded white lip, sloped inside walls and a recessed floor.
  // A ring starts at the right edge, moving toward +Z.
  const verts=[],cols=[],idx=[],N=11,M=4*(N+1);
  let ringNum=0;
  function ring(shrink,level,radius,hex){
   const ax=a-shrink*scale,bz=b-shrink*scale,r=Math.min(ax,bz,radius*scale),color=new We(hex);
   const base=ringNum*M;
   for(let side=0;side<4;side++){
    const cx=(side===0||side===3?1:-1)*(ax-r),cz=(side===0||side===1?1:-1)*(bz-r);
    for(let k=0;k<=N;k++){
     const u=(side+k/N)*Math.PI/2;
     verts.push(cx+r*Math.cos(u),h*level,cz+r*Math.sin(u));cols.push(color.r,color.g,color.b)
    }
   }
   if(ringNum)for(let j=0;j<M;j++){
    const next=(j+1)%M,i=base+j,k=base+next;
    idx.push(i-M,i,k,i-M,k,k-M)
   }
   ringNum++;
  }
  ring(.024,0,.032,'#9da099');
  ring(.024,.043,.032,'#b8b9b2');
  ring(.020,.048,.033,'#d8dad5');
  ring(.006,.052,.036,'#e3e5e1');
  ring(0,.069,.039,'#e9e9e6');
  ring(0,.955,.039,'#eff0ec');
  ring(.002,.983,.040,'#f3f4ef');
  ring(.009,.997,.042,'#fcfcfa');
  ring(.018,1,.045,'#f9faf8');
  ring(.055,1,.103,'#f8faf8');
  ring(.069,.992,.110,'#f3f6f5');
  ring(.077,.978,.112,'#e3e9e9');
  ring(.081,.956,.114,'#d6e1e1');
  ring(.085,.918,.115,'#c7d4d4');
  ring(.114,.282,.123,'#bccacb');
  ring(.119,.231,.126,'#b0c1c2');
  ring(.130,.188,.128,'#afc1c3');
  ring(.147,.162,.129,'#b7c8ca');
  ring(.166,.147,.128,'#c2d1d2');
  ring(.183,.145,.119,'#cad7d8');
  const center=verts.length/3,base=center-M,floor=.145*h;
  const cc=new We('#d0dddd');
  verts.push(0,floor,0);cols.push(cc.r,cc.g,cc.b);
  for(let i=0;i<M;i++)idx.push(base+i,center,base+(i+1)%M);
  const lower=verts.length/3;verts.push(0,0,0);cols.push(.41,.43,.43);
  for(let i=0;i<M;i++)idx.push(i,(i+1)%M,lower);
  const shell=new _t();
  shell.setAttribute('position',new dt(verts,3));shell.setAttribute('color',new dt(cols,3));shell.setIndex(idx);
  const skin=mesh(shell,new s0({vertexColors:true,roughness:.27,metalness:.008}),'浴缸 · 开口及内腔');
  skin.userData.openTub2103=true;
  // The drain follows the west-side symbol in the editable plan.
  const dx=-a+Math.max(.22*scale,.205*w),dr=.034*scale;
  le(group,dr,dr,.003,dx,floor+.0003,0,C("#737f82",.26,.32),36);
  le(group,dr*.82,dr*.82,.0027,dx,floor+.0034,0,C("#313f44",.34,.08),32);
  le(group,dr*.66,dr*.68,.004,dx,floor+.006,0,C("#bcc4c6",.2,.35),36);
  // Flush overflow, embedded near the left end of the internal wall.
  const ov=le(group,.022*scale,.022*scale,.009*scale,-a+.090*scale,h*.827,0,C("#a4b1b4",.21,.32),30);
  ov.rotation.z=-Math.PI/2;ov.scale.z=1.34;
  const slot=le(group,.006*scale,.006*scale,.005*scale,-a+.095*scale,h*.827,0,C("#526063",.34,.15),20);
  slot.rotation.z=-Math.PI/2;slot.scale.z=2.9
 }else{
  const back=-d*.5,pro=Math.min(.024,d*.35),face=back+pro,bezel=Math.min(.016,w*.08,h*.08);
  const box=(x,y,z,sx,sy,sz,c)=>O(group,sx,sy,sz,x,y,z,c);
  const surface=t.color||'#56534d',rim=C('#433e39',.61,.06),brass=C('#b79263',.43,.28);
  const graphite=C('#202323',.87,.02),wood=C('#744630',.65,.015);
  const iw=w-2*bezel,ih=h-2*bezel;
  const nx=Math.max(2,Math.min(60,Math.round(iw/.048))),ny=Math.max(2,Math.min(32,Math.round(ih/.048)));
  const sx=iw/nx,sy=ih/ny,hole=Math.min(sx,sy)*.129;
  // All holes share a single indexed geometry and show a real recessed return.
  const verts=[],idx=[],sides=12;
  for(let i=0;i<nx;i++)for(let j=0;j<ny;j++){
   const x=-iw/2+(i+.5)*sx,y=bezel+(j+.5)*sy,c=verts.length/3;
   for(let k=0;k<sides;k++){
    const angle=(k+.5)*2*Math.PI/sides,dx=Math.cos(angle),dy=Math.sin(angle);
    const f=.5/Math.max(Math.abs(dx),Math.abs(dy)),px=x+hole*dx,py=y+hole*dy;
    verts.push(x+dx*f*sx,y+dy*f*sy,face,px,py,face,px,py,face,px,py,face-pro*.34)
   }
   for(let k=0;k<sides;k++){
    const u=c+k*4,r=c+((k+1)%sides)*4;
    idx.push(u,r,r+1,u,r+1,u+1,u+2,r+2,r+3,u+2,r+3,u+3)
   }
  }
  const geom=new _t;geom.setAttribute('position',new dt(verts,3));geom.setIndex(idx);
  const obj=mesh(geom,C(surface,.68,.045),'电竞双人桌 · 穿孔面板');
  obj.userData.pegCount2103=nx*ny;
  box(0,0,back+pro*.16,w,h,pro*.32,graphite);
  for(const side of [-1,1]){
   box(side*(w-bezel)*.5,0,back+pro*.51,bezel,h,pro*.99,rim);
   box(0,side===1?h-bezel:0,back+pro*.51,iw,bezel,pro*.99,rim)
  }
  const depth=d-pro;
  function shelf(px,py,bw){
   const plankH=Math.min(.017,h*.022),width=bw*w,midZ=face+depth*.5;
   for(const s of [-1,1]){
    const x=px+width*.39*s;
    box(x,py-.070*h,face+.004,.016,.085*h,.010,rim);
    box(x,py-.009,midZ,.016,.009,depth*.95,rim)
   }
   box(px,py,midZ,width,plankH,depth,wood);
   return py+plankH
  }
  const leftY=shelf(-.251*w,.61*h,.302);
  const rightY=shelf(.231*w,.714*h,.245);
  let xx=-.359*w;
  for(const [width,hh,clr] of [[.019,.126,'#81503a'],[.026,.145,'#858261'],[.035,.118,'#c6b9a1'],[.017,.14,'#8d4135']]){
   const ww=width*Math.min(1,w/2.048);
   box(xx+ww/2,leftY,face+.47*depth,ww,hh*h,.80*depth,C(clr,.87));
   xx+=ww+.001
  }
  box(.224*w,rightY,face+.48*depth,.086*w,.066*h,depth*.80,C('#cfcbc1',.78));
  box(.224*w,rightY+.043*h,face+.89*depth,.030*w,.004,.003,rim);
  for(const [x,y] of [[-.070,.64],[-.023,.64],[.080,.50],[.421,.56]]){
   const px=-iw/2+(Math.round((x*w+iw/2)/sx-.5)+.5)*sx;
   const py=bezel+(Math.round((y*h-bezel)/sy-.5)+.5)*sy;
   const peg=le(group,.004,.004,.38*depth,px,py,face+.148*depth,brass,12);
   peg.rotation.x=Math.PI/2;peg.position.y=py;
   le(group,.004,.004,.02,px,py-.003,face+.313*depth,brass,10)
  }
 }
 group.traverse(o=>{if(o.isMesh){o.userData.noTheme=true;o.userData.fid=t.id}});
 return true
}

