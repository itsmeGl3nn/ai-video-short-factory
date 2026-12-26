'use strict';
const {createCanvas,loadImage}=require('@napi-rs/canvas');
const {rig}=require('./gym-cast.cjs');
const ink='#111c35', ivory='#fff8dc', gold='#ffe44e', mint='#62ffe2', pi=Math.PI;
const clamp=x=>Math.min(1,Math.max(0,x));
const ease=x=>.5-.5*Math.cos(pi*clamp(x));
let canvas,c,cast,plate,props;
function box(x,y,w,h,color,r=0){
  c.beginPath(); c.roundRect(x,y,w,h,r); c.fillStyle=color;c.fill();
}
function oval(x,y,a,b,fill,stroke,width=3){
  c.beginPath(); c.ellipse(x,y,a,b,0,0,pi*2);
  if(fill){c.fillStyle=fill;c.fill();}
  if(stroke){c.lineWidth=width;c.strokeStyle=stroke;c.stroke();}
}
function line(pts,color,w){
  c.beginPath();pts.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));
  c.lineWidth=w;c.strokeStyle=color;c.stroke();
}
function text(str,x,y,px,color,maxWidth,outline=0){
  c.font='900 '+px+'px "Arial Black", Arial, sans-serif';
  c.textAlign='center';c.textBaseline='middle';
  if(outline){c.lineWidth=outline;c.strokeStyle=ink;c.strokeText(str,x,y,maxWidth);}
  c.fillStyle=color;c.fillText(str,x,y,maxWidth);
}
function stadium(sport,travel){
  const sky=c.createLinearGradient(0,0,0,510);
  sky.addColorStop(0,'#161b44');sky.addColorStop(.48,'#554d99');
  sky.addColorStop(.82,'#ff896d');sky.addColorStop(1,'#ffda8e');
  box(0,0,540,530,sky);
  oval(397,376,94,94,'#ffd68133');oval(397,376,68,68,'#ffdb9b');
  for(let i=0;i<26;i++){
    const x=(i*37-travel*.09%37)-46,y=403+27*Math.sin(i*3.23);
    box(x,y,35,130,'#504175');box(x+5,y+8,4,5,'#ffd680');
  }
  for(const x of [24,514]){
    box(x-4,255,8,225,ink);
    c.save();c.translate(x,261);c.rotate(x>300?.24:-.24);
    box(-57,-29,114,58,ink,6);
    for(let i=0;i<12;i++)oval(i%4*26-39,Math.floor(i/4)*16-16,10,6,ivory);
    c.restore();
  }
  box(0,437,540,130,ink);
  for(let i=0;i<238;i++){
    const x=(i%34)*17-16-travel*.2%17;
    const y=446+Math.floor(i/34)*12+3*Math.sin(i*8);
    oval(x,y,5,5,['#d98377','#466a9c','#ffe5a9','#786da4','#1d3156'][i*37%5]);
  }
  box(0,528,540,22,'#26395b');box(0,528,540,4,ivory);
  const colors={football:['#158464','#106250'],basketball:['#d18049','#b05e43'],
                baseball:['#cb8151','#b86a41'],tennis:['#336eb0','#2a5094']}[sport];
  box(0,550,540,410,colors[0]);
  for(let i=0;i<6;i++){
    const y=555+i*i*12;
    box(0,y,540,7+i*9,colors[1]);
  }
  for(const y of [582,684,867])box(0,y,540,5,ivory);
  for(let i=-1;i<6;i++)box(i*144-travel%144,686,5,15,ivory);
  const shade=c.createLinearGradient(0,705,0,960);
  shade.addColorStop(0,'#14193800');shade.addColorStop(1,'#141938ee');
  box(0,705,540,255,shade);
}
function ball(sport,x,y,r,rotation){
  c.save();c.translate(x,y);c.rotate(rotation);c.scale(r/30,r/30);
  oval(0,0,30,30,{football:ivory,basketball:'#ff8837',tennis:'#d4fb53'}[sport],ink,3);
  c.clip();
  if(sport==='football'){
    for(let i=0;i<5;i++){
      c.rotate(2*pi/5);
      line([[0,0],[0,-32]],ink,2);oval(0,-32,10,10,ink);
    }
    const pts=Array.from({length:5},(_,k)=>[11*Math.sin(2*pi*k/5),-11*Math.cos(2*pi*k/5)]);
    line(pts,ink,2);c.fillStyle=ink;c.fill();
  }else{
    for(const side of [-1,1])oval(38*side,0,22,35,null,sport==='tennis'?ivory:ink,3);
    if(sport==='basketball'){line([[0,-30],[0,30]],ink,3);line([[-30,0],[30,0]],ink,3);}
  }
  oval(0,-6,32,28,'#ffffff20');oval(-10,-17,7,4,'#ffffff80');c.restore();
}
function shot(sport,cam,u,t){
  // Piecewise parabolas meet at the visible obstacle. Slow the same play for the replay.
  const detail=cam==='detail', rim=sport==='basketball', net=sport==='tennis';
  const r=net?14:23, x=net?321:386, y=rim?354:net?474:517;
  const pos=q=>q<0?[x+q*205,y+(rim?120:net?35:-85)*q+q*q*105]:
    [x+q*(net?135:-173),y+(rim?-115:net?-34:20)*q+(rim?338:net?169:90)*q*q];
  let q=detail?0:cam==='replay'?Math.max(-1,Math.min(1,(u-.48)*2.25)):clamp(u*1.55)*2-1;
  if(cam==='reaction')q=1;
  c.save();
  if(detail){const z=1.9+u*.32;c.translate(324,425);c.scale(z,z);c.translate(-x,-y);}
  if(rim){
    box(x+91,y-83,10,171,ivory,4);
    for(let i=0;i<6;i++){
      line([[x+i*16,y+r],[x+61-i*8,y+96]],ivory,2);
    }
    box(x-4,y+r-3,96,9,'#fe593a',4);
  }else if(net){
    for(let a=-3;a<=3;a++)box(x+a*3,y+r,1,160,ink);
    for(let a=0;a<14;a++)box(x-9,y+r+12*a,18,2,ink);
    box(x-12,y+r-2,24,11,ivory,3);
  }else{
    for(let i=0;i<12;i++){
      box(x+r+14*i,305,2,320,'#fff9db99');box(x+r,305+i*29,155,2,'#fff9db99');
    }
    box(x+r,294,14,341,ivory,4);box(x+r,294,150,14,ivory,4);
  }
  if(['trace','replay'].includes(cam)){
    for(let k=-20;k<=q*20;k++)oval(...pos(k/20),3,3,k<0?ivory:gold);
  }
  const [bx,by]=pos(q);
  if(Math.abs(q)<.17 || detail){
    oval(x,y,r+13+Math.sin(t*6)*3,r+13+Math.sin(t*6)*3,null,gold,3);
    for(let i=0;i<3;i++)line([[x+22+i*8,y-28+i*6],[x+30+i*13,y-48+i*8]],gold,3);
  }
  ball(sport,bx,by,r,q*4);c.restore();
}
function actor(pose,t,d,x,y,k,overrides={}){
  const o={x,y,t,scale:k*1.14,ex:'focus',lookX:.9,lookY:-.25,angle:-.06};
  const wave=Math.sin(t*6), lift=ease(t/.24);
  if(pose==='think')Object.assign(o,{ex:t>.9?'shock':'doubt',lookY:-.5,angle:-.15+.08*wave,
    right:{target:[30,-100],joint:[58,-52]},left:{target:[-16,-14],joint:[-60,-40]}});
  if(pose==='shrug')Object.assign(o,{ex:'panic',sweat:true,crouch:8*wave,
    left:{target:[-81,-94+6*wave],joint:[-58,-43],gesture:'open'},
    right:{target:[81,-94+6*wave],joint:[58,-43],gesture:'open'}});
  if(pose==='point')Object.assign(o,{pose:'point',ex:'focus',nod:3*wave,lean:.04});
  if(pose==='walk'){
    const feet={};
    for(const j of [-1,1]){
      const q=(t+(j<0?.5:0))%1;
      feet[j]=[q<.5?28*(1-4*q):-28*Math.cos(2*pi*(q-.5)),-16-24*Math.max(0,-Math.sin(2*pi*q))];
    }
    Object.assign(o,{feet,run:.1,lean:.1,angle:.19,lookY:.5,ex:'guilt',crouch:4*Math.cos(t*pi*4),
      left:{target:[-44+33*wave,8],joint:[-56,-44]},right:{target:[44-33*wave,8],joint:[56,-44]}});
  }
  if(pose==='run')Object.assign(o,{pose:'run',run:1,phase:t*1.65,ex:'panic',lean:.17,sweat:true});
  if(pose==='jump')Object.assign(o,{pose:'flex',ex:'shock',y:y-84*Math.max(0,1-((t/d-.52)/.27)**2)});
  if(pose==='celebrate'||pose==='wave'){
    Object.assign(o,{ex:t<.52?'shock':'grin',crouch:6*wave,lookX:.1,angle:.08*wave,
      right:{target:[103+14*wave,-165*lift],joint:[87,-90],gesture:'open'}});
    if(pose==='celebrate')o.left={target:[-109-12*wave,-167*lift],joint:[-87,-90],gesture:'open'};
  }
  return cast.character('Milo',{...o,...overrides});
}
// Regions in the original transparent equipment sheet, measured in source pixels.
const regions=[[60,51,498,504],[650,16,588,571],[238,598,145,655],[595,761,643,401]];
function sprite(i,x,y,w,h){
  c.drawImage(props,...regions[i],x-w/2,y-h/2,w,h);
}
function baseball(x,y,r,spin=0){
  c.save();c.translate(x,y);c.rotate(spin);sprite(0,0,0,r*2.15,r*2.15);c.restore();
}
function mitt(x,y,k,tilt){
  c.save();c.translate(x,y);c.rotate(tilt);sprite(1,0,0,139*k,135*k);c.restore();
}
function base(x,y,r,fill){
  c.save();c.translate(x,y);c.rotate(pi/4);
  box(-r-3,-r-3,2*r+6,2*r+6,ink,4);box(-r,-r,2*r,2*r,fill,3);c.restore();
}
function diamond(x,y,k,first,advance,light,t){
  c.save();c.translate(x,y);c.scale(k,k);
  const pts=[[0,136],[135,0],[0,-136],[-135,0],[0,136]];
  oval(0,0,185,185,ink);oval(0,0,177,177,'#16735c');
  line(pts,'#c17b52',36);line(pts,ivory,3);
  oval(0,0,26,26,'#cc8956');box(-9,-2,18,4,ivory);
  for(let i=0;i<4;i++)base(...pts[i],16,ivory);
  if(light)oval(135,0,35+3*Math.sin(7*t),35+3*Math.sin(7*t),null,gold,6);
  for(let i=0;i<4;i++){
    if(i===0 && advance===null || i===1 && !first)continue;
    const [x0,y0]=pts[i], [x1,y1]=pts[i+1],p=advance===null?0:clamp(advance+(i-1.5)*.042);
    const xx=x0+(x1-x0)*p,yy=y0+(y1-y0)*p;
    if(advance!==null)line([[x0,y0],[xx,yy]],i?gold:mint,8);
    oval(xx,yy,17,17,i?gold:mint,ink,3);
    if(advance!==null)text(i?String(i):'B',xx,yy,18,ink,24);
  }
  c.restore();
}
function board(str,x,y,w,color=ivory,px=26){
  box(x-w/2,y-25,w,50,ink,9);text(str,x,y,px,color,w-18);
}
function outs(x,y,t){
  box(x-100,y-26,200,52,ink,10);
  text('2 OUTS',x-34,y,24,ivory,100);
  for(let i=0;i<2;i++){
    oval(x+38+i*33,y,13,13,t<.46 && t<.2+i*.16?'#782834':'#ff4a42','#ffc09a',2);
    oval(x+36+i*33,y-3,4,4,'#ffe4ba');
  }
}
function baseballPlay(pose,cam,u,t,d,beat){
  if(beat==='hook'){
    diamond(337,403,.81+ease(u)*.043,true,null,false,t);
    outs(322,224,t);
    actor(pose,t,d,119,675,.91);
    if(t>.9)board('BASES LOADED',337,601,229,gold);
    return;
  }
  if(beat==='guess'){
    // A swing, then a skip off dirt. The ball never touches the glove.
    const hit=ease((t-.24)/.56),q=clamp((t-.16)/1.65);
    const grip=[72+19*hit,-97+45*hit];
    const batter=actor(pose,t,d,144,649,.92,{pose:'idle',ex:t<.75?'focus':'shock',
      lookY:hit*.85,lean:-.12+.24*hit,crouch:9*hit,near:1,
      left:{target:[grip[0]-15,grip[1]+6],joint:[3,-12]},
      right:{target:grip,joint:[74,-38]},redrawHands:true});
    c.save();c.translate(...batter.right);c.rotate(.22+hit*1.49);
    sprite(2,0,-61,27,165);
    oval(0,0,11,11,ink);c.restore();
    // A gloved catcher at the right edge of the frame.
    box(461,422,99,187,'#152748',26);
    for(let i=0;i<4;i++)box(475,446+i*33,74,23,'#326798',8);
    oval(492,370,65,70,'#264878',ink,6);oval(487,379,54,46,'#ffcb90',ink,4);
    for(let i=0;i<2;i++)oval(462+i*37,371,5,9,ink);
    for(let j=-1;j<2;j++)line([[478+j*28,335],[478+j*30,418]],ink,5);
    for(let j=0;j<3;j++)line([[434,353+j*25],[540,355+j*25]],ink,5);
    const reach=ease((t-1.6)/.4);
    line([[494,449],[477,506],[444,514+reach*63]],ink,16);
    mitt(443,501+reach*67,.9,-.65);
    const dx=q*615-35,dy=q<.6?475+135*(q/.6)**2:610-33*Math.sin(pi*(q-.6)/.4)+36*(q-.6)/.4;
    if(q<1)baseball(dx,dy,16,q*9);
    if(t>1.35)board('MISSED!',289,251,179,gold);
    return;
  }
  if(beat==='test'){
    const go=ease((t-1.43)/.42);
    if(t>=1.5){
      board('DUGOUT',393,247,172);
      line([[344,301],[442,301],[420,285],[442,301],[420,317]],gold,8);
    }
    actor(go>.35?pose:'shrug',go>.35?Math.max(0,t-1.5):t,d,122+Math.max(0,t-1.6)*116,681,.89);
    if(t<1.5)text('K',366,266,99,'#ff6460',105,10);
    return;
  }
  if(beat==='clue'){
    diamond(313,406,.93,true,null,t>1.82,t);
    actor(pose,t,d,108,674,.65);
    if(t>1.05&&t<2.08)text('RUN!',254,293,70,gold,245,12);
    if(t>=2.08)board('1ST TAKEN',348,628,202,gold);
    return;
  }
  if(beat==='replay'){
    const q=t<2.14?-.95+clamp(t/2.14)*.95:clamp((t-2.74)/1.48);
    const point=p=>[227+p*350,p<0?519+232*p+72*p*p:519-128*p+192*p*p];
    const [x,y]=point(q);
    mitt(390,371+25*u,1.66,-.71);
    for(let i=-17;i<q*22;i++)oval(...point(i/22),4,4,ivory);
    if(t>=2.1){
      oval(227,547,39+Math.sin(t*6)*9,10,null,gold,5);
      for(let j=0;j<9;j++){
        const a=clamp((t-2.1)/.71);
        oval(227+(j-4)*a*25,547-Math.sin(pi*a)*(j%4+1)*15,4*(1-a),4*(1-a),'#ffcc74');
      }
    }
    baseball(x,y,29,q*4);
    board(t<2.1?'SLOW REPLAY':'BOUNCE!',187,275,220,t<2.1?ivory:gold);
    actor(pose,t,d,72,688,.53);
    return;
  }
  if(beat==='reveal'){
    const full=t>2.85;
    diamond(300,403,.91,full,null,!full,t);
    if(full)outs(297,208,t);else board('1ST EMPTY',291,209,213,mint);
    actor(pose,t,d,96,685,.57);
    board(full?'CAN STILL RUN':'CAN RUN',333,633,244,gold);
    return;
  }
  if(beat==='proof'){
    const p=ease((t-.92)/3.69);
    diamond(277,409,1.07,true,p,false,t);
    if(t<1.75)oval(277,555,28+5*Math.sin(t*8),28+5*Math.sin(t*8),null,gold,5);
    outs(274,190,t);
    const xx=208+clamp((t-1.7)/2.4)*265;
    baseball(xx,633-66*Math.abs(Math.sin(p*7))*(1-p),15,p*14);
    actor(pose,t,d,60+p*76,685,.44);
    if(p>.94)board('+1 RUN',281,417,160,gold);
    return;
  }
  const won=t>1.38;
  sprite(3,266,638,273,153);
  actor(pose,t,d,248,646,.9);
  board(won?'RUNS   1':'SAFE',252,203,180,gold);
  if(won)for(let j=0;j<66;j++){
    const x=(j*233+18*Math.sin(j+t*3))%540, y=((t-1.38)*(134+j%15*7)+j*87)%770-50;
    if(x>134 && x<352 && y<522)continue;
    c.save();c.translate(x,y);c.rotate(j+t*4);box(-3,-7,6,14,[gold,mint,ivory,'#ff745a'][j%4],1);c.restore();
  }
}

function lettering(label,t,caption,active,cues){
  // Sticker headline and spoken-word emphasis use the same local clock as the Reel rig.
  c.save();c.translate(255,130);c.rotate(-.035);
  const k=1+.045*Math.sin(pi*clamp(t/.26));
  c.scale(k,k);c.font='39px Impact, "Arial Black", sans-serif';
  const width=Math.min(460,c.measureText(label).width+38);
  box(-width/2+4,-24,width,60,ink,10);
  box(-width/2,-32,width,61,ink,9);
  box(-width/2+3,-29,width-6,55,gold,7);
  c.fillStyle=ink;c.textAlign='center';c.textBaseline='middle';
  c.fillText(label,0,-1,width-28);c.restore();
  if(!caption)return;
  const words=caption.toUpperCase().split(' ');
  const offset=cues.filter(([a,b])=>b<=t).reduce((n,[a,b,str])=>n+str.split(' ').length,0);
  c.font='41px Impact, "Arial Black", sans-serif';c.textAlign='center';c.textBaseline='middle';
  const span=row=>row.reduce((n,w)=>n+c.measureText(w).width+10,0)-10;
  let rows=[words];
  if(span(words)>430 && words.length>1){
    let best=Infinity;
    for(let i=1;i<words.length;i++){
      const split=[words.slice(0,i),words.slice(i)],score=Math.max(...split.map(span));
      if(score<best){best=score;rows=split;}
    }
  }
  let index=offset;
  for(const [j,row] of rows.entries()){
    const w=span(row);
    c.save();c.translate(255,763+(j-(rows.length-1)*.5)*47);c.scale(Math.min(1,435/w),1);
    let x=-w/2;
    for(const word of row){
      const half=c.measureText(word).width*.5;
      c.strokeStyle=ink;c.lineWidth=8;c.strokeText(word,x+half,2);c.strokeText(word,x+half,0);
      c.fillStyle=active===index++?gold:'#fffef7';c.fillText(word,x+half,0);
      x+=2*half+10;
    }
    c.restore();
  }
}
function frame([sport,pose,cam,d,label,t,caption,scale,beat,art,active,cues]){
  if(!canvas||canvas.width!==540*scale){
    canvas=createCanvas(540*scale,960*scale);c=canvas.getContext('2d');
    c.scale(scale,scale);c.lineJoin=c.lineCap='round';cast=rig(c);
  }
  c.save();
  const u=t/d, reaction=cam==='reaction', k=reaction?1.06:cam==='detail'?.54:.79;
  if(sport==='baseball'){
    const ratio=Math.max(540/plate.width,960/plate.height);
    const w=plate.width*ratio,h=plate.height*ratio;
    const zoom=beat==='replay'?1.53:1;
    const x=beat==='replay'?0:(540-w)/2;
    c.drawImage(plate,x,beat==='replay'?-312:(960-h)/2,w*zoom,h*zoom);
  }else stadium(sport,(pose==='walk'?112:pose==='run'?606:0)*t*k*1.14);
  if(sport==='baseball') baseballPlay(pose,cam,u,t,d,beat);
  else{
    shot(sport,cam,u,t);
    actor(pose,t,d,reaction?245:109,664,k);
  }
  lettering(label.toUpperCase(),t,caption,active,cues);
  c.restore();
  return Buffer.from(canvas.data());
}
async function main(){
  const input=require('node:readline').createInterface({input:process.stdin});
  let loaded;
  for await (const line of input){
    const data=JSON.parse(line), files=data[9];
    if(files.length && loaded!==files.join("|")){
      [plate,props]=await Promise.all(files.map(file=>loadImage(file)));
      loaded=files.join("|");
    }
    if(!process.stdout.write(frame(data)))await require('node:events').once(process.stdout,'drain');
  }
}
if(require.main===module)main().catch(err=>{console.error(err);process.exit(1);});
module.exports={frame};
