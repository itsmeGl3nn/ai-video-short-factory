import * as T from 'three';

// All poses are sampled in shot time. No physics state crosses a cut.
export function prime({beats,words,poster}) {
 const {PI,sin,cos,abs,sqrt}=Math, tau=2*PI;
 const V=(...a)=>new T.Vector3(...a), clamp=x=>Math.max(0,Math.min(x,1)),
 ease=x=>clamp(x)**2*(3-2*clamp(x)), lerp=(a,b,u)=>a+(b-a)*u;
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(36,9/16,.1,90);
 const gl=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true});
 gl.setSize(810,1440);
 function canvas(w=1080,h=1920){let a=document.createElement('canvas');a.width=w;a.height=h;return a}
 const out=canvas(), c=out.getContext('2d'), bg=canvas(),g=bg.getContext('2d');
 function gradient(ctx,y,h,stops){const grad=ctx.createLinearGradient(0,y,0,h);
   stops.forEach(([at,col])=>grad.addColorStop(at,col));return grad}
 g.fillStyle=gradient(g,0,1920,[[0,'#070922'],[.3,'#20205c'],[.53,'#55337a'],[.8,'#2c174d'],[1,'#10091a']]);
 g.fillRect(0,0,1080,1920);
 let seed=121;const rnd=()=>((seed=seed*16807%2147483647)/2147483647);
 for(let side of [0,1]){
   g.save();if(side){g.translate(1080,0);g.scale(-1,1)}
   let glow=g.createRadialGradient(40,535,10,40,535,740);
   glow.addColorStop(0,side?'#ff385ba0':'#ffb844a0');glow.addColorStop(1,'#22053600');
   g.fillStyle=glow;g.fillRect(0,0,1080,1500);
   for(let k=0;k<4;k++){
     g.beginPath();g.moveTo(k*80,470);g.lineTo(870,1520);g.lineTo(380,1560);g.closePath();
     g.fillStyle=gradient(g,470,1300,[[0,'#fff6dc18'],[1,'#ffffff00']]);g.fill()
   }
   g.shadowBlur=32;g.shadowColor='#dcdfff';g.fillStyle='#fffdf3';
   for(let k=0;k<12;k++){g.beginPath();g.arc(14+k%6*43,452+Math.floor(k/6)*41+9*(k%6),12,0,tau);g.fill()}
   g.restore()
 }
 for(let j=0;j<4;j++){
   const y=715+j*198;
   g.beginPath();g.moveTo(0,y);g.quadraticCurveTo(540,y+135,1080,y);
   g.lineTo(1080,y+172);g.quadraticCurveTo(540,y+307,0,y+172);g.fillStyle='#100d3099';g.fill();
   g.lineWidth=7;g.strokeStyle=['#857bec','#ff6277','#ffc34a','#94e8ff'][j];g.stroke();
   for(let k=0;k<350;k++){
     const x=rnd()*1080;g.globalAlpha=.1+rnd()*.56;g.fillStyle=['#f6edff','#ffc765','#ac91ff','#ffa391','#68d5ff'][k%5];
     g.beginPath();g.arc(x,y+20+140*rnd()+68*(1-((x-540)/540)**2),2+8*rnd(),0,tau);g.fill()
   }g.globalAlpha=1;
 }
 const soft=canvas();soft.getContext('2d').filter='blur(5px)';soft.getContext('2d').drawImage(bg,0,0);
 const mat=(color,roughness=.6)=>new T.MeshStandardMaterial({color,roughness});
 const materials=new Map();
 function mesh(p,geo,m,x=0,y=0,z=0){
   if(typeof m==='string'){if(!materials.has(m))materials.set(m,mat(m));m=materials.get(m)}
   const obj=geo?new T.Mesh(geo,m):new T.Group();p.add(obj);obj.position.set(x,y,z);return obj;
 }
 const group=(p,...coords)=>mesh(p,null,null,...coords);
 const sphere=new T.SphereGeometry(1,32,22), small=new T.SphereGeometry(1,16,10);
 function oval(p,m,x,y,z,w,h,d){
    const a=mesh(p,w<.1?small:sphere,m,x,y,z);a.scale.set(w,h,d);return a
 }
 const box=(p,m,x,y,z,w,h,d)=>mesh(p,new T.BoxGeometry(w,h,d),m,x,y,z);
 function curve(p,m,pts,r){return mesh(p,new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(v=>V(...v))),16,r,7,false),m)}
 function band(p,m,y,w,d,r){
   const o=mesh(p,new T.TorusGeometry(w,r,8,48),m,0,y);o.rotation.x=PI/2;o.scale.y=d/w;return o
 }
 const axis=V(0,1,0);
 function link(p,m,r1,r2){
   const seg=mesh(p,new T.CylinderGeometry(r2,r1,1,18),m);
   return (a,b)=>{const v=b.clone().sub(a);seg.scale.y=v.length();seg.position.copy(a).lerp(b,.5);seg.quaternion.setFromUnitVectors(axis,v.normalize())}
 }
 function tex(w,h,draw){const a=canvas(w,h);draw(a.getContext('2d'));const map=new T.CanvasTexture(a);map.colorSpace=T.SRGBColorSpace;map.anisotropy=4;return map}
 scene.add(new T.HemisphereLight(0xfff2f0,0xe2bdff,1.32));
 for(let [x,y,z,col,power] of [[-4,6,5,0xffe3ba,2.05],[4,2,4,0xc2caff,.78],[2,4,-3,0xffce9c,3.7],[-5,2,-3,0x87cfff,3.1]]){
    const l=new T.DirectionalLight(col,power);l.position.set(x,y,z);scene.add(l)
 }
 const floor=group(scene);
 const wood=tex(1536,1024,q=>{
   for(let j=0;j<32;j++)for(let i=-1;i<7;i++){
     q.fillStyle='hsl('+(27+rnd()*6)+',69%,'+(49+rnd()*11)+'%)';q.fillRect(i*240+j%3*80,j*32,240,32);
   }
   q.fillStyle='#481a62';q.fillRect(497,0,542,406);
   q.strokeStyle='#fff4df';q.lineWidth=7;q.strokeRect(497,0,542,406);
   for(let r of [490,137]){q.beginPath();q.arc(768,r===490?130:406,r,0,tau);q.stroke()}
   q.fillStyle='#3b1b68';q.beginPath();q.arc(768,950,204,0,tau);q.fill();q.stroke();
   q.fillStyle='#ffbc38';q.textAlign='center';q.font='italic 160px Impact';q.fillText('1v1',768,986)
 });
 const court=mesh(floor,new T.PlaneGeometry(24,16),new T.MeshStandardMaterial({map:wood,roughness:.32}),0,0,1);
 court.rotation.x=-PI/2;
 const shadowTex=tex(128,128,q=>{let grad=q.createRadialGradient(64,64,0,64,64,64);grad.addColorStop(0,'#210c28ce');grad.addColorStop(1,'#22053100');q.fillStyle=grad;q.fillRect(0,0,128,128)});
 function shadow(){let a=mesh(scene,new T.PlaneGeometry(2.6,1.1),new T.MeshBasicMaterial({map:shadowTex,transparent:true,depthWrite:false}));a.rotation.x=-PI/2;return a}
 const white='#fff9ec', ink='#181124',purple='#51268a',gold='#ffb507',red='#da1536';
 function jersey(bron){
   const base=bron?gold:red,trim=bron?purple:ink;
   const map=tex(1024,512,q=>{
     q.fillStyle=base;q.fillRect(0,0,1024,512);
     for(let x of [252,772]){q.fillStyle=trim;q.fillRect(x-26,0,52,512);q.fillStyle=white;q.fillRect(x-9,0,18,512)}
     q.textAlign='center';q.lineJoin='round';q.fillStyle=bron?purple:white;q.strokeStyle=bron?white:ink;
     q.lineWidth=13;q.font='italic 78px Impact';q.strokeText(bron?'JAMES':'JORDAN',512,210,300);q.fillText(bron?'JAMES':'JORDAN',512,210,300);
     q.font='204px Impact';q.strokeText(bron?'6':'23',512,418);q.fillText(bron?'6':'23',512,418);
   });
   return new T.MeshStandardMaterial({map,roughness:.83})
 }
 function player(bron){
   const root=group(scene),body=group(root,0,1.34),head=group(body,0,1.69,.035),shade=shadow();
   const skin=mat(bron?'#995237':'#854331',.49),lip=bron?'#66312a':'#673128',hair='#24191e',beard='#211922';
   const uni=bron?gold:red,trim=bron?purple:ink;
   const shirt=mesh(body,new T.CylinderGeometry(.55,.399,.97,52,1,false,PI),jersey(bron),0,.55);shirt.scale.z=.65;
   oval(body,uni,0,1,0,.55,.13,.345);
   oval(body,skin,0,1.14,0,.245,.34,.23);
   band(body,trim,1.068,.305,.316,.052);band(body,white,1.081,.293,.302,.021);
   oval(body,uni,0,-.04,0,.48,.28,.33);band(body,trim,.095,.43,.296,.048);
   band(body,white,.104,.434,.301,.017);
   for(let s of [-1,1]){
     curve(body,trim,[[s*.415,1.082,.16],[s*.405,.958,.243],[s*.44,.8,.19],[s*.5,.68,0]],.036);
   }
   // Sculpted cheeks, distinct jawlines, eyelids and catchlights.
   oval(head,skin,0,.065,0,.613,.685,.571);
   oval(head,skin,0,-.16,.073,bron?.575:.535,.509,.515);
   if(bron){
     const cap=mesh(head,new T.SphereGeometry(1,44,18,0,tau,0,.9),hair,0,.074,-.012);cap.scale.set(.622,.701,.588);
     oval(head,hair,0,.165,-.221,.607,.526,.397);
     oval(head,beard,0,-.333,.058,.576,.423,.537);
     oval(head,beard,0,-.545,.239,.427,.24,.325);
   }
   const eyes=[];
   for(let s of [-1,1]){
     const ear=oval(head,skin,.597*s,-.043,0,.123,.192,.107);ear.rotation.z=-s*.16;
     oval(head,lip,.627*s,-.048,.081,.064,.103,.038);
     if(bron)curve(head,beard,[[s*.553,.19,.061],[s*.525,-.074,.17],[s*.425,-.322,.34],[s*.257,-.403,.466]],.068);
     oval(head,skin,s*.30,-.126,.365,.194,.141,.092);
     const eye=group(head,.233*s,.056,.516);eye.rotation.y=s*.33;
     oval(eye,lip,0,.01,-.008,.202,.155,.054);
     oval(eye,white,0,0,0,.19,.144,.074);
     const iris=group(eye,0,0,.062);
     oval(iris,'#492212',0,0,0,.099,.112,.043);oval(iris,'#130e18',0,.002,.027,.07,.084,.026);
     oval(iris,white,-.029,.05,.052,.025,.025,.014);oval(iris,white,.036,-.033,.051,.012,.012,.008);
     const brow=group(head,.24*s,.222,.512);brow.rotation.y=s*.36;
     curve(brow,hair,[[-.18*s,-.025,.014],[.04*s,.03,.016],[.153*s,.026,-.008],[.204*s,-.005,-.039]],bron?.049:.038);
     eyes.push({eye,iris,brow,s});
   }
   oval(head,skin,0,-.046,.54,.104,.165,.104);
   oval(head,skin,0,-.133,.595,.135,.086,.105);
   for(let s of [-1,1]){
     oval(head,skin,s*.105,-.15,.56,.072,.056,.075);
     oval(head,'#422024',s*.094,-.177,.631,.031,.016,.012);
   }
   oval(head,skin,0,-.294,.506,.272,.15,.099);
   oval(head,lip,0,-.328,.595,.199,.059,.021);
   const mouth=oval(head,'#2e1220',0,-.302,.613,.18,.034,.016);
   const teeth=oval(head,white,0,-.288,.625,.153,.021,.01);
   if(bron)for(let s of [-1,1])curve(head,hair,[[0,-.237,.609],[.123*s,-.238,.596],[s*.225,-.28,.545],[s*.244,-.331,.503]],.036);
   else curve(head,hair,[[-.157,-.257,.573],[0,-.245,.606],[.157,-.257,.573]],.013);

   const arms=[],legs=[];
   for(let s of [-1,1]){
     const sleeve=bron&&s<0;
     oval(body,skin,s*.52,.901,0,.209,.213,.223);
     const upper=link(body,skin,.194,.141),fore=link(body,sleeve?white:skin,.146,.086);
     const elbow=oval(body,sleeve?white:skin,0,0,0,.153,.152,.152);
     const cuff=link(body,sleeve?purple:ink,.115,.11);
     const hand=group(body);
     oval(hand,skin,0,0,0,.127,.145,.091);
     for(let k=0;k<4;k++){
       const a=oval(hand,skin,(k-1.5)*.049,-.131,.031,.031,.094-.012*abs(k-1.3),.04);
       a.rotation.z=(k-1.5)*.1;a.rotation.x=-.28
     }
     oval(hand,skin,-s*.103,-.024,.056,.049,.095,.05).rotation.z=-s*.5;
     arms.push((w,lift)=>{
       const a=V(s*.52,.9,0),b=a.clone().lerp(w,.5);
       const normal=w.clone().sub(a).normalize(),away=V(.48*s,-.85,-.75);
       away.addScaledVector(normal,-normal.dot(away)).normalize();
       b.addScaledVector(away,sqrt(Math.max(.004,.59**2-a.distanceToSquared(w)*.25)));
       upper(a,b);fore(b,w);elbow.position.copy(b);
       cuff(b.clone().lerp(w,.62),b.clone().lerp(w,.8));hand.position.copy(w);
       hand.rotation.set(-.22,.3*s,s*lift)
     });
     const shorts=link(root,uni,.264,.245), hem=link(root,trim,.249,.247),stripe=link(root,white,.251,.25);
     const thigh=link(root,skin,.184,.154),shin=link(root,skin,.148,.087),sock=link(root,white,.133,.096);
     const knee=oval(root,skin,0,0,0,.153,.159,.151);
     const shoe=group(root);
     oval(shoe,white,0,0,.088,.172,.119,.324);
     oval(shoe,trim,0,-.053,.097,.183,.071,.34);
     oval(shoe,uni,0,.065,-.027,.175,.12,.196);
     for(let k=0;k<3;k++)box(shoe,white,0,.116-k*.014,.087+k*.05,.178,.033,.032);
     legs.push((foot,high,step)=>{
       const hip=V(s*.217,body.position.y,0),k=hip.clone().lerp(foot,.52);
       const n=foot.clone().sub(hip).normalize(),f=V(.23*s,0,1);
       f.addScaledVector(n,-n.dot(f)).normalize();k.addScaledVector(f,sqrt(Math.max(.008,.676**2-hip.distanceToSquared(foot)/4)));
       const at=u=>hip.clone().lerp(k,u);
       thigh(hip,k);shorts(hip,at(.79));hem(at(.67),at(.8));stripe(at(.706),at(.75));
       knee.position.copy(k);shin(k,foot);sock(k.clone().lerp(foot,.45),foot);shoe.position.copy(foot);
       shoe.rotation.set(high*.48+step*.34,s*.18,0)
     })
   }
   return {root,body,head,shade,pose(x,z,yaw,{run=0,phase=0,jump=0,bend=0,lean=0,tilt=0,look=0,up=0,focus=0,armsAt,raised=[0,0],t=0}={}){
     root.visible=shade.visible=true;root.position.set(x,jump,z);root.rotation.y=yaw;
     shade.position.set(x,.018,z);shade.material.opacity=.95-.4*jump;
     body.position.y=1.34-bend+.052*abs(sin(phase))*run;
     body.rotation.set(lean,0,tilt);
     head.rotation.set(-up-lean*.62,look,-tilt*.43+.032*sin(t*4));
     const blink=1-.96*Math.exp(-((t%2.68-(bron?1.56:1.92))**2)*330);
     for(let {eye,iris,brow,s} of eyes){
       eye.scale.y=blink;iris.position.x=.104*look-.012*s;iris.position.y=up*.116;
       brow.rotation.z=s*(.14+.17*focus+.048*sin(5*t));brow.position.y=.237-.03*focus+.011*sin(4*t+s);
     }
     mouth.scale.y=.024+.048*focus;teeth.visible=focus>.45;
     for(let j=0;j<2;j++){
       const s=j?1:-1,step=run*Math.max(0,-s*cos(phase)),air=clamp(jump*2);
       const foot=V(s*(.36+bend*.35),.128+.31*step+air*(s<0?.42:.13),s*run*sin(phase)*.54-air*(s>0?.54:-.24));
       legs[j](foot,air,step);arms[j](V(...armsAt[j]),raised[j]);
     }
     root.updateMatrixWorld(true);
   }};
 }
 const L=player(true),J=player(false);
 const orange=mat('#ef641c',.73),ball=group(scene),bs=shadow();
 oval(ball,orange,0,0,0,.298,.298,.298);
 for(let j=0;j<4;j++){
    const seam=mesh(ball,new T.TorusGeometry(.298,.008,6,52),ink);
    seam.rotation.set(j===0?PI/2:0,j===0?0:(j-1)*PI/3,0)
 }
 const rim=group(scene);
 box(rim,'#291b49',.81,-1.89,-.65,.16,3.96,.18);
 box(rim,'#181329',.81,.46,-.65,.17,.21,1.22);
 const glass=new T.MeshStandardMaterial({color:'#79d9ff',opacity:.23,transparent:true,roughness:.28});
 box(rim,glass,.78,.71,0,.065,1.64,2.55);
 for(const z of [-1,1]){
   box(rim,white,.73,.71+z*.8,0,.067,.044,2.58);
   box(rim,white,.73,.71,z*1.27,.063,1.64,.044);
   box(rim,white,.715,.365+z*.337,0,.06,.031,1.11);
   box(rim,white,.715,.365,z*.534,.06,.71,.031)
 }
 box(rim,'#f84010',.615,0,0,.28,.128,.28);
 band(rim,'#ff430b',0,.52,.52,.049);
 const net=group(rim);
 for(let k=0;k<12;k++)for(let s of [-1,1]){
    const a=k*tau/12;
    curve(net,white,[0,.25,.5,.75,1].map(q=>[(.51-.16*q)*cos(a+s*q*1.25),-.81*q,(.51-.16*q)*sin(a+s*q*1.25)]),.011)
 }
 function showBall(pt,t){
   ball.visible=bs.visible=true;ball.position.copy(pt);ball.rotation.set(-t*3,t*1.3,t*2);
   bs.position.set(pt.x,.026,pt.z);bs.scale.set(.39,.46,1);bs.material.opacity=.9/(1+pt.y)
 }
 function aim(x,y,w,low=0,pan=0){
   const d=w/(.5625*Math.tan(PI*.1));
   camera.position.set(x+pan,y+low,sqrt(d*d-low*low-pan*pan));camera.lookAt(x,y,0)
 }
 const at=(p,x,y,z)=>p.body.localToWorld(V(x,y,z));
 function shot(i,t,u){
   for(const p of [L,J])p.root.visible=p.shade.visible=false;
   rim.visible=ball.visible=bs.visible=false;net.scale.set(1,1,1);
   const relax=[[-.76,-.138,.32],[.76,-.138,.32]];
   const def=(y)=>[[-.95,y,.57],[.94,y+.14,.6]];
   if(i===0||i>=7){
     const tension=i===7,close=i===0||tension;
     const k=poster?.855:close?.875-.035*u:.91;
     const zoom=poster?1.8:close?1.95-.14*ease(u):1.98-.17*u;
     aim(0,2.72,zoom,-.88,poster?0:.38*sin(3*u));
     for(let j=0;j<2;j++){
       const s=j?-1:1,p=j?J:L;
       p.pose(-s*k,j?.058:0,s*(.36+.09*ease(u)),{armsAt:relax,look:s*(.285+.06*sin(t*3)),bend:.08+.04*sin(5*t+s),tilt:-s*.08,up:.04,focus:tension?.9:.21,t:t+j*.1})
     }
     
   }
   if(i===1||i===2){
     const drive=i===2, go=drive?ease((t-.37)/2.48):0;
     const x=-1.19+go*1.84,bounce=abs(cos(t*PI*(drive?1.75:1.25)));
     const h=.302+.973*bounce,side=drive?-.88+1.59*ease((t-.55)/.6)-1.55*ease((t-1.93)/.64):-.83;
     const speed=drive?sin(PI*go):0,phase=t*8.45;
     aim(drive?-.03+go*.51:0,1.94,drive?2.88-.37*u:2.9-.2*u,-1.19,.7*sin(4*u));
     L.pose(x,.38,.56-.37*speed,{run:speed,phase,bend:.15+.113*(1-bounce)+speed*.09,lean:.14+.19*speed,look:.33,tilt:-speed*.16,focus:speed,t,
       armsAt:[[side<0?side:-.96,side<0?.03+.285*bounce:.5,side<0?.69:.44],[side>0?side:.9,side>0?.03+.285*bounce:.42,.66]]});
     const pt=at(L,side,0,.78);pt.y=h;showBall(pt,t);
     J.pose(1.09+.56*go,-.36-go*.91,-.86,{bend:.24+.05*cos(t*8),look:-.21-.47*go,tilt:.11,armsAt:def(.7+.45*go),focus:.6,run:speed*.46,phase,t})
   }
   if(i===3){
     rim.visible=true;rim.position.set(.87,3.98,.47);
     const flight=clamp((t-.025)/1.88),jump=1.38*4*flight*(1-flight),v=ease((t-.18)/.81);
     const x=-1.28+.98*v+.4*ease(t-1);
     const wrist=V(.94+.16*v,1.05+.75*v+.22*sin(v*PI)-.55*ease((t-1.08)/.55),.36+.06*v);
     L.pose(x,.12,0,{jump,tilt:.12-.16*v,up:.33,look:.4,focus:1,armsAt:[[-1.18,.58-.36*v,.34],wrist.toArray()],raised:[.76,1.38+1.7*v],t});
     const target=V(.87,4.37,.47);
     let pt=at(L,wrist.x+.12,wrist.y+.257,wrist.z+.045).lerp(target,ease((t-.61)/.32));
     if(t>.99){let a=t-.99;pt.set(.87-.33*a,Math.max(.3,4.37-4.12*a-4.6*a*a),.47+.27*a);if(a>.59)pt.y=.3+1.07*abs(sin((a-.59)*5.3))}
     showBall(pt,t);
     net.scale.y=1+.34*sin(clamp((t-1.04)/.47)*PI);
     aim(-.048,2.83+.42*jump,2.63-.34*v,-1.16,-1.68)
   }

   if(i===4){
     const fake=sin(PI*clamp((t-1.71)/1.18)),step=ease(u*1.65),bounce=abs(cos(t*PI*1.2)),h=.304+1.02*bounce;
     J.pose(-.73+.63*step,.48,-.49+.77*fake,{bend:.225+.062*sin(t*6)-.18*fake,look:.29+.25*fake,tilt:-.14,up:.13*fake,
       armsAt:[[-.82,.26+.24*bounce+.49*fake,.66],[.75,.39+.69*fake,.56]],focus:.56,t});
     const pt=at(J,-.82,.16,.79);pt.y=t<1.63?h:1.31+.89*fake;showBall(pt,t);
     L.pose(.78+.49*step,-.44,-.85,{armsAt:def(.78+.68*fake),raised:[fake*2,fake*2],bend:.21-.16*fake,focus:.63,look:-.15,t});
     aim(.02,1.86+.37*fake,2.75-.43*step,-.92,-.6)
   }
   if(i===5){
     let r=clamp((t-.38)/2.35),jump=.94*4*r*(1-r),v=ease((t-.18)/1.38),arm=V(.74-.41*v,.50+1.54*v,.73+.10*v);
     J.pose(-.18-.98*ease(r),.2,.34+.29*v,{jump,tilt:.12+.15*v,up:.25,look:.36,focus:.67,
       armsAt:[[-.69+.27*v,.56+1.34*v,.85],arm.toArray()],raised:[v*2.8,v*2.96],t});
     L.pose(1.31-.42*ease(r),-.43,-.82,{jump:.69*sin(PI*clamp((t-.21)/1.98)),armsAt:[[-.93,1.94,.5],[.69,1.35,.8]],raised:[2.8,1.46],look:-.4,focus:1,up:.28,t});
     const pt=at(J,arm.x-.02,arm.y+.26-.31*ease((t-1.7)/1.1),arm.z+.09);const a=Math.max(0,t-1.57);
     pt.x+=3.05*a;pt.y+=4.08*a-1.88*a*a;showBall(pt,t);
     const follow=ease((t-1.41)/1.17); aim(-.06+follow*2.26,2.11+.91*jump+follow*3.29,2.68+.11*u,-1.03,.5)
   }
   if(i===6){
     rim.visible=true;rim.position.set(.24,3.98,0);
     const a=t-.89;
     let pt=V(.24+Math.min(a,.05)*2.42,Math.max(.3,3.98-3.68*a-1.84*a*a),0);
     showBall(pt,t);net.scale.y=1+.41*sin(PI*clamp((a+.06)/.46));net.rotation.z=.14*sin(clamp(a/.72)*tau);
     aim(0,4.32-.82*u,2.07-.47*u,-1.1,-3.5)
   }else net.rotation.z=0
 }
 function type(str,x,y,size,col,max=900,stroke=0){
   c.save();c.textAlign='center';c.textBaseline='middle';c.font=size+'px Impact, sans-serif';c.lineJoin='round';c.lineWidth=stroke;
   c.strokeStyle='#100a22';if(stroke)c.strokeText(str,x,y,max);c.fillStyle=col;c.fillText(str,x,y,max);c.restore()
 }
 const yellow='#ffcc36',rose='#ff4554';
 function overlay(i,t,u){
   const beat=beats[i],time=t+beat.start_s;
   c.fillStyle=gradient(c,0,1920,[[0,'#08061bdd'],[.24,'#09082000'],[.59,'#08051c00'],[.845,'#09061cee'],[1,'#090619']]);c.fillRect(0,0,1080,1920);
   for(let k=0;k<46;k++){
     const x=(k*399+sin(time+k)*21)%1080,y=(k*271+1900-time*58)%1920;
     c.globalAlpha=.23+.26*sin(time*3+k)**2;c.fillStyle=k%2?yellow:rose;c.fillRect(x,y,k%6+1,k%7+2)
   }c.globalAlpha=1;
   c.save();c.translate(540,140);c.transform(1,0,-.15,1,0,0);
   c.fillStyle=yellow;c.fillRect(-219,-3,45,5);c.fillRect(174,-3,45,5);
   type('LEGENDS  IN  MOTION',0,0,37,white,305);c.restore();
   const intro=i===0||poster,final=i===8;
   if(intro||final){
     type(final?'WHO WINS?':'PRIME  vs  PRIME',540,278,131,white,900,13);
     type('1 ON 1',540,408,87,yellow,500,10);
     if(poster||final){
       c.save();c.translate(539,1247);c.rotate(-.057);
       c.fillStyle=yellow;c.fillRect(-535,-75,530,148);c.fillStyle=red;c.fillRect(5,-75,535,148);
       type('LEBRON',-282,3,116,ink,417);type('JORDAN',266,3,116,white,416);type('VS',0,4,83,white,160,18);c.restore();
       if(poster)type('WHO WINS?',540,1500,149,white,865,15)
     }else{
       type('LEBRON',267,1223,118,yellow,444,16);type('JORDAN',795,1223,118,'#ff5359',435,16)
     }
   }else{
     const left=i>3||i===3&&t>=1.08?10:9,right=i>6||i===6&&t>.95?10:9;
     c.fillStyle='#0b0923';c.beginPath();c.roundRect(146,194,788,119,24);c.fill();
     type('JAMES',289,255,63,yellow);type('JORDAN',785,255,63,'#ff6264');
     type(left+'  –  '+right,540,254,84,white,234);
     const label=i===6&&t<.95?'FOR THE TIE':beat.label.toUpperCase();
     type(label,540,397,94+11*sin(PI*clamp(t*3)),white,861,13)
   }
   if(poster)return;
   const line=words.filter(w=>w.id===beat.id);let active=Math.max(0,line.findLastIndex(w=>w.start_s<=time));
   let n=line.length,split=n<=4&&line.map(w=>w.word).join(' ').length<=23?n:Math.ceil(n/2);
   const start=active>=split?split:0;const chunk=line.slice(start,start===0?split:n);
   const size=85;c.font=size+'px Impact, sans-serif';
   const spans=chunk.map(w=>c.measureText(w.word.toUpperCase()).width+25);
   const width=spans.reduce((a,b)=>a+b,0);
   c.save();c.translate(508,1457);c.scale(Math.min(1,861/width),1);
   let x=-width/2;
   chunk.forEach((w,k)=>{type(w.word.toUpperCase(),x+spans[k]/2,0,size,k+start===active?yellow:white,spans[k],15);x+=spans[k]});
   c.restore();
   if(final)type('POWER DRIVE   /   FADEAWAY',510,1571,46,yellow,803);
   else if(i===0)type('A  FICTIONAL  MATCHUP',510,1563,37,'#d6cce7',700);
   if(i>0&&t<.135){c.fillStyle='rgba(255,235,196,'+(.29*(1-t/.135))+')';c.fillRect(0,0,1080,1920)}
 }
 return (i,f)=>{
   const t=f/30,u=t/beats[i].seconds;
   shot(i,t,u);gl.render(scene,camera);c.drawImage(soft,0,0);c.drawImage(gl.domElement,0,0,1080,1920);overlay(i,t,u);
   return out
 }
}



