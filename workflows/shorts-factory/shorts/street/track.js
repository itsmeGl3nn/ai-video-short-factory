import * as T from 'three'
import {motor,sphere} from './motors'
const tau=2*Math.PI
const palette=['#ff731a','#ffca43','#19f5e2']
const canvas=(w,h)=>{let a=document.createElement('canvas');a.width=w;a.height=h;return a}
function flare(c,x,y,w,h,color,a=1){
 c.save();c.globalCompositeOperation='lighter';c.globalAlpha=a;c.translate(x,y);c.scale(w,h)
 let g=c.createRadialGradient(0,0,0,0,0,1);g.addColorStop(0,color);g.addColorStop(.26,color+'77');g.addColorStop(1,color+'00');c.fillStyle=g;c.fillRect(-1,-1,2,2);c.restore()
}
function city(){
 const bg=canvas(2720,2300),c=bg.getContext('2d');let seed=4389
 const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
 function rect(x,y,w,h,col){c.fillStyle=col;c.fillRect(x,y,w,h)}
 function line(x,y,u,v,t,col){c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.strokeStyle=col;c.lineWidth=t;c.stroke()}
 let sky=c.createLinearGradient(0,0,0,1200);['#060d21','#132d65','#734a89','#ff9a56'].forEach((x,i)=>sky.addColorStop(i/3,x));rect(0,0,2720,1200,sky)
 for(let layer=0;layer<3;layer++){
 for(let x=0;x<2720;){
 let w=80+rnd()*195,y=80+layer*180+rnd()*430
 let b=['#253776','#182653','#101634'][layer]
 rect(x,y,w,1190-y,b);rect(x+w*.69,y,w*.31,1180-y,'#0b112675')
 rect(x+21,y-32,w*.45,32,b);rect(x+42,y-101,4,99,b)
 flare(c,x+44,y-103,19,16,'#ff2e32')
 for(let i=12;i<w-11;i+=19)for(let j=y+16;j<1160;j+=24){
 if(rnd()>.46)continue;let a=rnd();rect(x+i,j,11,9,a>.85?'#ffbe79':a>.64?'#71adfc':'#35579a')
 if(a>.929)flare(c,x+i+4,j+3,31,25,'#ffab5a',.61)}
 if(rnd()>.4){let col=rnd()>.5?'#00ceff':'#fe2c84';c.shadowBlur=25;c.shadowColor=col;rect(x+w-6,y+4,4,967-y,col);rect(x,y,w,4,col);c.shadowBlur=0}
 x+=w+6+rnd()*32}}
 flare(c,1900,704,886,405,'#ff555d',.41)
 rect(0,778,2720,99,'#0a1122')
 for(let j=0;j<2720;j+=285){
 rect(j,789,26,372,'#121630');line(j,947,j+124,858,30,'#0d172d')
 rect(j+67,627,8,164,'#151a2c');line(j+67,634,j+134,599,7,'#141e36')
 let col=j%2?'#ff973a':'#63cbff'
 rect(j+114,596,62,10,'#ffffff');flare(c,j+142,603,159,117,col,.98);flare(c,j+143,601,232,6,col)
 rect(j+9,811,246,9,col);flare(c,j+123,815,204,27,col,.64)
 }
 for(let n=0;n<2;n++){
 rect(0,930+n*110,2720,112,'#10152b')
 for(let x=0;x<2730;x+=117){let y=943+n*108,c1=['#d02c4c','#625d79','#1674ab','#e28b2a'][Math.floor(rnd()*4)]
 rect(x,y+29,110,44,c1);rect(x+14,y+7,79,27,c1);rect(x+19,y+12,69,19,'#101832');rect(x+33,y+53,46,17,'#060919')
 for(let k of [14,88]){rect(x+k,y+43,12,6,'#ffffff');flare(c,x+k,y+46,33,27,'#89baff',.88)}}
 rect(0,1013+n*110,2720,26,'#040919');rect(0,1016+n*110,2720,6,n?'#ff6223':'#13b9ff')}
 const road=c.createLinearGradient(0,1154,0,2130);road.addColorStop(0,'#554765');road.addColorStop(.25,'#27273e');road.addColorStop(1,'#050818')
 rect(0,1152,2720,1150,road)
 for(let j=0;j<48;j++){let x=rnd()*2720,col=['#fc5835','#12ceff','#d145ee','#ff9532'][j%4];flare(c,x,1153,85,42,col,.9);flare(c,x,1175,80+rnd()*108,470+rnd()*687,col,.23)}
 for(let j=0;j<62000;j++){let x=rnd()*2720,y=1155+1130*rnd()
 rect(x,y,2+(y-1100)*rnd()*.034,1.2+rnd()*3,rnd()>.22?'#02061252':'#cae2ff22')}
 for(let x=-3;x<4;x++){line(1360+300*x,1160,1360+2600*x,2320,5,'#06081a62')}
 for(let x of [-1,1]){line(1360+x*179,1155,1360+x*2087,2300,16,'#ffdcb299');line(1360+x*265,1155,1360+x*3300,2300,6,'#fe7038bb')}
 for(let i=0;i<320;i++){let x=rnd()*2720,y=rnd()*1100;line(x,y,x-12,y+43,1.3,'#e6fcff38')}
 const smooth=canvas(2720,2300),ctx=smooth.getContext("2d");ctx.filter="blur(2.7px)";ctx.drawImage(bg,0,0);return smooth
}
export function drawTrack(props){
 const {mode,beats,cast,words,ep}=props,wide=mode==='thumbnail',still=wide||mode==='cover',W=wide?1920:1080,H=wide?1080:1920
 const out=canvas(W,H),c=out.getContext('2d'),bg=city()
 const gl=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true})
 gl.setSize(W,H)
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(Math.atan(H/4000)*360/Math.PI,W/H,.1,80);cam.position.z=10;cam.updateMatrixWorld()
 const cars=[0,1,2].map(motor),orb=sphere()
 scene.add(orb,...cars.map(v=>v.root))
 const pos=(root,x,y,s,z)=>{let q=1-z/10;root.position.set((x-W/2)/200*q,(H/2-y)/200*q,z);root.scale.setScalar(q*s)}
 let lamps=[]
 function car(k,x,y,s,yaw,pitch=.15,roll=0,spin=0,ground=true,z=0){
 let {root,p,wheels,beams,tail}=cars[k];root.visible=true;pos(root,x,y,s,z);root.scale.x*=k===2?1.115:1
 root.rotation.set(pitch,yaw,roll,'ZXY')
 wheels.forEach(w=>w.rotation.z=spin)
 if(ground){
 c.save();c.translate(x,y+161*s);c.rotate(roll*.56);c.scale(s,s)
 let g=c.createRadialGradient(0,0,15,0,0,514);g.addColorStop(0,'#02020aff');g.addColorStop(.67,'#010314dc');g.addColorStop(1,'#02021300');c.scale(1,.215);c.fillStyle=g;c.fillRect(-540,-540,1080,1080);c.restore()
 flare(c,x,y+178*s,419*s,64*s,k===0?'#0579ff':palette[k],.39)}
 p.updateWorldMatrix(true,false)
 let front=Math.sin(yaw)<-.19,rear=Math.sin(yaw)>.26
 if(front||rear)for(let a of front?beams:tail){
 let v=new T.Vector3(...a).applyMatrix4(p.matrixWorld).project(cam)
 lamps.push([(v.x+1)*W/2,(1-v.y)*H/2,s,front?'#7ccaff':'#ff2211'])}
 }
 function ball(x,y,r,spin=0,z=2){orb.visible=true;pos(orb,x,y,r/200,z);orb.rotation.set(spin*.4,.4+spin,-spin*.72)}
 function txt(t,x,y,size,col,max,italic=false,stroke=0){
 c.save();c.translate(x,y);if(italic)c.transform(1,0,-.135,1,0,0)
 c.font=size+'px Big';c.textAlign='center';c.lineJoin='round'
 if(stroke){c.strokeStyle='#050817';c.lineWidth=stroke;c.strokeText(t,0,0,max)}
 c.fillStyle=col;c.fillText(t,0,0,max);c.restore()}
 function tag(t,x,y,w,h,col,fg='#080c1b'){
 c.save();c.translate(x,y);c.transform(1,0,-.15,1,0,0);c.fillStyle='#030715';c.fillRect(-w/2+7,-h/2+10,w,h);c.fillStyle=col;c.fillRect(-w/2,-h/2,w,h)
 txt(t,0,h*.285,h*.645,fg,w*.9);c.restore()}
 function head(small,big,color='#ff7722',size=155){
 tag(small,540,321,Math.min(856,small.length*29+118),82,color)
 c.save();c.shadowColor='#000c';c.shadowBlur=20;c.shadowOffsetY=8
 txt(big,531,551,size,'#ffffff',941,true,18);c.restore()}
 function gate(left){
 c.save();if(!left){c.translate(W,0);c.scale(-1,1)}
 c.translate(34,792);c.transform(1,-.1,0,1,0,0)
 c.fillStyle='#08132cc9';c.fillRect(0,0,366,430)
 c.strokeStyle='#c9f4ff78';c.lineWidth=3;c.beginPath()
 for(let x=0;x<370;x+=37){c.moveTo(x,0);c.lineTo(x,430)}
 for(let y=0;y<430;y+=38){c.moveTo(0,y);c.lineTo(366,y)}
 c.stroke();c.shadowBlur=28;c.shadowColor='#3cdfff';c.strokeStyle='#affaff';c.lineWidth=16;c.strokeRect(0,0,366,430);c.restore()
 tag(left?'CHIP’S NET':'VEX’S NET',left?230:849,675,316,76,left?'#68d6ff':'#ffe084')}
 function blast(x,y,amount,col){
 for(let i=0;i<73;i++){let a=i*11.934,d=(81+i%17*23)*amount,q=(1.1+.65*(i%4)/4)
 c.strokeStyle=i%3?col:'#ffffdd';c.lineWidth=2+i%6;c.beginPath();c.moveTo(x+Math.sin(a)*d,y+Math.cos(a)*d);c.lineTo(x+Math.sin(a)*d*q,y+Math.cos(a)*d*q+amount*amount*65);c.stroke()}
 flare(c,x,y,210*(1-amount*.65),209*(1-amount*.65),col)}
 function caption(b,t,k){
 let tokens=words.filter(a=>a.id===b.id)
 if(!tokens.length)return
 let size=89
 c.font=size+'px Big';let width=c.measureText(b.line.toUpperCase()).width
 size=Math.min(size,Math.floor(size*902/width));c.font=size+'px Big';width=c.measureText(b.line.toUpperCase()).width
 let x=527-width/2
 c.fillStyle='#040818ea';c.fillRect(x-27,1375,width+54,size+39);c.fillStyle=palette[k];c.fillRect(x-27,1414+size,width+54,6)
 c.textAlign='left'
 for(let a of tokens){c.fillStyle=t>=a.start_s&&t<a.end_s?palette[k]:'#fff'
 let v=a.word.toUpperCase()+' ';c.fillText(v,x,1395+size);x+=c.measureText(v).width}}
 return f=>{
 const t=f/30,i=Math.max(0,beats.findIndex(b=>t<b.end_s)),b=beats[i],u=(t-b.start_s)/b.seconds,k=cast[i],p=Math.sin(u*Math.PI),v=ep===2,hot='#ff751c',gold='#ffca43',mint='#27f4d6',blue='#48caff'
 for(let a of cars)a.root.visible=false
 lamps=[];orb.visible=false;c.fillStyle='#060a21';c.fillRect(0,0,W,H)
 let fast=!still&&[3,4,5,7,8,9].includes(i)
 c.save();c.translate(W/2,H/2);c.rotate(wide?-.078:((i%2?1:-1)*(.031+p*.038)))
 c.drawImage(bg,-1360+(wide?0:Math.sin(i*2)*238)+(fast?610:109)*(.5-u),wide?-855:-1110)
 c.restore()
 if(fast||still)for(let j=0;j<47;j++){
 let x=(j*517+5000-u*2220)%(W+610)-200,y=(j*113)%H
 c.fillStyle=['#ffd18888','#2cceff8a','#f6257159'][j%3];c.fillRect(x,y,50+(j*19)%279,1+j%5)}
 const sh=c.createLinearGradient(0,0,0,H);sh.addColorStop(0,'#020619b0');sh.addColorStop(.4,'#06042300');sh.addColorStop(.6,'#02061300');sh.addColorStop(1,'#020513df');c.fillStyle=sh;c.fillRect(0,0,W,H)
 let after=()=>{},s=f*.277
 if(still){
 if(wide){
 car(1,1347,278,.701,-2.34,.27,.265,0,false,-3)
 car(0,1286,674,1.036,v?2.35:-.91,.245,-.115,.5,true)
 ball(v?1730:782,v?354:517,v?146:144,.4,2.5)
 after=()=>{tag('HONOR DUELS    /    0'+ep,423,222,654,106,hot);txt(v?'ALL ME!':'LAG?',413,525,v?237:257,'#fff',754,true,19);tag(v?'IN REVERSE?!':'11 ms',351,719,v?571:475,175,'#ff7921')}}
 else {car(0,535,1038,1.04,v?2.57:-.7,.22,-.082,0,true);ball(v?817:226,736,157,.4);after=()=>{head('HONOR DUELS   /   0'+ep,v?'ALL ME!':'LAG?',hot,188);tag(v?'IN REVERSE?!':'11 ms',526,1424,632,155,hot)}}
 }else if(!v){
 switch(i){
 case 0:car(0,526,984,.93+.149*u,-.94+.41*u,.14,-.052,s);after=()=>{head('HONOR DUEL    /    01','LOSER KEEPS',hot);tag('CERTIFIED BALL CHASER',541,660,806,107,'#fff')};break
 case 1:car(1,557,936,1.077,-2.33-.35*u,.12,.063,s);ball(214,1160,154,.14);after=()=>head('VEX    /    UNDEFEATED','NICE SHOT!',gold);break
 case 2:car(0,312,757,.57,-.81,.22,-.083,0,true,-4);car(2,546,1109,.865,-2.2-.19*u,.137,.024,0);after=()=>head('GUS    /    SPECTATOR','NO LAG EXCUSES?',mint,134);break
 case 3:car(0,472+130*u,955,1.14,-.35-.34*u,.19,-.084,s);after=()=>head('CHIP    /    REC','VROOM',hot,177);break
 case 4:car(0,-401+1896*u,728-93*u,.81,2.87,.1,3.07,s,false);car(2,552,1175,.76,-2.35,.085,.02);after=()=>head('GUS    /    TRACKSIDE','CEILING CAM',mint,132);break
 case 5:car(0,524,831,.91,-.51,.34,2.86+.64*u,s,false);ball(538,1198,133,s*.1);after=()=>head('CHIP    /    AIRBORNE','A FLIP RESET?!',hot,138);break
 case 6:car(0,548,1062,1.19,-1.35+.34*u,.165,-.029);after=()=>head('MEMORY    /    STRANGER','“WHAT A SAVE!”',hot,129);break
 case 7:car(0,520,688+105*u,.86,-.31,.14,.02+.08*u,s*.16,false);ball(540,1121-32*u,165,s*.07);after=()=>tag('SLOW MOTION',540,357,474,86,hot);break
 case 8:car(0,496+188*u,755-185*p,.79,-.37,-.21,7.31*u,s,false);ball(485-65*u,1123-95*p,154,s*.16);after=()=>tag('CHIP    /    FLIP CAM',540,356,596,87,hot);break
 case 9:gate(true);car(0,666+517*u,746+u*u*496,.8,-.15,.3,1+3.32*u,s,false);ball(749-526*u,1071+31*u,126,-s*.31);after=()=>head('CHIP    /    00:01','WHIFF!',hot);break
 case 10:gate(true);ball(220-68*p,1095-66*p,131,-s*.17);car(2,862,1130,.57,-2.44,.23,.04);after=()=>{blast(257,1005,u+.1,hot);head('GUS    /    REACTION','OWN GOAL',mint)};break
 case 11:car(1,526,993,1.19,-1.86-.49*u,.12,.02);after=()=>head('VEX   1    –    0   CHIP','WHAT A SAVE!',gold,133);break
 case 12:car(0,521,1064,1.16,-1.31+.32*u,.23,.02);after=()=>head('CHIP    /    PING',u<.35?'LAG?':'11 ms',hot,187);break
 case 13:car(0,531,1009,1.08,-.73+.16*u,.122,-.052,s);after=()=>head('REMATCH    /    FILED','EP 2: REMATCH',hot,144);break
 }
 }else{
 switch(i){
 case 0:car(0,500,1014,.96+.094*u,-.38-.57*u,.15,-.062,s);ball(832,1189,128,s*.03);after=()=>head('HONOR DUELS    /    02','REMATCH',hot,183);break
 case 1:car(1,537,952,1.05,-2.44+.56*u,.14,.018,s);ball(222,1181,144,.5);after=()=>head('VEX    /    UNDEFEATED','TAKE THE SHOT!',gold,138);break
 case 2:car(2,530,949,1,-.73-.32*u,.19,-.023,0);after=()=>head('GUS    /    TRACKSIDE','HIS PLAN?',mint);break
 case 3:car(0,531,962,1.04,-.845+.35*u,.21,-.026,0);after=()=>head('CHIP    /    PARKED','NO TOUCH',hot);break
 case 4:car(1,1058-u*585,920,.869,-2.52,.14,.085,s);ball(654-u*914,1062-122*p,146,-s*.37);after=()=>head('VEX    /    ATTACK','INCOMING!',gold);break
 case 5:car(0,510,977,1.28,1.93+.41*u,.13,-.077,0);after=()=>head('CHIP    /    PANIC','BRAKE?!',hot);break
 case 6:car(0,136+732*u,858,.78,2.91,.131,-.032,-s);car(2,383,1226,.53,-.842,.126,-.032,0,true,1);after=()=>head('GUS    /    GEAR CHECK','REVERSE',mint);break
 case 7:case 10:{
 let r=i===10?u*.72+.085:u,j=Math.max(0,r-.42)
 car(0,237+410*Math.min(.49,r)-187*j,1005,.741,2.98,.165,-.076+j*.11,-s*.56)
 ball(r<.42?1154-r*809:814+j*863,844-243*j-35*p,109,s*.34)
 after=()=>{if(j>0&&j<.36)blast(743,811,j*2.9,hot);head(i===10?'REPLAY   /   0.5×':'CHIP   /   REVERSE',i===10?'THE SPOILER':r<.42?'WATCH OUT!':'BONK!',i===10?mint:hot,141)};break}
 case 8:gate(false);car(1,265,1142,.581,-.49,.17,-.03);ball(128+Math.min(u*1.65,1)*757,977-95*p+87*u,114,s*.49);after=()=>{if(u>.52)blast(884,915,(u-.52)*2,gold);head(u>.52?'VEX   /   STREAK OVER':'VEX   /   DEFENDING',u>.52?'CHIP  1 – 0  VEX':'ON TARGET',gold,143)};break
 case 9:car(0,537,985,1.21,-1.47+.32*u,.16,.016);after=()=>head('CHIP   1    –    0   VEX','I WON?!',hot,192);break
 case 11:car(0,534,971,1.036,-.47-.6*u,.194,-.064,s);after=()=>head('CHIP   /   POSTGAME','CALCULATED',hot,143);break
 case 12:car(0,532,969,1.17,-1.06+.4*u,.11,-.043,s);after=()=>head('CHIP   /   WINNER','ALL ME!',hot,186);break
 case 13:for(let j of [0,2,1]){let h=[124,230,84][j];c.fillStyle='#131c39';c.fillRect(40+j*333,1221-h,328,h);c.fillStyle=mint;c.fillRect(40+j*333,1221-h,328,9)}
 car(0,533,856,.75,2.4+.17*u,.19,.033,0,false)
 car(2,231,1157,.434,-.63,.22,-.046,0,true,2)
 after=()=>{head('MVP    /    OFFICIAL','REAR SPOILER',mint,143)
 let a=cars[0].p.localToWorld(new T.Vector3(-2.14,1.75,0)).project(cam),x=540*(1+a.x),y=960*(1-a.y)
 c.strokeStyle=mint;c.lineWidth=7;c.beginPath();c.ellipse(x,y,129,70,-.25,0,tau);c.stroke()
 tag('EP 3   /   GUS TAKES OVER',567,1292,758,82,mint)};break
 }
 }
 if(fast||wide){
 for(let k of [0,1]){
 let m=cars[k]
 if(!m.root.visible||v&&[6,7,10].includes(i)&&!wide||wide&&k===0)continue
 let a=m.p.localToWorld(new T.Vector3(-2.1,.31,0)).project(cam),b=m.p.localToWorld(new T.Vector3(-3.2,.31,0)).project(cam)
 let xx=W*(a.x+1)*.5,yy=H*(1-a.y)*.5
 c.save();c.translate(xx,yy);c.rotate(Math.atan2((a.y-b.y)*H,(b.x-a.x)*W))
 let beam=c.createLinearGradient(0,0,638,0);beam.addColorStop(0,'#ffffff');beam.addColorStop(.26,k?'#ffce5b':'#57eaff');beam.addColorStop(1,'#757aff00')
 c.fillStyle=beam;c.globalCompositeOperation='lighter'
 for(let y of [-15,15]){c.beginPath();c.moveTo(0,y-11);c.lineTo(611,y-4);c.lineTo(0,y+17);c.fill()}
 flare(c,73,0,364,57,k?'#ff6315':'#168fff',.8);c.restore()
 }}
 gl.render(scene,cam);c.drawImage(gl.domElement,0,0)
 for(let [x,y,size,col] of lamps){flare(c,x,y,90*size,86*size,col,.73);flare(c,x,y,183*size,5*size,col,.72)}
 if(fast||still)for(let j=0;j<48;j++){let a=(j*191+f*13)%481,x=(j%2?W:0)+(j%2?-a:a),y=(wide?871:1230)+Math.sin(j*61)*a*.46;c.fillStyle=j%3?'#ffab39':'white';c.fillRect(x,y,j%5*6+2,2.6)}
 after()
 if(!still)caption(b,t,k)
 return out
 }
}


