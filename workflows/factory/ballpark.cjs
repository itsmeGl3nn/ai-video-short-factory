'use strict';
// All distances in the illustrated 540 x 960 field. Use the same clock for action and titles.
const {createCanvas,Path2D,loadImage}=require('@napi-rs/canvas');
const {once}=require('node:events');
const ink='#112638',pine='#10483f',dark='#092f30',paper='#ffefc7',white='#fffdf0',
 red='#bb3827',sun='#ffcc48',clay='#cd7842',navy='#214469';
const {sin,cos,PI,abs,min,max,floor}=Math;
const clamp=x=>min(1,max(0,x)), ease=x=>.5-.5*cos(PI*clamp(x));
const mix=(a,b,f)=>a+(b-a)*f;
let c,plate;
function local(x,y,s,r,draw){
 c.save(); c.translate(x,y);c.scale(s,s);c.rotate(r);draw();c.restore();
}
function paint(p,fill,stroke,w){
 if(fill){c.fillStyle=fill;c.fill(p)}
 if(stroke){c.lineWidth=w;c.strokeStyle=stroke;c.stroke(p)}
}
function path(d,f,s,w=3){paint(new Path2D(d),f,s,w)}
function box(x,y,w,h,col,r=0,stroke=null,l=3){
 const p=new Path2D();p.roundRect(x,y,w,h,r);paint(p,col,stroke,l)
}
function oval(x,y,a,b,f,s,w=3){
 const p=new Path2D();p.ellipse(x,y,a,b,0,0,PI*2);paint(p,f,s,w)
}
function line(pts,col=ink,w=4){
 const p=new Path2D();pts.forEach(([x,y],i)=>i?p.lineTo(x,y):p.moveTo(x,y));paint(p,null,col,w)
}
function text(str,x,y,sz,col=paper,width=450,stroke=0,font='Impact'){
 c.font=sz+'px "'+font+'", "Arial Black", sans-serif';c.textAlign='center';c.textBaseline='middle';
 if(stroke){c.strokeStyle=ink;c.lineWidth=stroke;c.strokeText(str,x,y,width)}
 c.fillStyle=col;c.fillText(str,x,y,width)
}
function backdrop(dx=0,z=1){
 const h=960*z,w=h*plate.width/plate.height;
 c.drawImage(plate,(540-w)/2+dx,(960-h)*.6,w,h)
}
function ribbon(str,y=132,w=402,sz=47,col=red,angle=-.035){
 local(259,y,1,angle,()=>{
  for(const j of [-1,1])local(j*w/2,7,1,0,()=>{
   c.scale(j,1);path('M-14 -27 L27 -27 L15 0 L27 27 L-14 27 Z','#882523',ink,3)
  });
  box(-w/2,-36,w,73,ink,5);box(-w/2,-38,w,68,col,4,ink);
  box(5-w/2,-33,w-10,58,null,2,paper,1.5);
  text(str,0,-5,sz,white,w-25);
 })
}
function tag(str,x,y,w,sz=28,color=paper){
 box(x-w/2,y-23,w,46,ink,5);text(str,x,y-1,sz,color,w-17)
}
function rays(x,y,r,t){
 for(let i=0;i<8;i++){
  let a=i*PI/4+t*.35;
  line([[x+r*cos(a),y+r*sin(a)],[x+(r+14)*cos(a),y+(r+14)*sin(a)]],sun,5)
 }
}
function ball(x,y,r,a=0){
 local(x,y,r/30,a,()=>{
  oval(0,0,30,30,'#dfbf90',ink,2.7);oval(-3,-4,26,25,white);
  for(const j of [-1,1])local(0,0,1,0,()=>{
   c.scale(j,1);path('M17 -24 Q-2 0 17 24',null,red,1.5);
   for(let k=-3;k<=3;k++){let y=k*6,x=8+y*y/60;line([[x-2,y-2],[x+3,y+1]],red,1.6)}
  })
 })
}
function mitt(x,y,s,a){
 local(x,y,s,a,()=>{
  path('M-24 53 C-57 32 -82 -14 -65 -24 Q-56 -35 -40 -12 L-44 -47 Q-39 -65 -24 -55 Q-18 -76 1 -61 Q16 -77 26 -54 Q44 -65 48 -38 L55 -10 Q64 27 21 55Z', '#924321',ink,5);
  for(let j=0;j<4;j++)local(-31+21*j,-27+(j===0||j===3?8:0),1,-.14,()=>{
   box(-10,-31,21,72,'#ce7136',10,'#512e20',2);
   line([[-5,-18],[-4,-24],[1,-26]],'#ffbc66',2.7);
   for(let i=0;i<3;i++)line([[-7,-12+i*6],[7,-9+i*6]],'#733419',2);
  });
  path('M-56 -22 Q-39 -7 -37 -38 L-22 -47 L-18 -6 L-42 6Z','#6f361f',ink,2);
  line([[-50,-17],[-27,-31],[-43,-3],[-18,-15]],'#ffb857',3);
  oval(0,8,40,36,'#703419','#542514',2);
  path('M-62 -19 Q-30 -11 -22 22 Q13 50 45 -8 Q52 37 14 50 L-21 49 Q-59 17 -62 -19','#d07a38','#572b19',3);
  path('M-56 -12 Q-48 15 -27 34 M-22 38 Q15 56 38 13',null,'#ffb85d',3);
  for(let i=-4;i<=4;i++)line([[i*6,36-i*i*.7],[i*6+3,44-i*i*.7]],'#5e2617',2.4);
  box(-23,43,48,18,'#ad5226',5,ink);line([[-15,50],[17,50]],paper,2)
 })
}
function bat(x,y,a,s=1){
 local(x,y,s,a,()=>{
  path('M-6 21 L-6 -27 C-6 -66 -16 -105 -16 -164 Q-16 -177 0 -177 Q16 -177 16 -164 C16 -103 6 -63 6 -27 L6 21Z','#da873d',ink,3.6);
  path('M-10 -158 Q-9 -171 7 -168 L2 -103 L-4 -52Z','#ffe09a');
  line([[9,-149],[3,-79]],'#a45629',2);
  box(-8,-20,16,42,ink,4);box(-11,17,22,8,'#d68839',3,ink)
 })
}
function head(x,y,s,a,catching,look,react){
 local(x,y,s,a,()=>{
  oval(0,0,57,55,'#ebd4b2',ink,4);oval(-2,-5,53,50,white);
  for(const j of [-1,1]){
   const dx=j*18;
   oval(dx,1,17,react?21:16,'white',ink,2.6);
   oval(dx+look*7,react?6:3,5,8,ink);oval(dx+look*7-1,0,2,2,white);
   line([[j*31,-23],[j*9,react?-26:-14]],ink,3.6)
  }
  if(react)oval(1,30,7,9,ink);
  else path('M-12 26 Q-1 32 15 21',null,ink,3);
  if(catching){
   path('M-66 0 Q-67 -73 -4 -73 Q60 -75 64 -12 L57 21 L45 -25 Q0 -40 -49 -24 L-58 13Z',pine,ink,5);
   path('M-56 -29 Q-44 -61 0 -61',null,'#549d83',5);
   path('M-56 -29 Q2 -41 54 -28 L51 30 L28 58 L-24 58 L-51 32Z M-49 21 L47 21 M-39 39 L37 39 M-38 -30 L-29 53 M38 -30 L29 53',null,ink,5)
  }else{
   path('M-55 -6 Q-79 -24 -56 -34 L-73 -42 L-34 -49 L-36 -70 L-3 -54 L35 -72 L24 -52 L54 -58 L40 -28 L28 -37 L8 -23 L2 -38 L-32 -26 L-43 0Z','#924726',ink,3);
   path('M-63 -28 Q-67 -77 -13 -79 Q34 -87 55 -40 Q-1 -50 -63 -20Z',navy,ink,4);
   path('M-45 -34 Q-37 -75 -7 -76 M-7 -76 Q24 -74 25 -44',null,'#517aa1',3);
   path('M-8 -39 Q33 -53 84 -40 Q99 -32 76 -29 Q43 -27 -8 -39Z',navy,ink,3.5);
   oval(-10,-80,7,4,ink)
  }
 })
}
function shoe(x,y,a=0){
 local(x,y,1,a,()=>{
  path('M-17 -17 L7 -17 L17 -9 Q43 -9 38 6 L-19 6Z',navy,ink,4);
  line([[-15,1],[34,1]],paper,4);line([[5,-11],[13,-7]],paper,3)
 })
}
function duel(t,p,ballP,shock){
 const load=sin(PI*p),hip=466+load*12;
 oval(142,644,112,14,'#49291d68');
 line([[140,hip],[84-14*load,537],[80+18*p,628]],ink,12);
 line([[150,hip],[197+24*load,543],[199+10*p,629]],ink,12);
 shoe(80+18*p,632,-.08*p);shoe(199+10*p,632);
 local(142,hip,1,-.14+.23*p,()=>{
  path('M-33 -104 L-47 -81 L-31 -65 L-31 -1 L34 -1 L33 -67 L49 -80 L27 -105Z','#ebdfbe',ink,5);
  for(const x of [-22,-11,0,11,22])line([[x,-94],[x,-8]],'#90836b',1.3);
  line([[-31,-7],[32,-7]],ink,10);line([[-16,-98],[0,-82],[14,-98]],navy,5);
  line([[0,-80],[0,-15]],navy,2);
  for(let i=0;i<3;i++)oval(6,-70+i*19,2,2,navy)
 });
 head(134+34*p,311+load*10+3*sin(t*7),1.13,.07*p,false,.9,shock);
 const x=207+21*p,y=373+58*p;
 line([[114,391],[130,451],[x-7,y+6]],ink,11);line([[185,390],[198+19*p,367+23*p],[x,y]],ink,11);
 const ang=.23+p*1.17;
 if(p>.2&&p<.93)path('M241 223 Q365 242 385 400 Q348 304 241 223','#fff5cb85');
 bat(x,y,ang,.86);
 for(const v of [-9,8])oval(x+v*sin(ang),y-v*cos(ang),10,11,paper,ink,3);
 oval(469,636,84,12,'#49291d66');
 const drop=shock?ease((t-1.55)*2):0;
 line([[484,538],[430,560],[455,628]],ink,13);line([[486,538],[525,595],[513,629]],ink,12);
 shoe(445,631);shoe(509,631);
 box(439,424,82,118,paper,25,ink,5);
 for(let j=0;j<5;j++)box(437,437+j*19,78,19,pine,7,ink,3);
 head(463+drop*12,374+drop*18,.98,-.15+.24*drop,true,-.9,shock);
 line([[486,456],[457,517],[406,491]],ink,13);
 mitt(411,470+drop*29+5*sin(4*t),.88,-.34+.13*drop);
 if(ballP>=0){
  const x=-32+ballP*402,y=493+ballP**2*39;
  line([[x-72,y-13],[x,y]],'#fff6cfaa',6);ball(x,y,15,ballP*11)
 }
}

function chalk(b,scale=1){
 const pts=[[0,126],[126,0],[0,-126],[-126,0],[0,126]];
 const i=min(3,floor(b)), u=b-i;
 return [mix(pts[i][0],pts[i+1][0],u)*scale,mix(pts[i][1],pts[i+1][1],u)*scale]
}
function runner(b,color=sun){
 const [x,y]=chalk(b);oval(x+2,y+5,15,15,'#101a27aa');oval(x,y,15,15,color,ink,3);oval(x-3,y-5,5,4,'#ffffff99')
}
function yard(x,y,k,draw){
 local(x,y,k,0,()=>{
  oval(0,0,171,171,dark,ink,5);oval(0,0,163,163,'#24715a',paper,2);
  c.save();c.beginPath();c.arc(0,0,161,0,PI*2);c.clip();
  for(let j=-6;j<6;j+=2)box(-180,j*28,360,28,'#ffffff0f');
  c.restore();
  line([[-131,-6],[0,126],[131,-6]],white,3);
  const pts=[0,1,2,3,4].map(q=>chalk(q));
  line(pts,clay,32);line(pts,paper,2);
  oval(0,0,25,25,clay);box(-9,-2,18,4,paper);
  for(let i=1;i<4;i++)local(...pts[i],1,.785,()=>box(-11,-11,22,22,white,2,ink,2));
  path('M-13 113 L13 113 L13 129 L0 141 L-13 129Z',white,ink,2);
  draw()
 })
}
function rule(t){
 if(t<2.53){
  backdrop(-70,1.35);
  const p=clamp(t/.94),u=max(0,t-.94);
  const x=t<.94?12+220*p:232+208*u;
  const y=t<.94?421+60*p*p:u<.58?481+85*u+217*u*u:603-46*abs(sin((u-.58)*6))*max(0,1-u*.6);
  mitt(323+19*sin(clamp(u/.32)*PI),417+12*ease(t),2.37,-.2+.17*sin(clamp(u/.32)*PI));
  oval(x,638,34,8,'#43261550');ball(x,y,36,t*6);
  if(u>0&&u<.35)rays(232,481,39+u*72,t);
 }else{
  backdrop(-30);box(0,0,540,960,'#0a2e3190');
  const two=t>=5.38;
  yard(255,397,1.05,()=>{
   let end=ease((t-2.58)/.74)*.76;
   line([chalk(.06),chalk(end)],sun,8);
   if(end>.72)local(...chalk(end),1,0,()=>path('M-17 -5 L9 -9 L5 17Z',sun));
   oval(126,0,24+sin(t*8)*3,24+sin(t*8)*3,null,sun,3);
   if(two)runner(1);
   runner(0,'#85eeea');
  });
  for(let i=0;i<2;i++){
   const lit=t>5.76+i*.21;
   oval(225+i*56,336,17,17,lit?'#ff512c':dark,white,3);
   if(lit)oval(221+i*56,331,5,5,paper)
  }
  tag('FIRST EMPTY',128,620,193,29,two?paper:sun);text('OR',257,620,29,white,46,6);
  tag('TWO OUTS',379,620,163,29,two?sun:paper)
 }
 ribbon('Dropped third strike',135,413,43)
}
function scoreboard(final,t){
 backdrop(54*sin(t*.24),1.09);
 const p=final?1:ease((t-2.75)/1.37);
 local(256,410,.54+.46*p+(final?.022*ease(t/5):0),0,()=>{
  for(const x of [-172,172]){
   box(x-8,96,17,210,dark,0,ink);
   box(x-2,-219,5,130,ink);
   local(x,-217,1,.08*sin(t*3),()=>path('M0 0 Q32 1 64 16 L0 35Z',red,ink,2))
  }
  box(-211,-157,422,319,ink,8);box(-205,-151,410,300,pine,5,paper,3);
  box(-197,-143,394,284,null,4,'#8fad88',2);
  text('WORLD SERIES   •   GAME 4',0,-112,33,paper,355);
  line([[-184,-87],[184,-87]],paper,2);
  for(let j=0;j<2;j++){
   let y=-44+j*79;
   text(j?'NYY':'BKN',-87,y,63,white,170);
   box(14,y-35,144,69,ink,5);
   text(j?(final?'7':'3'):'4',85,y,66,j===Number(final)?sun:white,110);
   line([[15,y],[156,y]],'#10242a65',2);
   for(let x of [-188,188])oval(x,y,3,3,paper)
  }
  line([[-184,79],[184,79]],paper,2);
  if(final)text('FINAL',0,109,41,sun,193);
  else{
   text('TOP  9',-110,107,30,white,120);text('2 OUTS',26,107,30,white,102);
   for(let j=0;j<2;j++)oval(112+35*j,108,13,13,t>6.3+j*.25?'#ff532f':ink,paper,2)
  }
 });
 ribbon(final?'FINAL SCORE':'BROOKLYN  •  1941',131,final?294:401,45);
 if(!final&&t<2.9){
  const z=ease((t-2.4)/.5);
  local(260,587,1-z*.9,-.045,()=>tag('EBBETS FIELD',0,0,240,32,sun))
 }
}
function fans(t,sad=false){
 const k=sad?ease(t/2):ease(t/.45);
 for(let row=0;row<(sad?1:3);row++)for(let i=-1;i<7;i++){
  const j=(i+row*3+10)%4,x=i*114+row*40+12;
  const y=sad?622+k*42+sin(i*2)*10:399+row*133-74*k+16*sin(i*3+t*3);
  local(x,y,sad?.87:1.07,0,()=>{
   const col=[red,pine,navy,'#ae683a'][j];
   for(let v of [-1,1]){
    let lift=sad?0:k;
    line([[v*17,58],[v*52,60-62*lift],[v*53,91-149*lift]],ink,8);
    oval(v*53,91-149*lift,9,10,paper,ink,3)
   }
   box(-34,31,68,77,col,13,ink,4);
   path('M-17 32 L0 56 L18 32',paper,ink,2);
   oval(0,0,42,42,white,ink,4);
   for(let v of [-1,1]){
    if(sad)oval(v*13,3+7*k,4,6,ink);
    else line([[v*25,5],[v*17,-3],[v*8,5]],ink,4)
   }
   if(sad)path('M-10 28 Q0 18 10 28',null,ink,3);
   else oval(0,21,10,11,ink);
   local(0,-31,1,.1*sin(i*5+t),()=>{
    box(-32,-31,64,32,j%2?paper:col,9,ink);
    box(-32,-14,64,11,j%2?red:ink);box(-47,-3,94,7,paper,3,ink)
   })
  })
 }
}
function rally(t){
 backdrop(8*sin(t));box(0,0,540,960,'#051e25a6');
 const q=t<2.05?0:t<3.85?1:t<5.85?2:t<7.67?3:4;
 const p=t-[0,2.05,3.85,5.85,8.06][q];
 const hit=q===2||q===4;
 const score=3+(q>=3?2:0)+(hit?Number(p>=1.18)+Number(p>=1.53):0);
 tag('BKN   4',153,133,181,41);tag('NYY   '+score,356,133,181,41,sun);
 yard(256,392,1.18,()=>{
  const run=(a,b,d)=>{
   let f=ease(p/d);
   let steps=[chalk(a)];
   for(let v=a+1;v<a+(b-a)*f;v++)steps.push(chalk(v));
   steps.push(chalk(mix(a,b,f)));line(steps,sun,6);
   if(f<1||b!==4)runner(mix(a,b,f),a===0?'#83e5e2':sun)
  };
  if(q===0)runner(1);
  if(q===1){run(1,2,.91);run(0,1,1.19)}
  if(hit){
   run(2,4,1.18);run(1,4,1.53);run(0,2,1.62);
   if(p>1.18&&p<1.84)rays(0,126,18,p)
  }
  if(q===3){runner(2);run(0,1,1.16)}
 });
 tag(['TWO OUTS','SINGLE','DOUBLE','WALK','ANOTHER DOUBLE'][q],254,635,332,36,sun)
}
function sprint(u){
 const land=ease((u-2.28)/.26),phase=(u-2.54)*PI/.38;
 const x=157+31*land+15*ease((u-2.54)/.32),y=456-11*cos(2*phase)*(1-land)+7*land;
 oval(x,631,117,12,'#451d2255');
 for(const side of [-1,1]){
  const stride=side*cos(phase),high=max(0,-side*sin(phase));
  const toeX=x+mix(96*stride,side*79,land);
  const toeY=mix(621-87*high,side>0?590:620,land);
  const kneeX=(x+toeX)/2+32+high*45,kneeY=(y+toeY)/2-12*high;
  line([[x,y],[kneeX,kneeY],[toeX,toeY-10]],ink,13);
  line([[toeX,toeY-12],[mix(toeX,kneeX,.62),mix(toeY,kneeY,.62)]],navy,10);
  shoe(toeX,toeY-6,high*.67*(1-land))
 }
 local(x,y,1,.27-.25*land,()=>{
  const wave=cos(phase)*(1-land);
  line([[21,-88],[51-54*wave,-45],[93-47*wave,-98+43*wave]],ink,12);
  oval(93-47*wave,-98+43*wave,10,11,paper,ink,3);
  path('M-35 -103 L-54 -73 L-35 -63 L-31 6 L34 6 L33 -65 L51 -75 L31 -100Z',paper,ink,5);
  for(let j=-2;j<3;j++)line([[j*11,-92],[j*11,-6]],'#8f8369',1.4);
  line([[-31,-3],[33,-3]],ink,9);
  line([[-30,-81],[-50+55*wave,-33],[12+73*wave,-66-47*wave]],ink,12);
  oval(12+73*wave,-66-47*wave,10,11,paper,ink,3);
  head(9,-152,1.07,-.17,false,.84,land<.56)
 })
}
function chase(t){
 if(t<3.46){
  backdrop(56-32*t,1.29);
  for(let j=0;j<14;j++)box(j*48-t*23,325,2,169,'#0f271a66');
  let x=152+111*t;
  let y=t<.96?439+157*t*t:584-abs(sin((t-.96)*5.43))*77*Math.exp(-1.7*(t-.96));
  mitt(212-124*ease(t/1.33),360+55*ease(t/.9),1.72,-.28-.64*ease(t/.84));
  oval(x,619,30,7,'#361d185e');ball(x,y,31,t*6);
  if(t<.55)rays(x,y,42+17*t,t);
  ribbon('EXCEPT…',131,236);
 }else{
  const u=t-3.46;
  backdrop(94-60*min(u,2.55),1.4);
  for(let i=0;i<23;i++)box(0,561+i*19,540,19,i%2?'#bb6136':'#bf6538');
  for(let i=0;i<72;i++)box(560-((i*153.7+min(u,2.55)*335)%610),570+i*23%239,13+i%29,1.7,'#833f2c77');
  const bag=275+max(0,2.55-u)*335;
  line([[0,606],[540,606]],paper,9);
  path('M'+(bag-95)+' 594 l100 -33 l103 34 l0 21 l-94 37 l-109 -37Z','#c8aa85',ink,4);
  path('M'+(bag-95)+' 594 l100 -33 l103 34 l-94 36Z',white,ink,3);
  sprint(u);
  if(t>=5.99){rays(281,595,52,t);ribbon('SAFE',129,191,52,pine)}
  else ribbon('TO FIRST',129,264)
 }
}

function closeup(u){
 backdrop(-55,1.25);
 bat(-64,634,.96,1.21);
 mitt(344,426,1.5+u*.86,-.24);
 ball(131,465,31+u*8,.59);
}
function scene(id,t){
 if(id===0){
  if(t<.32){
   local(270,440,1+ease(t/.32)*.23,0,()=>{c.translate(-270,-440);closeup(1)})
  }else{
   const q=clamp((t-.82)/1.12);
   const z=1+.14*ease((t-1.64)/1.18);
   local(350,450,z,0,()=>{
    c.translate(-350,-450);backdrop();
    duel(t,ease((t-.63)/.77),t<.82?-1:q*.91,t>1.55)
   })
  }
  c.globalAlpha=ease(t/.18);
  ribbon('STRIKE 3... SAFE?!',137,407,48);
  c.globalAlpha=1;
 }else if(id===1)rule(t);
 else if(id===2)scoreboard(false,t);
 else if(id===3){
  if(t<1.1){
   backdrop();box(0,0,540,960,'#0e293a55');
   ribbon('FULL COUNT',134,331);
   local(258,418,1+.09*ease(t),0,()=>{
    box(-188,-151,376,302,pine,10,ink,6);
    box(-178,-141,356,282,null,6,paper,2);
    text('3 – 2',0,-66,113,sun,309);
    for(let i=0;i<2;i++){
     text(i?'STRIKES':'BALLS',-81,25+65*i,34,paper,142);
     for(let j=0;j<3-i;j++)oval(33+j*48,25+65*i,17,17,i?'#ff6341':'#9edf8f',ink)
    }
   })
  }else if(t<4.66){
   const p=ease((t-1.91)/.72);
   const q=t<2.22?-1:clamp((t-2.22)/2.47)*.87;
   const z=1+.16*ease((t-2.4)/2.18);
   local(308,462,z,0,()=>{
    c.translate(-308,-462);backdrop();duel(t-1.1,p,q,t>4)
   });
   if(t>4.1)rays(307,532,33,t);
   ribbon(t<4.1?'FULL COUNT  •  3–2':'STRIKE THREE',134,390,42)
  }else{
   backdrop();fans(min(t-4.66,1.74));
   ribbon('GAME OVER!',134,328,49);
   if(t>6.72)box(0,0,540,960,'#e7bc681c')
  }
 }else if(id===4)chase(t);
 else if(id===5)rally(t);
 else if(id===6){scoreboard(true,t);fans(t,true)}
 else {
  if(t<2.19){backdrop();duel(t,ease((t-.6)/1.1),-1,t>1.8)}
  else closeup(ease((t-2.2)/2.68));
  if(t<2.19)ribbon('STRIKE THREE',132,330);
  else if(t>3.6){
   c.globalAlpha=ease((4.95-t)/.22);
   ribbon('WATCH THE CATCHER',132,411,42,pine);
   c.globalAlpha=1;
  }
 }
}
function captions(cues,t){
 const cue=cues.find(([a,b])=>t>=a&&t<b);
 if(!cue)return;
 const list=cue[2],index=list.reduce((n,[word,start])=>n+Number(start<=t),-1);
 c.font='46px Impact, "Arial Black", sans-serif';c.textAlign='center';c.textBaseline='middle';
 const words=list.map(([w])=>w.toUpperCase());
 const length=row=>row.reduce((w,a)=>w+c.measureText(a).width+10,-10);
 let rows=[words];
 if(length(words)>426&&words.length>1){
  let best=1e5;
  for(let n=1;n<words.length;n++){
   const test=[words.slice(0,n),words.slice(n)],v=max(...test.map(length));
   if(v<best){rows=test;best=v}
  }
 }
 let i=0;
 rows.forEach((row,j)=>{
  const w=length(row);
  c.save();c.translate(255,737+(j-(rows.length-1)*.5)*53);c.scale(min(1,429/w),1);
  let x=-w/2;
  for(const word of row){
   const half=c.measureText(word).width/2;
   c.lineWidth=9;c.strokeStyle=ink;c.strokeText(word,x+half,2);c.strokeText(word,x+half,0);
   c.fillStyle=i===index?'#ffdc4f':white;c.fillText(word,x+half,0);i++;x+=2*half+10;
  }
  c.restore()
 })
}
async function main(spec){
 const {scale,fps,cues,durations}=spec;
 plate=await loadImage(spec.plate);
 const canvas=createCanvas(540*scale,960*scale);
 c=canvas.getContext('2d');c.scale(scale,scale);c.lineJoin=c.lineCap='round';
 const shade=c.createLinearGradient(0,620,0,945);
 shade.addColorStop(0,'#10202700');shade.addColorStop(1,'#102027ce');
 for(let i=0;i<durations.length;i++)for(let n=0;n<durations[i]*fps;n++){
  const t=n/fps;
  c.save();scene(i,t);box(0,620,540,340,shade);captions(cues[i],t);c.restore();
  if(!process.stdout.write(Buffer.from(canvas.data())))await once(process.stdout,'drain')
 }
}
if(require.main===module)main(JSON.parse(process.argv[2])).catch(e=>{console.error(e);process.exit(1)});

