'use strict';
// Gym Bros Stick, second character pass. All artwork below is drawn in local
// joint coordinates. The reference illustration is never moved or deformed.
const {Path2D} = require('@napi-rs/canvas');
const {sin,cos,PI,atan2,hypot,min,max,abs} = Math;
const INK='#15101b', PAPER='#fffdfb', SHADOW='#ded7e6', RUBY='#ed1a2e';
const clamp=(x,a=0,b=1)=>min(b,max(a,x));
const mix=(a,b,q)=>a+(b-a)*q;
const ease=q=>clamp(q)**2*(3-2*clamp(q));
const ramp=(t,start,len=.3)=>ease((t-start)/len);
const lerp=(a,b,q)=>[mix(a[0],b[0],q),mix(a[1],b[1],q)];
const paths=new Map();
function path(d){
  if(typeof d!=='string')return d;
  if(!paths.has(d))paths.set(d,new Path2D(d));
  return paths.get(d);
}

function pen(c){
  c.lineJoin='round';c.lineCap='round';
  function local(x,y,a,s,k,draw){
    c.save();c.translate(x,y);c.rotate(a);c.scale(s,k);draw();c.restore();
  }
  function paint(p,color,stroke=INK,w=2.6){
    if(color){c.fillStyle=color;c.fill(p)}
    if(stroke && w>0){c.strokeStyle=stroke;c.lineWidth=w;c.stroke(p)}
  }
  function shape(d,...args){paint(path(d),...args)}
  function line(d,w=2.2,col=INK){shape(d,null,col,w)}
  function fill(d,col){shape(d,col,null)}
  function clip(d,draw){c.save();c.clip(path(d));draw();c.restore()}
  function oval(x,y,rx,ry,color,edge=INK,w=2.5,a=0){
    const p=new Path2D();p.ellipse(x,y,rx,ry,a,0,2*PI);paint(p,color,edge,w);
  }
  function box(x,y,w,h,r,...args){
    const p=new Path2D();p.roundRect(x,y,w,h,r);paint(p,...args);
  }
  function seg(pts,w,col=INK){
    const p=new Path2D();p.moveTo(...pts[0]);
    for(const point of pts.slice(1))p.lineTo(...point);
    paint(p,null,col,w);
  }
  function grad(x0,y0,x1,y1,start,end){
    const g=c.createLinearGradient(x0,y0,x1,y1);
    g.addColorStop(0,start);g.addColorStop(1,end);return g;
  }
  return {local,shape,fill,line,oval,box,clip,seg,grad,c};
}

function rig(c){
  const {local,shape,fill,line,oval,box,clip,seg,grad}=pen(c);

  // Bill, quiff and tied ponytail change the silhouette even at phone size.
  function hairBack(name,t,agitation){
    if(name==='Milo'){
      shape('M-45 -26 Q-97 -13 -106 5 Q-108 17 -93 21 C-67 27 -47 8 -31 -9Z','#1b275f',INK,3);
      line('M-101 9 C-92 -3 -72 -9 -52 -16',2,'#4269ef');
    }
    if(name==='Bella'){
      local(-44,-39,-.18+sin(t*3.1)*.035+agitation*.13,1,1,()=>{
        shape('M9 7 C-18 -53 -72 -18 -74 21 C-78 68 -37 99 -63 119 Q-77 126 -85 98 C-88 143 -39 154 -24 121 C-2 78 -57 32 -6 24Z','#482627',INK,3.2);
        fill('M0 5 Q-21 -25 -48 -9 C-80 10 -65 55 -52 75 Q-60 17 -29 16 Q-14 16 0 5','#713e30');
        fill('M-19 17 C-70 27 -13 92 -42 123 Q-62 145 -81 115 Q-70 145 -44 138 C10 124 -53 43 -8 30Z','#2e1b23');
        line('M-68 34 Q-74 -7 -32 -8 M-59 109 Q-40 104 -49 68',1.9,'#a45b40');
        shape('M-19 2 Q-5 -15 12 7 L12 32 L-12 34 Q-30 26 -19 2','#05a99d');
        line('M-15 3 Q-9 -1 -5 2 M-20 13 Q-9 8 -4 12',4,'#51f1d1');
      });
    }
    if(name==='Rex'){
      local(-47,-27,sin(t*5)*.08+agitation*.2,1,1,()=>{
        shape('M9 -7 C-14 -33 -45 -24 -55 -9 L-49 13 Q-34 -4 -3 7Z',RUBY,INK,3);
        shape('M5 -3 Q-34 -4 -35 47 L-15 39 L-11 43 Q-13 24 8 5Z','#e52031',INK,3);
        fill('M0 -3 Q-26 4 -35 40 Q-32 4 -11 -8Z','#a4072e');
        line('M-3 -4 Q-20 -15 -33 -11 M-6 0 Q-24 9 -25 22',1.7,'#72132b');
        oval(0,0,8,11,RUBY);
      });
      shape('M-47 -3 Q-66 -15 -62 -42 L-69 -53 Q-52 -49 -55 -76 Q-42 -61 -27 -63 Q-44 -76 -33 -91 Q-24 -70 -8 -72 Q-18 -87 -11 -94 Q3 -70 22 -72 Q41 -75 45 -88 Q53 -70 40 -62 Q67 -56 67 -74 Q80 -53 55 -42 Q72 -39 69 -23 Q58 -32 48 -26 L28 -13Z','#3b2423',INK,3.3);
      fill('M-47 -44 Q-35 -59 -22 -58 Q-29 -63 -30 -69 Q-11 -58 2 -63 Q-5 -67 -8 -76 Q10 -59 31 -66 Q23 -59 16 -58 Q42 -53 55 -60 Q53 -53 41 -45Z','#60382c');
      line('M-23 -54 Q-14 -61 5 -55 M15 -56 Q40 -47 45 -53',2,'#91513a');
    }
  }

  function hairFront(name){
    if(name==='Milo'){
      shape('M-56 4 Q-66 -36 -43 -56 Q-20 -80 14 -64 Q38 -51 46 -32 Q15 -42 -25 -18Z','#344fe1',INK,3.3);
      fill('M-56 1 Q-65 -38 -35 -59 Q-51 -36 -36 -11Z','#1c2c82');
      line('M-25 -64 Q-48 -52 -37 -14 M-18 -60 Q-6 -68 11 -61',1.6);
      line('M-53 -19 Q-54 -40 -38 -52',2.4,'#507cf8');
      oval(-17,-67,6,2.6,'#4259e9',INK,2,-.12);
      shape('M-13 -30 C-15 -55 12 -53 20 -33Z','#5a3427',INK,2.2);
      shape('M-17 -27 L-18 -36 Q-3 -44 25 -44 L26 -35 Q3 -36 -17 -27Z','#4f77f9',INK,2);
      for(let i=0;i<3;i++)oval(-10+i*7,-35-1.75*i,1.6,1.6,INK,null);
      shape('M12 -40 Q24 -62 53 -75 L40 -57 Q66 -60 78 -45 Q58 -50 48 -42 Q66 -38 68 -24 Q44 -37 29 -35 Q33 -29 22 -23 Q25 -28 12 -40Z','#8a4729',INK,2.6);
      fill('M23 -40 Q38 -61 47 -67 L34 -51 Q47 -55 62 -51 Q40 -51 23 -40','#c5763b');
      line('M34 -38 Q40 -43 50 -46',1.5,'#462224');
    }
    if(name==='Bella'){
      shape('M-48 20 Q-62 11 -62 -16 C-62 -53 -26 -75 6 -62 Q31 -59 51 -35 Q56 -28 64 -30 Q64 -23 56 -19 Q66 8 48 28 Q55 5 42 -15 Q17 -22 4 -42 Q-11 -21 -46 -18 Q-56 -6 -48 20Z','#603127',INK,3.1);
      fill('M-52 -21 Q-57 -59 -14 -61 Q-31 -57 -26 -53 Q-37 -47 -38 -42 Q-42 -30 -52 -21 M14 -54 Q36 -43 48 -30 Q31 -32 14 -54','#8d4d32');
      line('M0 -51 Q-10 -25 -42 -24 M8 -42 Q22 -23 53 -19',1.45,'#311921');
      line('M-45 -40 L-40 -45 M-35 -48 L-32 -50 M28 -42 Q36 -33 41 -32',2.5,'#bd724d');
    }
    if(name==='Rex'){
      shape('M-52 -20 Q-57 -33 -49 -41 C-29 -64 31 -63 53 -33 L52 -18 Q7 -53 -52 -20Z',RUBY,INK,3);
      fill('M-51 -23 L-53 -31 Q-11 -58 34 -37 Q-3 -52 -51 -23','#af1230');
      line('M-31 -45 Q-5 -58 25 -46',3.2,'#ff634e');
      line('M42 -30 L49 -28',1.8,'#9f0b27');
    }
  }

  function eye(side,expression,lookX,lookY,blink,t){
    const dry=expression==='dry'||expression==='doubt';
    const confident=expression==='smug'||expression==='focus';
    const wide=expression==='panic'||expression==='strain'||expression==='shock';
    const shut=expression==='laugh'||expression==='squeeze';
    const size=wide?19:dry?17.1:16.5;
    let h=wide?22:dry?17:18.4;
    const tilt=side*(confident?.18:wide?-.14:.05);
    local(side*(size-.35),dry?0:wide?-1:-1,tilt,1,1,()=>{
      if(blink>.76||shut){
        line(shut?'M-15 6 Q0 -10 15 5':'M-15 1 Q0 8 15 0',3.2);
        if(shut)line('M-11 8 Q-3 1 5 5',1.4);
        return;
      }
      h*=1-blink*.84;
      const shapeEye=new Path2D();
      shapeEye.ellipse(0,0,size,h,0,0,2*PI);
      clip(shapeEye,()=>{
        c.fillStyle='white';c.fillRect(-26,-24,52,48);
        const px=clamp(lookX*(size*.54)-side*(wide?3.9:3.2),-size+3,size-3);
        const py=clamp(lookY*7+1,-h+1,h-1);
        oval(px,py,wide?4.5:5.4,wide?6:6.7,INK,null);
        oval(px+1.4,py-2.6,1.55,1.9,PAPER,null);
        const lid=dry?(side===1?-1:1):confident?-4:-22;
        if(dry||confident){
          local(0,lid,confident?-.35*side:side*.05,1,1,()=>{
            box(-24,-25,48,25,0,'#f7f1f1',INK,2.5);
          });
        }
      });
      c.lineWidth=2.3;c.strokeStyle=INK;c.stroke(shapeEye);
      if(wide)line('M-14 18 Q-9 23 -3 23',1.4,'#50414e');
    });
  }

  function brow(side,ex,coach){
    const worried=['strain','panic','guilt','squeeze','worried'].includes(ex);
    local(17*side,-18,0,side,1,()=>{
      if(worried)fill('M-14 -15 Q-11 -16 -8 -12 Q-1 -4 16 -7 Q12 -2 1 -3 Q-11 -5 -14 -15',INK);
      else if(ex==='smug'||ex==='focus'||ex==='laugh')fill('M-17 10 Q-9 -10 17 -8 Q-2 -5 -13 11Z',INK);
      else if(ex==='dry'||ex==='doubt'){
        if(side>0)fill('M-15 -4 Q3 -17 18 -3 Q7 -9 -12 0Z',INK);
        else fill('M-15 4 Q1 -1 15 -1 Q0 2 -14 7Z',INK);
      } else fill('M-13 -3 Q-1 -15 15 -6 Q2 -9 -11 0Z',INK);
      if(coach)fill('M12 16 Q21 16 23 10 Q22 19 13 20Z',INK);
    });
  }

  // Consonants, rounded vowels, laughs and clenched-teeth reactions.
  function mouth(ex,v,t){
    const cheerful=['joy','smug','laugh','grin'].includes(ex);
    const panic=['strain','panic','squeeze'].includes(ex);
    const talk=v>.10;
    const down=ex==='guilt'||ex==='worried';
    local(0,panic?29:28,cheerful?-.1:.028,panic?.92:1,.92,()=>{
      if((panic||ex==='laugh'||ex==='grin') && !talk){
        if(panic){
          const d='M-28 7 C-26 -10 -3 -9 10 -6 Q26 -4 26 10 Q25 15 18 12 Q1 6 -19 12 Q-30 16 -28 7Z';
          shape(d,'white',INK,2.6);
          clip(d,()=>{
            for(let i=-20;i<=20;i+=10)seg([[i-2,-9],[i+1,14]],1.25);
          });
          line('M-15 17 Q-9 14 -3 14',1.4);
        }else if(ex==='grin'){
          shape('M-20 -3 Q6 5 24 -9 C20 14 -10 17 -20 -3Z','white',INK,2.4);
          line('M-16 2 Q8 9 22 -4',1.1);
        }else mouthOpen(1,true,false,1);
      } else if(talk) {
        const round=v<.29 || (sin(18*t)<-.67 && v>.34);
        mouthOpen(v,cheerful,round,ex==='dry'?.6:1);
      } else if(cheerful){
        line('M-15 0 Q2 14 22 -5 M17 -6 Q22 -8 24 -4',2.6);
      } else if(ex==='shock'){
        oval(1,3,9,11,'#381223',INK,2.2);
        oval(1,9,5,3,'#fb7d86',null);
      } else if(ex==='focus'){
        line('M-14 1 Q2 4 15 -3',2.6);
      } else {
        line(down?'M-16 6 Q-3 -5 13 5':'M-12 1 Q-5 -5 12 2',2.6);
      }
    });
  }
  function mouthOpen(v,cheerful,round,s){
    const w=(round?.4:1)*s*(.72+v*.3);
    const h=(.39+.67*v)*(round?.93:1)*(s*.5+.5);
    local(0,cheerful?-3:1,0,w,h*.88,()=>{
      const d=round?'M-19 2 C-19 -23 21 -23 21 2 C21 26 -19 26 -19 2Z':
        cheerful?'M-29 -4 Q5 2 29 -12 Q21 19 4 20 Q-12 21 -29 -4Z':
        'M-26 6 Q-23 -12 2 -11 Q24 -11 24 5 C24 15 14 16 -1 15 Q-28 18 -26 6Z';
      shape(d,'#450e22',INK,2.6);
      clip(d,()=>{
        if(!round)shape(cheerful?'M-25 -11 L28 -19 L23 -5 Q4 8 -20 3Z':'M-25 -21 L23 -21 L20 -4 Q-2 -1 -19 -4Z','white',INK,1.6);
        oval(9,21,18,12,'#ff7186',INK,1.5);
        line('M7 17 L11 12',1.3,'#bb3550');
      });
      line(d,2.6);
    });
  }
  function face(name,o){
    const {ex,t,lookX,lookY,talk,blink,sweat}=o;
    if(!o.behind)hairBack(name,t,o.energy);
    oval(0,0,54,53,grad(-40,-29,45,31,'#fffefd','#fff8f5'),INK,3.25);
    fill('M-52 -4 C-49 42 -1 56 32 39 C-3 70 -54 42 -52 -4',SHADOW);
    line('M-47 -6 Q-48 2 -44 12',1.4,'#f3ecf8');
    local(6+lookX*3,2+lookY*2,-.025,1,1,()=>{
      for(const k of [-1,1])eye(k,ex,lookX,lookY,blink,t);
      mouth(ex,talk,t);
      if(ex==='guilt'||ex==='worried')for(const k of [-1,1]){
        for(let a=0;a<3;a++)seg([[k*(25+a*4),19],[k*(28+a*4),14]],1.15,'#db8180');
      }
    });
    hairFront(name);
    local(6+lookX*3,2+lookY*2,0,1,1,()=>{
      for(const k of [-1,1])brow(k,ex,name==='Bella');
    });
    if(sweat){
      const drop=(x,y,angle,k)=>local(x,y,angle,k,k,()=>{
        shape('M0 -10 C-1 -6 -7 0 -5 5 Q-4 10 1 9 Q10 7 0 -10','#77defa',INK,1.6);
        line('M-2 0 Q-4 3 -2 5',1.8,PAPER);
      });
      drop(-40,4+((t*19)%18),.13,.94);
      drop(-33,21+sin(8*t)*4,.4,.58);
      for(let j=0;j<3;j++){
        const u=(t*1.9+j/3)%1;
        const q=sin(PI*u);
        drop(42+u*34,5+(j-1)*u*37-5*q,(j-1)*.6+1.5,q*.75);
      }
    }
  }


  function shoe(name,x,y,angle,dir,base) {
    local(x,y,angle,dir,1,()=>{
      const accent=name==='Rex'?RUBY:base,main=name==='Rex'?'#2d232a':base;
      shape('M-16 3 L-14 -13 Q-11 -18 -2 -13 L1 -18 Q13 -21 14 -12 L22 -5 Q35 -5 37 8 L36 14 Q16 19 -17 14Z',main,INK,2.6);
      fill('M-13 -11 Q-3 -10 0 -4 L-11 -6 L-14 -1Z',PAPER);
      fill('M-14 -3 Q-9 -5 4 2 L-13 6Z',accent);
      shape('M14 8 Q22 -10 33 0 L37 9Z',name==='Rex'?RUBY:PAPER,INK,1.9);
      shape('M-17 6 Q11 11 37 6 L37 14 Q26 19 -17 15Z',PAPER,INK,2.2);
      line('M-13 10 L-1 11',1.4,SHADOW);
      for(let i=0;i<3;i++){
        seg([[i*4,-9+i*4],[11+i*4,-11+i*4]],5,INK);
        seg([[i*4,-9+i*4],[11+i*4,-11+i*4]],2.5,PAPER);
      }
    });
  }

  function shorts(name,col){
    const rex=name==='Rex',girl=name==='Bella';
    local(0,0,0,rex?1.31:1, rex?1.12:1,()=>{
      const d='M-28 -9 Q3 -4 29 -9 L36 39 L6 43 L1 26 L-2 44 L-34 40Z';
      shape(d,grad(-10,-5,4,47,rex?'#221c2a':'#191a30',rex?'#42313a':'#363958'),INK,2.8);
      clip(d,()=>{
        for(const k of [-1,1])local(0,0,0,k,1,()=>{
          line('M24 0 L31 43',6,girl?'#6ef2d3':rex?col:PAPER);
          if(!girl)line('M18 0 L25 43',2,rex?col:PAPER);
        });
        fill('M-35 -5 L32 -3 L32 10 Q15 22 -29 15Z','#130b204c');
      });
      line('M-2 45 L2 17 Q-2 21 -8 25',1.7);
    });
  }
  function miloTee(color){
    shape('M-13 -94 L-27 -91 Q-33 -75 -26 -45 L-24 -23 L-30 -12 L-26 -11 L-33 2 Q-3 10 30 -1 L24 -13 L26 -17 L20 -32 L27 -81 L16 -93Z',grad(2,-87,-9,2,color,'#223aab'),INK,3);
    fill('M-25 -65 Q-13 -50 -15 -32 L-18 -19 L-10 -14 L-23 -14 Q-19 -37 -25 -65 M24 -17 L11 -24 L24 -13Z','#1d288a');
    line('M-26 -10 L-17 -5 M14 -17 L24 -14',1.6,'#111d66');
    shape('M-13 -94 Q-12 -77 7 -81 Q15 -81 17 -93 L8 -95 Q6 -84 -8 -92Z',PAPER,INK,1.7);
    shape('M0 -70 L18 -74 L10 -53 L22 -56 L0 -19 L3 -43 L-10 -40Z','#ffcc31','#e49729',1.3);
    line('M2 -67 L13 -70',1.6,'#fff29a');
  }
  function coachTee(color,sw){
    shape('M-15 -95 L-27 -93 L-28 -62 Q-23 -46 -19 -35 Q-17 -20 -33 2 Q-6 12 34 2 L24 -24 L28 -54 L31 -87 L16 -96Z',grad(3,-94,-12,12,'#1edbb3',color),INK,3);
    fill('M-27 -72 Q-15 -51 -14 -33 Q-11 -19 -20 -7 L-9 -8 Q-19 0 -29 1 Q-16 -25 -19 -35Z','#047066');
    line('M-26 3 Q4 9 28 1 M15 -39 L23 -44',2,'#074d4c');
    shape('M-15 -95 Q0 -68 17 -96 L8 -96 Q2 -84 -11 -96Z',PAPER,INK,1.5);
    seg([[-15,-91],[1+sw,-40],[19,-92]],2.6);
    local(1+sw,-40,-sw*.04,1,1,()=>{
      oval(0,0,3,4,'#acb2c4',INK,1.4);
      shape('M-4 3 L5 3 Q14 6 10 13 L5 15 L5 23 L-3 23 L-3 15 Q-10 10 -4 3Z',grad(-7,2,8,18,'white','#a7a7bf'),INK,2);
      box(0,5,5,4,1,INK,null);
      seg([[-1,14],[-1,20]],1.4,PAPER);
    });
  }
  function rexVest(col){
    const d='M-37 -112 Q-17 -110 -11 -117 L13 -118 L25 -110 Q52 -117 59 -91 Q69 -75 50 -58 Q45 -38 36 -27 L31 -2 L-33 -1 L-39 -24 Q-51 -33 -51 -54 Q-80 -104 -37 -112Z';
    shape(d,'#fff9f6',INK,3.3);
    fill('M-58 -78 Q-48 -43 1 -60 Q27 -44 53 -66 L36 -33 L-18 -17Z',SHADOW);
    line('M6 -58 C-2 -76 -1 -92 4 -98 M4 -97 Q2 -107 -22 -106 M6 -97 Q17 -107 30 -105 M6 -59 Q-17 -45 -42 -60 M6 -59 Q38 -42 52 -67 M4 -56 Q8 -48 5 -38',1.9);
    line('M-34 -69 Q-29 -66 -25 -66 M20 -64 Q30 -65 31 -69',1.45,'#b28c9b');
    const top='M-41 -111 Q-29 -119 -23 -111 Q-7 -37 15 -40 Q39 -41 28 -111 Q35 -114 41 -109 Q64 -32 35 -20 L40 -12 L36 -10 L42 2 Q4 13 -40 4 L-36 -10 L-42 -14 L-35 -22 Q-64 -37 -55 -56 C-32 -60 -20 -82 -41 -111Z';
    shape(top,grad(10,-52,-6,14,col,'#c40e29'),INK,3);
    fill('M-53 -53 Q-42 -44 -28 -40 L-12 -22 L-25 -28 L-17 -15 L-30 -9 L-23 -1 L-32 3 L-38 1 L-33 -11 L-39 -14 L-32 -22 Q-49 -34 -53 -53Z','#9e1331');
    line('M-36 -14 Q-29 -10 -21 -10 M35 -16 Q21 -9 5 -7 M22 -28 Q37 -31 43 -40',1.8,'#941032');
    line('M-29 -108 Q-27 -94 -25 -88 M36 -107 Q39 -94 39 -83',2.6,'#ff6053');
  }

  function glove(point,dir,gesture,rex){
    const col=rex?PAPER:INK,shadow=rex?SHADOW:'#392b39';
    local(...point,0,dir,1,()=>{
      if(gesture==='point'){
        shape('M-9 6 Q-13 -2 -7 -10 L4 -12 L29 -15 C37 -17 39 -8 31 -6 L12 -3 Q16 2 10 8 Q8 15 -1 11Z',col,INK,2.4);
        line('M10 7 Q12 -9 4 -7 L-2 -4 M0 11 L1 4',1.8,rex?INK:'#645864');
      }else if(gesture==='open'){
        shape('M-7 9 Q-21 -6 -15 -8 Q-13 -10 -8 -4 L-9 -17 Q-8 -24 -4 -17 L-1 -9 L1 -21 Q4 -26 6 -21 L6 -10 L12 -17 Q16 -19 17 -13 L10 2 Q12 9 3 12Z',col,INK,2.4);
        line('M-8 -4 Q-2 -2 -1 5',1.9,rex?INK:'#513d4b');
      }else{
        shape('M-9 -6 Q-7 -11 0 -10 L8 -9 Q16 -7 13 2 L10 9 Q5 14 -4 10 Q-14 10 -9 -6Z',col,INK,2.3);
        fill('M-8 4 Q-1 10 10 4 Q5 12 -2 9 Q-8 9 -8 4',shadow);
        line('M-5 -4 Q-1 -9 6 -6 Q11 -3 6 0 L1 1 M3 3 L2 8 M8 2 L7 6',1.5,rex?INK:'#5d495c');
      }
    });
  }

  // Rounded overlapping deltoid, biceps and forearm masses with a wrist cuff.
  function muscle(a,b,forearm,side){
    const length=hypot(b[0]-a[0],b[1]-a[1]);
    local(...a,atan2(b[1]-a[1],b[0]-a[0]),max(.4,length/62),side,()=>{
      if(!forearm){
        shape('M-18 -20 C-4 -34 17 -27 25 -21 C43 -34 62 -22 68 -7 C76 14 62 25 41 21 Q13 25 -13 15 Q-27 1 -18 -20Z','#fffaf8',INK,2.9);
        fill('M-10 1 Q14 18 27 10 Q42 21 67 5 Q61 22 36 17 Q9 21 -8 11Z',SHADOW);
        line('M11 -10 Q23 -21 34 -23 M23 12 Q10 11 5 6 M31 -8 L38 -13',1.7,'#4b3643');
      }else{
        shape('M-9 -8 Q2 -28 27 -20 Q43 -15 60 -10 L63 9 C26 15 4 21 -6 12 Q-13 5 -9 -8Z',PAPER,INK,2.8);
        fill('M-7 5 Q14 14 43 3 L52 8 Q7 22 -7 9Z',SHADOW);
        line('M10 1 Q27 -12 39 -11',1.6,'#644b58');
        shape('M40 -14 Q48 -18 57 -13 L59 10 Q52 16 41 14 Q46 0 40 -14Z','#332c35',INK,2.5);
        line('M46 -11 Q50 -1 47 8',1.7,'#655661');
      }
    });
  }

  function arm(name,side,target,knee,gesture,col,front){
    const rex=name==='Rex';
    const shoulder=[side*(rex?54:24),rex?-86:-80];
    const spread=name==='Rex'?56:50;
    const delta=[target[0]-shoulder[0],target[1]-shoulder[1]];
    const d=max(1,hypot(...delta));
    const height=Math.sqrt(max(0,spread**2-(d/2)**2));
    const elbow=knee||[shoulder[0]+delta[0]/2+side*delta[1]*height/d,
                       shoulder[1]+delta[1]/2-side*delta[0]*height/d];
    if(rex){
      muscle(shoulder,elbow,false,side);
      muscle(elbow,target,true,side);
    }else{
      seg([shoulder,elbow,target],8.6);
      const angle=atan2(elbow[1]-shoulder[1],elbow[0]-shoulder[0])-PI/2;
      local(...shoulder,angle,side,1,()=>{
        shape('M-10 -9 Q-2 -18 7 -10 Q15 -5 15 24 Q1 21 -13 25 L-12 -3Z',col,INK,2.7);
        fill('M-11 -3 L-8 -5 L-3 21 L-12 23Z',name==='Bella'?'#037262':'#1f37ac');
        shape('M-13 17 Q3 13 14 17 L15 23 Q4 21 -13 25Z',name==='Bella'?'#0e4649':PAPER,INK,1.8);
      });
    }
    if(front)glove(target,side,gesture,rex);
  }

  // The hips bob relative to the floor. During stance the shoe follows the belt,
  // while in flight its heel rises and the knee takes the shorter arc.
  function character(name,o){
    const rex=name==='Rex',coach=name==='Bella';
    const t=o.t,dir=o.dir||1,scale=o.scale||1;
    const col=o.color||({Rex:RUBY,Milo:'#3159ee',Bella:'#00a58a'})[name];
    const phase=o.phase??t*2.2,cycle=phase*2*PI;
    const drive=o.run||0;
    const heat=o.energy??drive;
    const bounce=(o.crouch||0)+sin(t*4+dir)*2.5*(1-drive)+drive*(3-11*cos(2*cycle+1.24));
    const hip=-154+bounce;
    const tilt=o.lean??0;
    const drift=o.drift||0;
    const headX=o.headX??4;
    const h=rex?-164:-154;
    const near=o.near||-1;
    const pose=o.pose||'idle';
    const arms={};
    const cfg={ex:o.ex||'joy',lookX:o.lookX??.65,lookY:o.lookY??0,t,
      blink:o.blink??(1-ease(abs(((t+(rex?1.83:coach?.7:1.15))%3.17)-1.53)/.095)),
      sweat:o.sweat,energy:heat,talk:o.talk||0,behind:coach};
    const moving=sin(t*5.3)*4;
    for(const j of [-1,1]){
      const side=j<0?'left':'right';
      arms[j]={target:[j*(rex?78:46),rex?21:15+moving],joint:[j*(rex?85:43),-35]};
      if(pose==='hips'||pose==='flex'||(rex&&pose==='point')){
        arms[j]={target:[j*(rex?50:31),-13],joint:[j*(rex?105:63),-46]};
      }
      if(pose==='fold'){
        arms[j]={target:[j*-23,-59],joint:[j*(rex?84:47),j<0?-27:-35]};
      }
      if(pose==='flex'){
        arms[j]={target:[j*102,-152+moving],joint:[j*110,-85+moving/2]};
      }
      if(pose==='point'&&j>0){
        arms[j]={target:[rex?153:108,-88+moving],joint:[rex?105:67,-78],gesture:'point'};
      }
      if(pose==='run'){
        const wave=j*sin(cycle+.2);
        arms[j]={target:[j*(103+wave*25),-73+wave*57],joint:[j*(92-wave*12),-42+wave*22]};
      }
      if(o[side])arms[j]=o[side];
    }
    local(o.x,o.y,0,dir*scale,scale,()=>{
      if(o.shadow!==false){
        oval(0,-1,69+drive*25,9,'#25163038',null);
        oval(0,-3,51,5.2,'#25163033',null);
      }
      for(const side of [1,-1]){
        let foot=[side*(rex?41:30),-16];
        let angle=side*.015;
        if(drive>0){
          const u=(phase+(side<0?.5:0))%1;
          const ground=.37;
          const q=clamp((u-ground)/(1-ground));
          const contact=clamp(u/ground);
          const reach=68;
          const x=u<ground?reach*(1-2*contact):-reach*cos(q*PI)-25*sin(q*PI);
          foot=lerp(foot,[x,-16-62*sin(q*PI)**1.5*(1.17-q)],drive);
          angle=drive*(q>0?1.19*sin(PI*q)-.3*sin(q*PI/2):-.18*(1-contact));
        }
        if(o.feet?.[side])foot=o.feet[side];
        const top=[drift+side*mix(rex?21:15,6,drive),hip+18];
        const dx=foot[0]-top[0],dy=foot[1]-top[1];
        const d=max(.1,hypot(dx,dy));
        const sag=Math.sqrt(max(0,mix(62,67,drive)**2-(d/2)**2));
        const bend=mix(side,1,drive);
        const knee=[top[0]+dx*.5+bend*sag*dy/d,top[1]+dy*.5-bend*sag*dx/d];
        seg([top,knee,foot],rex?10.4:8.2);
        shoe(name,...foot,angle,drive>.1?1:side,col);
      }
      local(drift,hip,tilt,1,1,()=>{
        const headPose=draw=>local(headX,h+(o.nod||0)+sin(t*6)*1.35,(o.angle||0)+sin(t*4.7)*.023,1,1,draw);
        if(coach) headPose(()=>hairBack(name,t,heat));
        const armAt=j=>arm(name,j,arms[j].target,arms[j].joint,arms[j].gesture,col,true);
        if(pose!=='fold' && !rex)armAt(-near);
        shorts(name,col);
        seg([[headX,h+36],[0,-81]],rex?22:10);
        if(rex)rexVest(col);
        else if(coach)coachTee(col,3*sin(5*t)+tilt*22);
        else miloTee(col);
        if(pose==='fold'||rex)armAt(-near);
        armAt(near);
        if(pose==='hips' || pose==='point'||pose==='fold'||o.redrawHands){
          for(const j of [-1,1])glove(arms[j].target,j,arms[j].gesture,rex);
        }
        if(o.prop)o.prop(arms);
        headPose(()=>face(name,cfg));
      });
    });
    // Prop attachment points in stage coordinates.
    function world([x,y]){
      return [o.x+scale*dir*(drift+x*cos(tilt)-y*sin(tilt)),o.y+scale*(hip+x*sin(tilt)+y*cos(tilt))];
    }
    return {left:world(arms[-1].target),right:world(arms[1].target),head:world([headX,h]),world};
  }
  return {character,face,glove};
}
module.exports={rig,pen,INK,PAPER,SHADOW,RUBY,clamp,mix,ease,lerp,ramp};

