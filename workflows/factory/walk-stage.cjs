'use strict';
// Gym Bros Stick • The Walk Back. Positions are measured from the ground.
// Reuse the pilot skeleton, face shapes, cel shading and costume silhouettes.
const {rig,pen,INK,PAPER,RUBY,clamp,mix,ramp,lerp}=require('./gym-cast.cjs');
const {setPieces,GOLD,AQUA,BLUE,NAVY}=require('./walk-sets.cjs');
const {PI,abs,sin,cos,min,max}=Math;
function stage(c,plate){
  const {character,glove}=rig(c);
  const {local,shape,fill,line,oval,box,seg,grad}=pen(c);
  const {text,pop,star,gym,treadmill,pass,button,rack,wheel,bell,scooter,phone,sock,street,route}=setPieces(c,plate);
  const pulse=(t,start,len)=>sin(PI*clamp((t-start)/len));
  function labels(task,t){
    const {scene:s,target,words,groups}=task;
    const reel=target==='facebook_reels',a=s.action;
    const cue=({ring:0,shoes:.05,coach:.61,boast:.18,march:0,blocks:0,storm:.83,question:0,time:1.82,
      wheel:.83,uncover:1.95,machine:.72,bell:0,ride:0,switch:.31,oops:1.07,pickup:1.28,invite:3.72,
      deal:1.13,promise:.8,wrong:2.32})[a];
    const hold=a==='ring'?3.55:a==='march'?2.1:a==='ride'?1.98:a==='wrong'?.65:1.35;
    const v=ramp(t,cue-(cue===0?.2:.04),.16)*(1-ramp(t,cue+hold,.21));
    if(v>.015 && a!=='wrong'){
      const hero=a==='ring';
      const col=hero||['uncover','ride','wrong','storm','time'].includes(a)?GOLD:PAPER;
      const size=hero?43:35;
      c.font=size+'px "Impact"';
      const w=min(453,Math.ceil(c.measureText(s.on_screen_text).width)+47);
      const scale=v+.065*pulse(t,cue,.26);
      local(262,hero?152:143,-.045,scale,scale,()=>{
        box(-w/2+4,-25,w,hero?65:57,8,INK,INK,3);
        box(-w/2,-30,w,hero?65:57,8,col,INK,3.5);
        text(s.on_screen_text,0,hero?2:0,size,INK,w-33);
        if(hero){
          box(-117,-58,234,29,4,NAVY,INK,2);
          text('GYM BROS STICK   /   EP 02',0,-43,19,PAPER,211);
        }
      });
    }
    // Retain the same phrase boundaries as the sidecar SRT.
    const id=words.findLastIndex(word=>word[1]<=t);
    const cueNow=groups.find(([, ,begin,finish])=>t>=begin && t<finish);
    if(id<0||!cueNow)return;
    const [start,after]=cueNow;
    const tokens=words.slice(start,after).map(w=>w[0].replace(/[.]$/,'').toUpperCase());
    let size=reel?43:40;
    const span=row=>row.reduce((n,i)=>n+c.measureText(tokens[i]).width,0)+10*(row.length-1);
    c.font=size+'px "Impact"';
    let rows=[tokens.map((_,i)=>i)];
    if(span(rows[0])>438&&tokens.length>1){
      let best=1,delta=Infinity;
      for(let j=1;j<tokens.length;j++){
        const d=abs(span(rows[0].slice(j))-span(rows[0].slice(0,j)));
        if(d<delta){best=j;delta=d}
      }
      rows=[rows[0].slice(0,best),rows[0].slice(best)];
    }
    while(rows.some(r=>span(r)>435)&&size>18){size--;c.font=size+'px "Impact"'}
    rows.forEach((row,j)=>{
      const y=(reel?764:768)+(j-(rows.length-1)*.5)*(size+3);
      let x=259-span(row)/2;
      for(const i of row){
        const word=tokens[i], width=c.measureText(word).width;
        const active=i===id-start;
        const k=active?1+.061*pulse(t,words[id][1],.183):1;
        local(x+width/2,y,0,k,k,()=>{
          text(word,0,3,size,INK,460,8);
          text(word,0,0,size,active?GOLD:PAPER,460,6);
        });
        x+=width+10;
      }
    });
  }

  // Contact and swing last half a cycle each. At 152 stage units per second
  // the planted shoe cancels the displacement of the pelvis against the floor.
  function gait(time,k,speed=152,phase=0,amp=1){
    const p=time+phase,feet={},cycle=2*PI*p,reach=speed/(4*k);
    for(const j of [-1,1]){
      const q=(p+(j<0?.5:0)+100)%1;
      const swing=clamp(2*q-1);
      const x=q<.5?reach*(1-4*q):-reach*cos(PI*swing);
      const y=-16-24*sin(PI*swing)**1.55;
      feet[j]=lerp([j*30,-16],[x,y],amp);
    }
    const swing=cos(cycle)*amp;
    return {phase:p,feet,run:.116*amp,crouch:amp*(5+4*cos(2*cycle)),lean:.058,
      nod:1.8*sin(2*cycle),energy:.33,angle:-.06+.027*sin(cycle),
      right:{target:[60-35*swing,-11-19*abs(swing)],joint:[66-18*swing,-48]},
      left:{target:[-51+41*swing,-13-20*abs(swing)],joint:[-64+24*swing,-43]}};
  }

  function draw(task,i){
    const {scene:s,fps,cast,motion,target}=task;
    const t=i/fps,a=s.action,reel=target==='facebook_reels',short=target==='youtube_shorts';
    const q=(from,dur)=>ramp(t,from,dur),hit=(from,dur)=>pulse(t,from,dur);
    const time=t+s.id*1.27;
    const ringTime=reel?1.92:.16;
    const act=(name,x,y,scale,dir,opts={})=>{
      const mouth=s.speaker===name?motion[i]:0;
      return character(name,{x,y,dir,scale,t:time,talk:mouth,nod:-mouth*4,
        color:cast[name].color,lookX:.78+.08*sin(4*t),lookY:name==='Rex'?.35:-.32,
        angle:-.025+.04*sin(t*3.72),...opts});
    };
    const rex=(x,y,k,o)=>act('Rex',x,y,k,1,o);
    const milo=(x,y,k,o)=>act('Milo',x,y,k,-1,o);
    const bella=(x,y,k,o)=>act('Bella',x,y,k,-1,{pose:'fold',ex:'dry',...o});
    let lens=[270,450,1];
    switch(a){
      case 'ring':
        lens=short&&t<.16?[164,442,1.43]:reel&&t<1.7?[266,452,1.02]:
             t>=ringTime&&t<ringTime+.65?[118,593,2.72]:
             t<2.63?[271,455,1.022]:t<3.63?[376,390,1.64+.04*t]:[267,457,1.03];break;
      case 'shoes':lens=t<1.04?[135,618,2.65]:[166,351,1.65+.055*t];break;
      case 'coach':lens=t<1.08?[257,456,1]:t<2.7?[362,410,1.58+.06*t]:[262,448,1.02];break;
      case 'boast':lens=t<1.45?[166,367,1.57+.058*t]:[262,447,1.02];break;
      case 'march':lens=t<1.6?[241,470,1.17]:[270,461,1];break;
      case 'storm':lens=t<1.1?[265,470,1.05]:t<2.83?[286,393,1.38]:[261,456,1];break;
      case 'question':lens=t<1.63?[368,380,1.64+.045*t]:[270,452,1.014];break;
      case 'time':lens=t<1.97?[159,358,1.61+.095*t]:[270,455,1.035];break;
      case 'wheel':lens=t<.95?[294,462,1.08]:t<2.59?[112,606,2.85]:[270,452,1.01];break;
      case 'uncover':lens=t<.67?[157,394,1.62]:t<1.93?[156+63*q(.7,1.1),548,1.56]:[268,464,1.025];break;
      case 'machine':lens=t<1.73?[182,380,1.41]:[254,472,1.10+.012*t];break;
      case 'bell':lens=t<1.03?[340,434,1.47]:[254,492,2.32+.04*t];break;
      case 'ride':lens=t<1.69?[267,469,1.02]:t<2.65?[293,587,1.84]:[269,468,1.04];break;
      case 'switch':lens=t<1.42?[265,451,1.04]:[163,512,1.45];break;
      case 'oops':lens=[186,354,1.84+.093*t];break;
      case 'pickup':lens=t<1.29?[213,442,1.39]:[269,456,1.04+.015*t];break;
      case 'invite':lens=t<1.95?[258,460,1.025]:t<3.72?[177,375,1.54+.045*t]:[270,455,1.085];break;
      case 'deal':lens=t<1.85?[387,387,1.7+.07*t]:[264,430,1.12];break;
      case 'promise':lens=t<.73?[267,434,1.14]:t<1.41?[265,481,2.05]:[270,463,1.006];break;
      case 'wrong':lens=t<.82?[314,480,1.15]:t<1.44?[264,461,1.01]:t<2.94?[166,476,1.21]:[270,452,1];break;
    }
    const [cx,cy,z]=lens;
    const kick=hit(ringTime,.46);
    const shake=a==='uncover'?hit(1.9,.28)*5:a==='promise'?hit(.88,.2)*4:0;
    c.save();c.translate(270+shake*sin(51*t),450+shake*cos(41*t));c.scale(z,z);c.translate(-cx,-cy);
    if(s.background!=='street' && a!=='blocks')gym(s.background,cx);
    if(s.background==='cardio')treadmill();

    if(['ring','shoes','question','time','wheel'].includes(a)){
      const click=a==='ring'?kick:a==='time'?hit(2.04,.46):0;
      const hide=a==='shoes'?q(.37,.32):a==='ring'?0:1;
      const reveal=a==='wheel'?q(.92,1.02):0;
      const surprise=a==='ring'?q(ringTime,.18):a==='time'?q(2.01,.17):a==='wheel'?q(1.4,.27):a==='question'?q(.71,.24):1;
      const xpos=158+(a==='wheel'?23*q(.17,.65):0);
      // The rack masks the scooter until Bella pulls it away. The wheel remains
      // visible between the lower rail and Rex's retreating heel.
      wheel(21+reveal*86,648+18*reveal,.94,reveal*4.35);
      rack(-23,673,1.01);
      const heel=[-43-20*hide-17*click+43*q(.12,.68)*(a==='wheel'),-16-48*click-9*hit(.4,.37)*(a==='shoes')];
      rex(xpos,692,1.11,{ex:a==='shoes'?(t<1.32?'guilt':'grin'):surprise>.4?(a==='time'||a==='wheel'?'panic':'worried'):'smug',
        pose:a==='time'?'hips':a==='question'?'fold':'idle',feet:{'-1':heel},
        lean:-.047*surprise+.085*click,angle:.13*surprise-.12*click,crouch:7*click+3*surprise,
        lookX:mix(.65,-.91,surprise*(a==='shoes'?1-q(.92,.24):1)),lookY:.29+.59*surprise,
        sweat:(a==='time'||a==='wheel')&&surprise>.6,near:1,
        right:a==='shoes'?{joint:[89,-38],target:[94,-49-38*q(1.12,.32)],gesture:'open'}:null});
      const inspect=a==='wheel'?q(.08,.63)*(1-q(2.43,.37)):0;
      if(a==='wheel'||(a==='ring'&&reel)){
        milo(375+18*inspect,689,1.02,{ex:inspect>.4?'doubt':surprise>.55?'shock':'grin',
          near:1,lean:.28*inspect,lookY:inspect>.1?.93:surprise>.42?.91:-.6,
          lookX:.98,crouch:58*inspect,angle:.11*inspect,
          right:inspect>.04?{target:[97,-13+23*inspect],joint:[58,-51],gesture:'point'}:null});
      }else{
        bella(365,681,1.06,{ex:a==='question'?'dry':surprise>.5?'doubt':'dry',
          angle:-.04+surprise*.145,lean:surprise*.055,lookY:mix(-.38,.85,surprise*(a==='ring'?1-q(1.76,.23):1))});
      }
      if(click>.01){
        const x=xpos-91;
        pop(x,590,-1.98,click*.77);
        pop(x+45,590,-.95,click*.66);
      }
      if((a==='ring'&&t>=ringTime&&t<ringTime+.65)||(a==='time'&&t>=2.04&&t<2.78)){
        const u=a==='ring'?t-ringTime:t-2.04;
        local(xpos-34,536-21*u,-.21,1,1,()=>text('DING!',0,0,31+6*sin(u*6),GOLD,119,4));
      }
      if(a==='wheel')pop(96,639,-1.37,.58*hit(1.6,.87),AQUA);
    }
    if(a==='coach'){
      const up=q(.72,.51)*(1-q(2.58,.34));
      rex(133,688,1.04,{ex:t<3.19?'smug':'shock',pose:t<3.19?'flex':'hips',crouch:12*hit(3.07,.4),lookY:.48});
      const m=milo(390,698,1.02,{ex:t<.95?'worried':t<2.9?'grin':'focus',near:1,
        lookY:t<1.1?-.73:t<2.4?.45:-.52,lean:.07*up,
        right:{joint:[54,-34],target:[59+up*8,6-up*78]}});
      pass(m.right[0]-19,m.right[1]-13,.94+.12*hit(1.47,.28),-.11*up+.04*sin(t*6));
      pop(289,415,-2.22,hit(1.42,.53)*.75);
      star(330,420,hit(3.14,.6));
    }
    if(a==='boast'){
      const point=q(1.1,.35);
      rex(144,690,1.055,{ex:t<1.25?'grin':t<2.4?'smug':'guilt',pose:'hips',near:1,
        right:{joint:[86,-58],target:[54+61*point,-22-53*point],gesture:point>.52?'point':'fist'},
        angle:-.095+.19*point,crouch:9*hit(.37,.32),lookY:.25});
      milo(411,698,.96,{pose:'fold',ex:t<1.61?'doubt':'worried',lookY:-.45,angle:.09*q(1.8,.23)});
      pop(263,428,-.48,hit(.48,.49));
    }
    if(a==='march'||a==='storm'){
      const storm=a==='storm',angle=storm?-.197*q(.08,.61):0;
      local(262,706,angle,1,1,()=>{
        c.translate(-262,-706);
        const travel=t*152;
        street(travel,a,t);
        const stride=gait(t,1.105);
        const brace=storm?q(.94,.64):0;
        const r=rex(234+12*sin(t*2.5),706,1.105,{...stride,
          ex:storm?t<1.34?'focus':t<3.56?'strain':'shock':t<2?'smug':'grin',
          near:1,lookY:storm?.01:-.55,lookX:.95,energy:storm?1:.42,
          sweat:storm&&t>1.43,lean:.062+brace*.174,
          right:{target:[109-26*brace,-105-43*sin(PI*clamp((t-.47)/2.22))+12*brace],joint:[112,-67]}});
        button(r.right[0]+4,r.right[1]-23,1.32,-.12+.08*sin(t*6));
        star(r.right[0]+27,r.right[1]-34,hit(.9,.55),t);
        if(storm){
          for(let j=0;j<20;j++){
            const u=(t*.89+j*.134)%1, xx=689-914*u,yy=228+(j*89)%460+13*sin(6*u+j);
            local(xx,yy,-.08,1,1,()=>{
              if(j%4)fill('M0 0 L102 -2 L43 1 L0 2Z','#ffffefd8');
              else local(0,0,14*u,1,1,()=>shape('M-11 1 Q-2 -16 13 -5 Q11 10 -11 1','#dba235','#784426',1.6));
            });
          }
          const f=clamp((t-2.98)/1.28);
          if(f>0&&f<1){
            const sx=208-94*sin(PI*min(.5,f))-225*clamp((f-.64)/.36)**2,sy=678-359*sin(PI*f*.69);
            sock(sx,sy,1.13+f*.63,-.45+f*8);
            pop(sx+14,sy-41,-.62,hit(3.48,.46)*.61);
          }
        }else{
          star(351,286,hit(3.77,.73),.7*t);
        }
      });
    }
    if(a==='blocks'){
      route(t);
      milo(404,880,.97,{pose:'fold',angle:.13,lookY:-.83,ex:t<.91?'dry':'doubt'});
    }

    if(a==='uncover'){
      const reveal=q(.65,1.29),sx=-26+252*reveal;
      const bx=139+252*reveal;
      // Bella moves backward as she pulls. Both hands and the stem move
      // through the same curve. The handle is hidden by the rack until it rolls out.
      if(t>=1.93)rex(122-25*reveal,671,.95,{pose:'hips',ex:reveal>.47?'panic':'worried',lookX:-.74+1.72*reveal,
        lookY:.8,lean:-.134*reveal,angle:.12*reveal,sweat:reveal>.76});
      const gy=698-204*.98,gx=sx+53*.98;
      const xx=bx+4,yy=681,k=1.04;
      const hip=-154+sin(time*4-1)*2.5;
      const steps=sin(PI*4*reveal);
      const hand=[(xx-gx)/k,(gy-yy)/k-hip];
      bella(xx,yy,k,{pose:'idle',ex:t<1.8?'focus':'dry',lookX:.84,lookY:t<2?.78:-.18,near:1,
        feet:{'1':[30+22*steps,-16-16*max(0,steps)],'-1':[-30-22*steps,-16+16*min(0,steps)]},
        right:{joint:[68,-32],target:hand},angle:.134*(1-reveal)});
      scooter(sx,698,.98,1,reveal*257);
      rack(-31,710,1.09);
      local(gx,gy,0,-k,k,()=>glove([0,0],1,'fist',false));
      pop(321,468,-.67,hit(1.87,.66));
      star(284,464,hit(2.1,.65),t);
    }
    if(a==='machine'||a==='switch'||a==='oops'){
      const show=a==='machine',lost=a==='oops',blink=q(.67,.37);
      rex(lost?185:137,684,1.052,{
        ex:show?t<.42?'worried':t<1.41?'smug':'grin':lost?'guilt':t<1.1?'smug':'worried',
        near:1,pose:show?'hips':'idle',angle:lost?.19*blink:show?-.11*blink:.15*blink,
        lookY:show?.24+.56*blink:lost?.71:.15+.76*blink,lookX:show?.91:lost?-.24:.87*cos(t*5*blink),
        crouch:lost?16*blink:show?0:7*blink,lean:lost?.087*blink:0,
        right:show?{target:[77+blink*25,-17-54*blink],joint:[88,-26],gesture:'open'}:null});
      if(show)bella(397,675,1.016,{ex:'dry',lookY:t<1.87?-.28:.74});
      if(a==='switch')milo(388,690,1.02,{ex:'focus',near:1,lookY:.69,lean:.135,
        right:{target:[93,-20+16*sin(t*7)],joint:[54,-38],gesture:'point'}});
      scooter(lost?265:215,707,.98,1);
      if(show){
        star(294,471,hit(2.45,.56),t*2);star(225,663,.7*hit(2.68,.57),t);
      }
    }
    if(a==='bell'){
      const tap=hit(1.05,.29);
      const bx=176,by=701,k=1;
      const px=bx+83-23,py=by-218-4+tap*3;
      const b=bella(374,678,1.05,{pose:'idle',ex:'dry',lookX:.88,lookY:.74,near:1,
        right:{joint:[62,-21],target:[(374-px)/1.05-33,(py-678)/1.05+154-sin(time*4-1)*2.5-16*(1-tap)],gesture:'point'}});
      scooter(bx,by,k,1,0,.21*sin(48*t)*hit(1.17,.58));
      local(...b.right,0,-1.05,1.05,()=>glove([0,0],1,'point',false));
      pop(252,462,-1.83,hit(1.18,.53)*.76);
      if(t>1.18)local(257,415-28*q(1.19,.55),-.16,1,1,()=>text('DING!',0,0,26,GOLD,94,3));
    }
    if(a==='ride'){
      const k=1.08,x=273,y=710;
      const roll=t*247+18*q(.24,.48)+18*q(1.24,.48);
      street(-roll,'ride',t);
      const phase=t%1;
      const push=clamp((phase-.3)/.38);
      const glide=q(1.82,.46);
      const back=phase<.3?mix(-43,21,ramp(phase,0,.3)):phase<.68?21-92*push:mix(-71,-43,ramp(phase,.68,.32));
      const lift=phase<.3?43*(1-ramp(phase,0,.3)):phase<.68?0:43*ramp(phase,.68,.32);
      const l=lerp([back,20-lift],[-94,-13+8*sin(t*4)],glide);
      const crouch=6+11*sin(PI*push)-5*glide;
      const hip=-154+sin(time*4-1)*2.5+crouch;
      const tilt=.088+.058*sin(PI*push)-.075*glide;
      // Convert the two grip contacts back into the leaning torso's coordinates.
      const hand=(u,v)=>[u*cos(tilt)+v*sin(tilt),-u*sin(tilt)+v*cos(tilt)];
      scooter(x,y,k,-1,roll,hit(4.05,.45)*.21*sin(42*t));
      const r=act('Rex',x,y-36*k,k,-1,{pose:'idle',near:1,shadow:false,ex:t<1.9?'focus':t<3.46?'smug':'grin',
        lean:tilt,energy:.67,crouch,angle:-.11*glide,lookX:.86,lookY:t<1.04?.12:t<2.34?.65:-.21,
        feet:{'1':[9,-16],'-1':l},left:{joint:[-39,-33],target:hand(44,-168-hip)},
        right:{joint:[101,-54],target:hand(64,-168-hip)}});
      for(const at of [.33,1.33]){
        const f=clamp((t-at)/.43);
        if(f>0&&f<1)for(let j=0;j<4;j++)
          oval(272+f*(92+21*j),704-sin(PI*f)*(15+j*7),sin(f*PI)*(5+j),sin(f*PI)*(4+j),'#fff5cecf',null);
      }
      if(t>2.33&&t<3.91){
        const u=hit(2.35,1.4);
        local(270,560+4*sin(7*t),-.038,min(1,u*4),min(1,u*4),()=>{
          shape('M-13 -2 L13 -2 L13 16 L27 16 L0 46 L-27 16 L-13 16Z',GOLD,INK,3);
        });
      }
      if(t>4.05)pop(182,456,-2.22,hit(4.07,.52)*.82);
    }
    if(a==='pickup'){
      const up=q(.13,.46);
      const b=bella(377,687,1.09,{ex:t<.52?'doubt':t<1.28?'joy':'dry',pose:'idle',
        near:1,lookY:t<1.62?.78:.011,lean:.064,angle:.15*(1-up),
        right:{joint:[58,-17],target:[99,-9-47*up]}});
      phone(b.right[0]-37,b.right[1]-14,.84,-.18+.1*up);
      local(...b.right,0,-1,1,()=>glove([0,0],1,'fist',false));
      pop(154,363,-2.5,.68*hit(.04,.56),AQUA);
    }
    if(a==='invite'){
      const ask=q(1.88,.61),agree=q(3.83,.53);
      const park=q(.08,1.14);
      const sx=155-141*park;
      const rx=202-52*park;
      const hip=-154+sin(time*4+1)*2.5;
      const hand=lerp([(sx+59-rx)/1.07,(690-204-691)/1.07-hip],[-74,6],q(1.3,.34));
      rex(rx,691,1.07,{ex:t<1.74?'guilt':t<4.68?'worried':'joy',
        lookY:mix(.8,.25,ask),lookX:mix(-.77,.94,q(.58,.31)),
        left:{target:hand,joint:[-80,-43]},right:{joint:[89,-31],target:[75+32*ask,5-64*ask],gesture:ask>.52?'open':'fist'},
        angle:.126*(1-agree),near:1});
      scooter(sx,690,1,1,-141*park);
      if(t<1.34)local(sx+59,486,0,1,1,()=>glove([0,0],1,'fist',true));
      milo(374,689,1.025,{ex:t<3.8?'worried':t<4.43?'shock':'grin',pose:'idle',lookY:-.48,
        crouch:10*hit(3.88,.38),angle:-.07+.21*agree,lean:.046*agree});
      pop(338,294,-2.26,hit(3.88,.63)*.68,AQUA);
    }
    if(a==='deal'||a==='promise'){
      const offer=a==='deal'?q(1.38,.65):1-q(1.15,.47);
      const reply=a==='deal'?.25*q(1.95,.64):.25+.75*q(.29,.61)-q(1.11,.43);
      const leave=a==='promise'?q(1.47,.3):0;
      const dx=152*max(0,t-1.57)*leave;
      scooter(14,690,1,1);
      const R=1.07,M=1.025;
      if(leave>.5){
        rex(151+dx,691,R,{...gait(t-1.57,R),ex:'grin',lookY:0});
        act('Milo',370+dx,688,M,1,{...gait(t-1.57,M,152,.49),ex:'joy',lookX:.65,lookY:-.083});
      }else{
        // The fist centres are exactly 22 units apart at the point of impact.
        const arm=(x,y,dir,sz,gx,k,rest)=>{
          const hy=-154+sin(time*4+dir)*2.5;
          return {target:lerp(rest,[(gx-x)/(dir*sz),(477-y)/sz-hy],k),joint:lerp([54,-34],[75,-37],k)};
        };
        rex(151,691,R,{ex:reply>.3?'grin':'joy',lookY:.23,near:1,angle:.09*sin(t*8),
          right:arm(151,691,1,R,254,reply,[76,10])});
        milo(370,688,M,{ex:t<.75&&a==='deal'?'joy':'grin',near:1,lookY:-.46,angle:offer*.095,
          right:arm(370,688,-1,M,276,offer,[47,5])});
        if(a==='promise'){
          for(let z=0;z<2;z++)pop(265,477,PI*(z+.5),hit(.86,.41)*.75);
        }
      }
    }
    if(a==='wrong'){
      const stop=q(.69,.4),turn=q(3.03,.39),walk=max(0,t-3.37);
      const tracking=t>=3.37,dx=min(.83,t)*109;
      street(tracking?-walk*152:min(t,.83)*43,tracking?'leaving':a,t);
      const point=q(1.32,.51);
      if(!tracking && t>=.82)act('Bella',98,653,.842,-1,{pose:'idle',ex:t<.53?'focus':t<3.11?'dry':'joy',lookX:-.89,lookY:.1,
        angle:.03+.09*point,right:{joint:[65,-49],target:[44+29*point,-2-84*point],gesture:point>.4?'point':'fist'}});
      for(const [name,base,k,phase,ground] of [['Rex',162,.942,0,704],['Milo',332,.891,.5,696]]){
        const dir=turn>.5?-1:1;
        const progress=t<3?1-stop:turn;
        const p=t<3?t:walk;
        const o=progress>.04?gait(p,tracking?k*1.12:k,tracking?165:152,phase,progress):{};
        const x=tracking?(name==='Rex'?163:388)-walk*13:base+dx+38*(1-stop);
        act(name,x,ground,tracking?k*1.12:k,dir,{...o,ex:t<.8?'joy':t<1.8?'shock':t<3.37?'guilt':'grin',
          lookX:dir===1?.83-1.67*stop:.79,lookY:-.1,lean:(o.lean||0)-.13*hit(.8,.48),
          crouch:(o.crouch||0)+14*hit(.76,.44)+18*hit(3,.41)});
      }
      if(t>.85&&t<1.47)pop(343,608,-1.92,.71*hit(.85,.59));
    }
    c.restore();
    if(a==='boast'&&t>3.39){c.fillStyle='rgba(255,247,216,'+q(3.39,.3)+')';c.fillRect(0,0,540,960)}
    if(a==='march'&&t<.23){c.fillStyle='rgba(255,247,216,'+(1-q(0,.23))+')';c.fillRect(0,0,540,960)}
    labels(task,t);
    if(a==='wrong'&&t>2.26&&t<3.16){
      const k=q(2.26,.15)*(1-q(3.03,.13));
      if(k>0)local(256,163,-.037,k,k,()=>{
        shape('M-185 0 L-114 -56 L-114 -33 H182 V33 H-114 V56Z',GOLD,INK,4);
        text(s.on_screen_text,30,0,37,INK,267);
      });
    }
    if(a==='wrong'&&t>=s.outro.start){
      const enter=q(s.outro.start,.195),k=enter+.044*hit(s.outro.start+.14,.21);
      if(k>0)local(261,185,-.029,k,k,()=>{
        box(-207,-27,425,87,10,INK,INK,4);
        box(-212,-34,425,87,10,GOLD,INK,4);
        box(-144,-71,288,44,6,NAVY,INK,3.8);
        text(s.outro.brand,0,-49,29,PAPER,259);
        text(s.outro.headline,0,9,57,INK,393);
        star(-199,-32,.92*hit(3.42,.52),t*2);
        star(201,47,.98*hit(3.72,.63),-t*2);
      });
    }
  }
  return draw;
}
module.exports={stage};

