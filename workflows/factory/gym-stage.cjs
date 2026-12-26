'use strict';
// Hand-blocked sets and actions for the Gym Bros Stick pilot.
// All measurements are in master portrait (540 × 960) space.
const {rig,pen,INK,PAPER,SHADOW,RUBY,clamp,mix,ease,lerp,ramp}=require('./gym-cast.cjs');
const {sin,cos,PI,abs,min,max}=Math;
const GOLD='#ffd733', AQUA='#31ebc8', NAVY='#24243d';

function stage(ctx,plate){
  const {local,shape,fill,line,oval,box,clip,seg,grad,c}=pen(ctx);
  const {character,glove}=rig(ctx);
  function text(s,x,y,size,fillColor=PAPER,stroke=0,maxWidth=470,font='Impact'){
    c.font=size+'px "'+font+'"';c.textAlign='center';c.textBaseline='middle';
    if(stroke){
      c.strokeStyle=INK;c.lineWidth=stroke;
      c.strokeText(s,x,y,maxWidth);
    }
    c.fillStyle=fillColor;c.fillText(s,x,y,maxWidth);
  }
  function burst(x,y,a=0,size=1,count=3){
    if(size<.005)return;
    local(x,y,a,size,size,()=>{
      for(let i=0;i<count;i++){
        local(0,0,(i-(count-1)/2)*.51,1,1,()=>{
          shape('M11 -2 L37 -7 L37 5 L11 1Z',GOLD,INK,2.3);
        });
      }
    });
  }
  function speedLines(x,y,phase,count,k){
    if(k<.02)return;
    for(let j=0;j<count;j++){
      const q=(phase*4+j*.37)%1;
      const u=x+q*120,dy=y+j*21+5*sin(j*8);
      local(u,dy,-.06,1,1,()=>{
        fill('M0 0 L90 -1 L22 2Z',j%2?'#fffef7cc':'#42244290');
      });
    }
  }
  function headline(label,progress){
    if(progress<.025)return;
    c.font='36px "Impact"';
    const w=min(458,c.measureText(label).width+53);
    local(270,123+(1-progress)*-23,-.045,progress,progress,()=>{
      box(-w/2+3,-23,w,51,7,INK,INK,3.5);
      box(-w/2,-27,w,51,7,GOLD,INK,3.5);
      text(label,0,-1,36,INK,0,w-27);
    });
  }
  function caption(payload,rel){
    if(!payload?.length)return;
    const {words,index,group}=rel;
    const facebook=rel.target==='facebook_reels';
    const tokens=payload.map(w=>w.replace(/[\.\,]$/,'').toUpperCase());
    let size=facebook?43:40;
    // Prevent a long line from shrinking to unreadable type on a phone.
    const lengths=()=>tokens.map(s=>c.measureText(s).width);
    c.font=size+'px "Impact"';
    let widths=lengths();
    let rows=[tokens.map((_,i)=>i)];
    const span=row=>row.reduce((a,i)=>a+widths[i],0)+max(0,row.length-1)*10;
    if(span(rows[0])>450 && tokens.length>1){
      let best=1,diff=1e9;
      for(let i=1;i<tokens.length;i++){
        const d=abs(span(rows[0].slice(i))-span(rows[0].slice(0,i)));
        if(d<diff){diff=d;best=i}
      }
      rows=[rows[0].slice(0,best),rows[0].slice(best)];
    }
    while(rows.some(r=>span(r)>448)&&size>18){
      size--;c.font=size+'px "Impact"';widths=lengths();
    }
    rows.forEach((row,j)=>{
      const y=(facebook?781:792)+(j-(rows.length-1)*.5)*(size+4);
      let x=264-span(row)/2;
      for(const i of row){
        let active=(index===i+group);
        const k=active?1+.065*max(0,1-(rel.t-words[index][1])/.14):1;
        local(x+widths[i]*.5,y,0,k,k,()=>{
          text(tokens[i],0,3,size,INK,8);
          text(tokens[i],0,0,size,active?GOLD:PAPER,6);
        });
        x+=widths[i]+10;
      }
    });
  }
  function reception(){
    local(431,607,0,1,1,()=>{
      oval(0,47,164,17,'#1c17343a',null);
      box(-116,-108,290,154,5,grad(0,-108,0,40,'#b26039','#e49451'),INK,3);
      for(let i=-106;i<174;i+=17)seg([[i,-90],[i,40]],3,'#934429');
      box(-116,36,296,11,3,'#403347',INK,3);
      box(-132,-125,320,23,5,'#613825',INK,3);
      box(-132,-127,320,13,4,'#efa55a',INK,2.4);
      local(41,-138,0,1,1,()=>{
        box(-19,-4,38,13,4,'#373247',INK,2);
        shape('M-16 -3 Q-16 -21 0 -20 Q15 -20 17 -3 Z',GOLD);
        oval(0,-23,4,3,GOLD,INK,1.4);
        line('M-10 -12 L-8 -14',3,'white');
      });
    });
  }
  function trialPass(x,y,a,size,approved=false){
    local(x,y,a,size,size,()=>{
      box(-44,-28,88,56,6,'#fffdf7',INK,2.7);
      box(-38,-22,76,11,2,approved?'#06b899':'#3963e5',null);
      text(approved?'PASSED':'TRIAL',0,3,22,approved?'#006755':NAVY,0,65);
      for(let i=-30;i<31;i+=4)seg([[i,16],[i,21]],i%3?1:2.5,INK);
      if(approved){
        local(35,-11,-.14,1,1,()=>{
          oval(0,0,14,14,AQUA,INK,2);
          seg([[-7,0],[-2,5],[7,-6]],3);
        });
      }
    });
  }
  function ruleBoard(x,y,k){
    if(k<.01)return;
    local(x,y,-.04,k,k,()=>{
      box(-89,-49,178,98,5,'#fff8dd',INK,4);
      box(-81,-42,162,83,1,null,'#d74a26',2.7);
      text('BREAK IT',0,-18,27,INK,0,150);
      text('BANNED!',0,16,35,'#ce2334',0,144);
    });
  }
  function ring(x,y,a){
    local(x,y,a,1,1,()=>{
      const d='M-4 -11 C-13 -12 -13 12 1 12 C13 12 14 -10 1 -11 L1 -4';
      line(d,5,INK);line(d,2.3,'#d6e1ea');
      oval(0,-5,2.2,2.2,GOLD,INK,1);
    });
  }
  function rod(x,y,a,k,u){
    local(x,y,a,k,k,()=>{
      box(-116,-4,232,8,3,grad(0,-4,0,4,'white','#8192af'),INK,1.8);
      for(const side of [-1,1]){
        box(side*115-4,-6,8,12,3,'#737791',INK,1.8);
      }
      const q=clamp((u-.75)/.25);
      if(u<1)ring(-87-u*38,5+q*q*46,-a+.36*sin(13*u));
      ring(-63-u*24,6,-a-.22*sin(u*18));
    });
  }
  function button(x,y,a=0,k=1){
    local(x,y,a,k,k,()=>{
      box(-14,-12,28,24,5,'#77182e',INK,2.4);
      box(-14,-15,28,22,5,'#ff3531',INK,2.4);
      box(-6,-9,12,11,1,PAPER,null);
    });
  }
  function treadmill(distance,level,broken,hasClip){
    oval(343,713,189,17,'#100c253d',null);
    box(187,676,28,36,5,NAVY,INK,3);
    box(453,678,34,34,6,NAVY,INK,3);
    box(169,652,341,49,23,'#34334a',INK,4);
    box(184,679,309,9,4,'#676477',null);
    box(177,642,321,28,10,'#272535',INK,3);
    clip('M183 644 H491 V663 H183Z',()=>{
      for(let i=0;i<9;i++){
        const x=139+(distance%43+43)%43 +43*i;
        seg([[x,643],[x+4,665]],4,'#78788a');
      }
    });
    box(168,665,342,9,3,'#574c68',INK,2);
    oval(488,682,10,10,'#a39caf',INK,2.5);oval(488,682,4,4,NAVY,null);
    shape('M172 693 Q142 692 145 657 L154 635 Q162 626 183 629 L220 634 Q248 641 244 674 L233 693Z',grad(0,624,0,699,'#524a61','#252137'),INK,3.8);
    for(let x=0;x<4;x++)seg([[163+x*9,657],[160+x*9,669]],4,INK);
    seg([[165,681],[225,681]],3,'#dd4e3e');
    // Console and rail.
    const leg=[[193,632],[165,483],[176,447]];
    seg(leg,24,INK);seg(leg,17,'#565668');seg([[191,623],[165,480]],3,'#b2b8c9');
    seg([[175,458],[183,486],[256,486]],16,INK);
    seg([[174,458],[183,486],[255,486]],9,'#363746');
    box(139,414,96,52,10,'#393848',INK,3.3);
    box(147,421,62,31,4,'#0e1120',INK,2);
    text(level?'MAX':'OFF',178,437,22,level?'#ff664a':'#3beaae',0,54);
    box(211,428,17,17,4,broken?INK:GOLD,INK,2);
    if(!broken)button(221,437,0,.74);
    if(hasClip){
      seg([[162,462],[151,490],[157,504]],3.4,RUBY);
      oval(157,504,7,8,GOLD,INK,2);
    }
  }
  function clipboard(x,y){
    local(x,y,.15,1,1,()=>{
      box(-36,-46,72,92,4,'#80523b',INK,3);
      box(-30,-40,60,80,2,PAPER,INK,1.5);
      box(-15,-47,30,10,3,'#8e9aaa',INK,2);
      for(let y=-20;y<=20;y+=10)seg([[-18,y],[18,y]],2,'#9fa7ba');
    });
  }


  // Cut to expressions on the words that turn the scene, keeping the principal
  // speaker above the caption safe area and sight lines facing inwards.
  function lens(action,t,reel){
    const move=(x,y,z,growth=.01)=>[x,y,z+t*growth];
    switch(action){
      case 'alarm':return reel?move(270,450,1):t<1.4?move(323,335,1.45,.042):move(299,454,1.05);
      case 'pass':return t<1.6?move(266,452,1):t<3.95?move(159,407,1.74):move(266,460,1.014,.003);
      case 'rule':return t<1.5?move(270,454,1):t<3.55?move(270,454,1.01):move(311,368,1.52,.004);
      case 'flex':return t<2.4?move(264,456,1):t<4.5?move(362,372,1.52):move(352,366,1.53);
      case 'lift':return t<1.55?move(270,458,1):t<3.25?move(158,430,1.76):t<5.15?move(158,425,1.84):move(266,466,1,.001);
      case 'warn':return t<2.4?move(270,452,1):t<4.04?move(346,409,1.63):move(148,414,1.71);
      case 'button':return t<2.85?move(270,447,1):t<5.3?move(310,426,1.5):move(278,441,1);
      case 'fast':return t<1.15?move(268,446,1):t<3.47?move(133,430,1.93):move(333,462,1.27);
      case 'break':return t<1.68?move(324,400,1.21):t<3.8?move(269,396,1.41):t>5.11?move(327,452,1.01):move(309,349,1.71,.03);
      case 'help':return t<1.42?move(349,345,1.64):t<3.79?move(270,452,1):move(249,428,1.12);
      case 'pull':return t<1.6?move(135,443,1.82):t<3.39?move(270,449,1):t<5.6?move(136,432,1.77,.04):move(270,452,1);
      case 'admit':return t<2.6?move(335,397,1.36):t<4.4?move(185,391,1.52):move(270,467,1.01);
      case 'stamp':return t<2.41?move(263,455,1):t<4.8?move(274,451,1):move(189,453,1.53);
      case 'tag':return t<1.96?move(149,416,1.79):t<4.2?move(270,454,1.02):t<5.37?move(150,412,1.74):move(289,448,1);
      default:return [270,450,1];
    }
  }

  function draw(job,step){
    const {scene:s,target,fps,cast,words,groupSize,end,motion}=job;
    const t=step/fps,action=s.action,reel=target==='facebook_reels';
    const alpha=(a,len)=>ramp(t,a,len),pop=(a,len)=>sin(PI*clamp((t-a)/len));
    const [cx,cy,z]=lens(action,t,reel);
    const two=s.characters.includes('Milo');
    const shake=action==='break'?pop(2.1,.44)*9:action==='pull'?pop(5.77,.54)*6:action==='lift'?pop(5.72,.36)*8:0;
    c.save();c.translate(270+shake*sin(48*t),450+shake*cos(32*t));c.scale(z,z);c.translate(-cx,-cy);
    const offset={desk:-423,floor:-12,cardio:-243}[s.background];
    const px=clamp(offset-(cx-270)*.14,-460,0);
    c.drawImage(plate,px,-21,1000,1000);
    if(s.background==='desk')reception();
    const act=(name,x,y,scale,dir,opt={})=>{
      const active=s.speaker===name;
      const talk=active?motion[step]:0;
      const nod=active?-talk*4:0;
      return character(name,{
        x,y,dir,scale,t,talk,nod,color:cast[name].color,angle:active?.025*sin(6*t):-.04,
        lookX:.68+sin(t*3.7)*.105,lookY:name==='Milo'?-.44:.15,...opt,
      });
    };
    const still=(x,y,k,options)=>act('Milo',x,y,k,1,options);
    const coach=(x,y,k,options)=>act('Bella',x,y,k,-1,{pose:'fold',ex:'dry',...options});
    const big=(x,y,k,options)=>act('Rex',x,y,k,-1,options);

    if(action==='pass'){
      coach(390,682,1.14,{lookY:t<2.82?0:.45,ex:t>4?'doubt':'dry',angle:.025+.13*alpha(4.26,.33)});
      const lift=alpha(1.66,.42);
      const m=still(141,697,1.12,{ex:t<2.1?'worried':t<4.13?'grin':'joy',lean:mix(-.11,.025,lift),
        nod:5*pop(1.6,.35),right:{target:[60+20*lift,10-84*lift],joint:[52,-32]},
        near:1,lookX:t<4?.4:1,lookY:t<1.5?-.6:t<4?.85:-.25});
      trialPass(m.right[0]+14,m.right[1]-20,-.18+.05*sin(6*t),1.06);
      burst(m.right[0]+56,m.right[1]-47,-.6,pop(2.9,.51)*.75);
      ruleBoard(263,203,alpha(6.56,.28));
    }
    if(action==='rule'){
      const hide=alpha(1.77,.23);
      still(126,696,1.04,{ex:t<1.6?'joy':'panic',lean:-.16*hide,crouch:8*hide,lookY:-1,sweat:t>2.1,
        right:{joint:[43,-33],target:[70-60*hide,-67+64*hide]}});
      if(hide<.96)trialPass(209-hide*46,446+109*hide,-.1+.45*hide,1-hide);
      const tap=pop(.12,.5)+pop(1.57,.43)+pop(2.53,.39);
      coach(384,686,1.12,{pose:'idle',near:1,angle:.07,ex:t<1?'dry':'focus',
        right:{target:[81,-139-10*tap],joint:[74,-75],gesture:'point'},lookY:t<1.4?-.75:.2});
      ruleBoard(247,221+tap*6,1);
      burst(326,183,-.5,tap);
    }
    if(action==='flex'){
      const boast=t>2.23;
      still(111,696,.99,{ex:t<2.6?'worried':'shock',lean:-.045-.07*alpha(2,.28),lookY:-1});
      big(370,693,1.14,{ex:t<2.28?'smug':t<4.6?'grin':'laugh',
        pose:boast?'flex':'point',near:1,lookY:.55,
        right:boast?null:{target:[128,-60],joint:[94,-61],gesture:'point'},crouch:13*pop(2.09,.32),angle:.08-.23*alpha(4.6,.3)});
      if(boast)burst(215,300,-2.18,pop(2.33,.7)+pop(5.15,.63));
    }
    if(action==='lift'){
      const wobble=sin(47*t)*.028,collapse=alpha(5.27,.43);
      const h=-56-29*pop(.15,1.6)-33*pop(1.94,2)-12*pop(3.75,1.65)+collapse*54+sin(29*t)*2;
      const tilt=wobble+.081*sin(3.3*t);
      big(409,694,1.055,{pose:'hips',ex:t>5?'shock':'smug',lookY:.8,nod:6*sin(6*t)});
      still(155+sin(33*t)*1.8,700,1.04,{ex:t<1.48?'worried':t<5.8?'strain':'squeeze',
        sweat:true,lookY:.87,crouch:14+31*collapse+5*sin(t*7),angle:-.05+sin(t*14)*.045,
        left:{joint:[-44,-17],target:[-56,h-tilt*56]},right:{joint:[44,-17],target:[56,h+tilt*56]},
        prop:arms=>{
          rod(0,h,tilt,.87,0);
          for(const j of [-1,1])glove(arms[j].target,j,'fist',false);
        }});
      if(t>2&&t<5.2)burst(245,370,-.33,.6*pop(3.72,1.1));
    }
    if(action==='warn'){
      const tilt=.08+alpha(2.54,.45)*.25,slip=alpha(2.9,1.24);
      still(123,690,1.02,{lookY:t>3?.5:-.1,ex:t<3?'shock':'guilt',angle:.07+.12*alpha(3.95,.3),sweat:t>3.8});
      const b=coach(373,682,1.11,{pose:'idle',near:1,right:{target:[54,-72],joint:[60,-33]},
        ex:t>2.6?'doubt':'dry',lookY:.52});
      rod(b.right[0]-32,b.right[1]+12,-tilt,.9,slip);
      local(...b.right,0,1,1,()=>glove([0,2],1,'fist',false));
      if(slip>=1&&t<5.1){
        const q=clamp((t-4.1)/.61);
        ring(b.right[0]-139-21*q,b.right[1]+94+133*q*q,7*q);
      }
      if(t>3.6)burst(159,482,2.38,pop(4.3,.53)*.65);
    }


    if(s.background==='cardio'){
      const starting=action==='button',stop=action==='pull';
      const snapped=action==='break',after=stop||action==='help'||action==='alarm';
      const inc=clamp((t-5.29)/.66),dec=clamp((t-5.7)/.58);
      const speed=starting?inc:stop?1-dec:1;
      const elapsed=starting?max(0,t-5.29-.66)*1+.33*inc*inc:stop?min(5.7,t)+.58*(dec-.5*dec*dec):t;
      const phase=elapsed*1.9+.11;
      const k=1.065;
      const rx=355+speed*5*sin(7*t)+(snapped?19*alpha(2.17,.31):0);
      const distance=elapsed*(136*k/.37)*1.9;
      treadmill(distance,speed>.03,after||(snapped&&t>2.18),!stop||t<5.68);
      if(speed>.2)speedLines(425,339,phase*.45,10,speed);
      const runs={ex:starting&&t<5.4?'smug':stop&&t>6.16?'guilt':'panic',
        shadow:false,pose:speed>.08?'run':'hips',phase,run:speed,
        lean:speed*.12,sweat:speed>.1,angle:-.14*speed,lookX:.91,lookY:snapped?.55:.35};
      if(starting&&t<5.48){
        const reach=alpha(2.67,.4),push=pop(4.21,.45);
        runs.right={target:[52+43*reach+5*push,-16-21*reach+6*push],joint:[101,-55],gesture:reach>.5?'point':'fist'};
        runs.near=1;
      }
      if(snapped){
        runs.near=1;
        const pull=alpha(2.18,.34);
        const lock=alpha(.26,.4);
        runs.right={target:[86+25*lock-27*pull,-79+55*lock-65*pull],joint:[94,-44],gesture:'fist'};
        if(t>2.25)runs.ex='shock';
      }
      if(action==='help'||action==='alarm'){
        runs.right={target:[139,-79+24*sin(9*t)],joint:[96,-52],gesture:'open'};
        runs.near=1;
        runs.ex=t<1.4?'strain':'panic';
      }
      const r=big(rx,643,k,runs);
      if(starting)burst(224,406,-1.15,pop(4.29,.62)*.94);
      if(snapped&&t>=2.18){
        const q=alpha(2.18,.79),spin=q*PI*2;
        const drop=clamp((t-5.2)/.65);
        button(mix(mix(221,r.right[0],q),460,drop),mix(mix(438,r.right[1]-12,q)-84*sin(PI*q),706,drop*drop),spin+drop*6.65,1-drop*.26);
        burst(r.right[0]-9,r.right[1]-32,-1.9,pop(3.28,.62));
      }
      if(after)button(460,706,.38,.74);
      if(two){
        const step=action==='fast'?alpha(.36,.31):0;
        const pos=stop?82:91-4*step;
        const m={ex:stop?'focus':starting?'doubt':'shock',lookY:-.44,
          angle:stop?.06:-.07*step,lean:stop?.04:-.09*step};
        if(stop){
          const pull=alpha(5.66,.21);
          m.lean=.005-.18*pull;
          m.right={target:[85-pull*20,-67+26*pull],joint:[54,-25]};m.near=1;
          if(t>6.09)m.ex='grin';
        }
        if(action==='help'&&t>3.9)m.ex='focus';
        const milo=still(pos,693,.86,m);
        if(stop){
          if(t<5.7)seg([[164,467],[milo.right[0],milo.right[1]]],3.4,'#bc2337');
          oval(...milo.right,7,8,GOLD,INK,2);
          if(t>5.72)burst(130,474,-1.7,pop(5.7,.52));
        }
      }
    }
    if(action==='admit'){
      still(96,695,.78,{ex:'worried',lookY:-.36});
      coach(425,690,.87,{lookY:-.33});
      const up=alpha(.98,.42);
      const r=act('Rex',244,690,1.02,1,{ex:t<2.6?'guilt':t<4.47?'joy':'worried',near:1,angle:-.1*up,
        right:{target:[81+18*up,15-84*up],joint:[91,-22]},lookX:t<2.72?.92:t<4.67?-.91:.73,lookY:.55});
      button(r.right[0],r.right[1]-12,.11,.84);
    }
    if(action==='stamp'){
      // The coach crosses to the middle to hand the new trainer his pass.
      const reveal=alpha(1.23,.26);
      big(433,691,.852,{ex:t<3?'guilt':'shock',lookY:.26,angle:t<3?.12:-.12});
      coach(266,695,.87,{pose:'idle',near:1,ex:t<3.28?'dry':'joy',
        right:{target:[84,-74+6*reveal],joint:[55,-24]}});
      const m=still(105,694,.81,{ex:t<1.2?'worried':t<2.5?'shock':'grin',
        right:{target:[72,-68],joint:[45,-34]},near:1});
      trialPass(m.right[0]+13,m.right[1]-15,-.09,.83+pop(1.15,.3)*.15,reveal>.5);
      burst(181,488,-1.21,pop(1.19,.62));
    }
    if(action==='tag'){
      const exit=alpha(5.28,.83);
      const r=big(399+20*exit,689,1.025,{ex:t<2?'guilt':t<4.51?'shock':'guilt',near:1,
        right:{target:[71,-54],joint:[86,-32]},angle:exit*.18,lookY:.38});
      button(r.right[0],r.right[1]-9,-.4,.81);
      still(131,705,1.035,{ex:t<3.8?'grin':'focus',pose:t<2.23?'hips':'point',lean:pop(2.28,.52)*.095,angle:.07});
    }
    c.restore();
    const cue=({warn:2.8,button:5.35,break:2.16,stamp:1.24,rule:1.54,tag:4.6})[action]||0;
    const show=action==='rule'?0:action==='alarm'?1:ramp(t,cue-.08,.21)*(1-ramp(t,cue+1.22,.22));
    headline(s.on_screen_text,show);
    if(action==='pull'&&t>=3.58&&t<6.21){
      const digit=t>=5.59?'1':t>=4.62?'2':'3';
      text(digit,265,154,92,GOLD,7);
    }
    const index=words.findLastIndex(w=>w[1]<=t);
    if(index>=0&&t<end){
      const group=Math.floor(index/groupSize)*groupSize;
      caption(words.slice(group,group+groupSize).map(w=>w[0]),{group,index,words,t,target});
    }
    if(action==='tag'&&t>=s.duration_s-.85){
      const entry=ramp(t,s.duration_s-.87,.16);
      box(0,960*(1-entry),540,960,0,INK,null);
      if(entry>.65){
        local(270,453,-.06,entry,entry,()=>{
          text('NEXT  /  EP 02',0,-65,33,AQUA);
          text('LEG DAY',0,10,99,GOLD);
        });
      }
    }
  }
  return draw;
}
module.exports={stage};

