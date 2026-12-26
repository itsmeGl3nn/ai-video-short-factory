'use strict';
// S1 E2 • art in 540 x 960 stage units. All foreground pieces are articulated.
const {pen,INK,PAPER,SHADOW,RUBY,clamp,mix,ramp}=require('./gym-cast.cjs');
const {PI,sin,cos,min,max,abs}=Math;
const GOLD='#ffd733',AQUA='#39ecc3',BLUE='#3159ee',NAVY='#23233d',SKY='#71d4fc';
function setPieces(c,plate) {
  const {local,shape,fill,line,oval,box,clip,seg,grad}=pen(c);
  function text(txt,x,y,size,color=INK,width=475,edge=0,font='Impact') {
    c.font=size+'px "'+font+'"';c.textAlign='center';c.textBaseline='middle';
    if(edge){c.strokeStyle=INK;c.lineWidth=edge;c.strokeText(txt,x,y,width)}
    c.fillStyle=color;c.fillText(txt,x,y,width);
  }
  function pop(x,y,a,k,col=GOLD) {
    if(k<=.001)return;
    local(x,y,a,k,k,()=>{
      for(let j=-1;j<=1;j++)local(0,0,j*.5,1,1,()=>{
        shape('M12 -2 L42 -7 L40 6 L12 2Z',col,INK,2.3);
      });
    });
  }
  function star(x,y,k,a=0){
    if(k<=.001)return;
    local(x,y,a,k,k,()=>{
      shape('M-2 -5 L0 -21 L3 -4 L17 0 L3 3 L0 20 L-3 4 L-18 0Z',PAPER,'#d78113',1.2);
    });
  }
  function gym(bg,cx) {
    const shift={floor:-205,cardio:-57,desk:-402}[bg]??-165;
    c.fillStyle='#f5cfb1';c.fillRect(-600,-500,1800,2000);
    c.drawImage(plate,clamp(shift-(cx-270)*.22,-448,-12),-12,1000,1000);
    if(bg==='desk'){
      box(-33,534,333,140,5,grad(0,530,0,665,'#95502d','#d38440'),INK,3);
      for(let i=4;i<300;i+=25)seg([[i,538],[i,674]],2,'#9d542e');
      box(-33,510,350,32,5,'#753722',INK,4);
      box(-33,506,350,19,5,'#fcaf5e',INK,3);
      box(-35,670,340,14,3,NAVY,INK,3);
      text('GYM',126,607,58,'#ffd887',170,4);
    }
  }
  function treadmill(){
    local(266,609,0,.86,.86,()=>{
      oval(0,1,203,13,'#291d383b',null);
      for(const x of [-158,156])box(x-18,-33,36,33,5,NAVY);
      box(-194,-68,384,54,24,'#3a3a53',INK,4);
      box(-185,-63,366,22,9,'#252436');
      for(let i=-157;i<169;i+=36)seg([[i,-60],[i+6,-47]],4,'#6c6f83');
      box(-187,-40,373,8,3,'#8b8594',INK,2);
      box(-170,-29,67,8,4,'#ec4e41',null);
      const brace=[[-137,-68],[-155,-227],[-131,-254]];
      seg(brace,24,INK);seg(brace,16,'#4e5267');seg([[-160,-214],[-146,-79]],2,'#aeb3c4');
      seg([[-148,-221],[-113,-194],[74,-194]],17,INK);
      seg([[-148,-221],[-113,-194],[74,-194]],10,'#646478');
      box(-178,-287,122,63,11,'#434252',INK,4);
      box(-171,-277,69,42,5,'#121222');
      text('OFF',-137,-254,25,'#73e7be',55);
      box(-92,-267,24,23,4,INK,'#635e6f',2);
      local(0,-140,-.07,1,1,()=>{
        seg([[-66,-30],[-22,-62],[54,-30]],2,INK);
        box(-91,-33,182,66,4,GOLD,INK,3.2);
        for(let i=-81;i<=70;i+=22)for(let y of [-31,21])seg([[i,y+2],[i+6,y+8]],6,INK);
        text('OUT OF ORDER',0,0,26,INK,163);
      });
    });
  }
  function pass(x,y,k,a){
    local(x,y,a,k,k,()=>{
      box(-40,-28,80,56,6,'#fffaf0',INK,2.7);
      box(-35,-22,70,10,2,'#06b899',null);
      text('PASSED',0,2,20,'#006755',63);
      for(let i=-28;i<=28;i+=4)seg([[i,16],[i,21]],i%3?1:2.3);
      oval(32,-15,13,13,AQUA,INK,2);
      seg([[25,-15],[30,-10],[39,-20]],3);
    });
  }
  function button(x,y,k,a=0){
    local(x,y,a,k,k,()=>{
      box(-17,-10,34,25,6,'#77182e',INK,2.5);
      box(-17,-16,34,25,6,'#ff3531',INK,2.5);
      box(-7,-10,14,13,1,PAPER,null);
      seg([[-12,-11],[-9,-13]],2,'#ffc1ac');
    });
  }
  function rack(x,y,k=1){
    local(x,y,0,k,k,()=>{
      oval(0,-1,118,11,'#26103144',null);
      for(let sign of [-1,1]){
        const p=[[sign*91,-7],[sign*69,-186]];
        seg(p,18,INK);seg(p,12,'#57556d');
        box(sign*91-18,-15,36,15,3,NAVY);
      }
      for(let h of [-31,-100,-169]){
        box(-87,h-23,174,30,3,'#212133');
        box(-89,h-3,178,13,3,'#5e6072');
        seg([[-86,h],[86,h]],2,'#9ca8b7');
        for(let center of [-54,0,54])local(center,h-20,.06,1,1,()=>{
          box(-18,-7,36,15,3,'#c5bfbe',INK,2);
          for(let u of [-1,1])local(u*14,0,0,u,1,()=>{
            shape('M-6 -21 L6 -21 L12 -7 L11 11 L5 20 L-6 20 L-11 9 L-11 -11Z',grad(-6,-21,5,20,'#686a82','#2a283a'),INK,2.6);
            line('M-3 -17 L4 -17 L8 -7',2.4,'#ada8b1');
            line('M-6 10 L-2 15 L4 15',2.3,'#1c1a2a');
          });
        });
      }
    });
  }
  function wheel(x,y,k,phase){
    local(x,y,phase,k,k,()=>{
      oval(0,0,21,21,'#302f41',INK,3);
      oval(0,0,14,14,'#89e5e6',INK,2);
      for(let i=0;i<5;i++)local(0,0,i*2*PI/5,1,1,()=>seg([[2,0],[11,0]],3.5,'#138e9d'));
      oval(0,0,5,5,'#dbe6ee',INK,1.7);
      line('M-15 -9 Q-11 -17 -2 -17',2.5,'#827f96');
    });
  }
  function bell(x,y,k,wobble=0){
    local(x,y,wobble,k,k,()=>{
      box(-11,1,22,9,2,'#334052',INK,2.3);
      seg([[-7,-3],[-22,-5]],4,INK);
      box(-28,-11,8,12,3,RUBY,INK,2);
      oval(0,-20,4,4,'#ffe993',INK,1.9);
      shape('M-17 -1 Q-16 -19 0 -18 Q16 -18 17 -1Z',grad(-15,-12,12,0,'#fff697','#f8970a'),INK,2.6);
      line('M-11 -7 Q-9 -13 -3 -13',2.8,PAPER);
      box(-19,-3,38,6,3,GOLD,INK,2);
    });
  }
  // Origin at deck centre on the pavement. The grip is at (67,-204).
  function scooter(x,y,k,dir,distance=0,wobble=0,shadow=true){
    local(x,y,0,k*dir,k,()=>{
      if(shadow)oval(0,1,119,9,'#2819334a',null);
      wheel(-80,-21,1,distance/21);wheel(88,-21,1,distance/21);
      line('M-103 -31 Q-91 -56 -67 -44 L-56 -35',9,INK);
      line('M-103 -31 Q-91 -56 -67 -44 L-56 -35',4.5,'#f74a44');
      shape('M-82 -26 H49 L75 -68 L91 -61 L63 -16 H-83Z',GOLD,INK,3);
      box(-65,-34,121,11,4,'#f79a22',INK,2.8);
      box(-56,-36,100,6,2,'#373044',INK,1.8);
      for(let i=-47;i<43;i+=10)seg([[i,-30],[i+3,-26]],1.8,'#f7e79d');
      const stem=[[88,-22],[67,-204]];
      seg(stem,15,INK);seg(stem,10,'#f5ae13');seg([[78,-109],[67,-198]],9,'#e2edf2');
      seg([[83,-41],[76,-99]],2,'#fff991');
      box(67,-131,20,13,3,NAVY,INK,2);
      box(51,-210,48,13,4,'#88c3cf',INK,2);
      box(37,-212,37,17,5,'#07c7b2',INK,2.6);
      box(87,-212,23,17,5,'#029abd',INK,2.6);
      for(let u=44;u<71;u+=6)seg([[u,-208],[u,-199]],1.3,'#056772');
      bell(83,-218,.85,wobble);
      oval(88,-22,4,4,PAPER,INK,2);
      line('M74 -100 L70 -86 L77 -87 L75 -73 L83 -92 L77 -91Z',2.1,INK);
    });
  }
  function phone(x,y,k,a){
    local(x,y,a,k,k,()=>{
      box(-54,-90,108,180,15,NAVY,INK,3.5);
      box(-47,-83,94,165,12,'#f4fbff',INK,2);
      box(-20,-80,40,7,3,INK,null);
      text('REPAIR SHOP',0,-52,16,INK,79);
      button(0,-12,1.2,-.05);
      box(-40,20,80,33,6,AQUA,INK,2.1);
      text('READY!',0,37,23,INK,67);
      seg([[-17,72],[17,72]],3,INK);
    });
  }
  function sock(x,y,k,a){
    local(x,y,a,k,k,()=>{
      shape('M-13 -35 H14 V8 C14 17 30 12 32 26 Q36 40 17 40 L-4 37 Q-18 35 -15 20Z',PAPER,INK,3);
      box(-15,-36,31,10,2,RUBY,INK,2);
      seg([[-10,-18],[11,-18]],4,RUBY);
      line('M21 17 Q14 26 20 38 M-14 13 Q0 10 -1 35',3,RUBY);
    });
  }
  function windowPane(x,y,w,h){
    box(x-5,y-6,w+10,h+12,5,'#fff1c7','#735668',2.3);
    box(x,y,w,h,2,grad(x,y,x,y+h,'#466994','#aae1e5'),'#504165',2);
    c.save();c.beginPath();c.rect(x,y,w,h);c.clip();
    for(let i of [7,24])seg([[x+w*.3+i,y],[x-w*.3+i,y+h]],i===7?14:4,'#ffffff4a');
    c.restore();seg([[x+w*.5,y],[x+w*.5,y+h]],4,'#ffedcd');
    box(x-10,y+h+3,w+20,8,2,'#ffd09a','#704856',2);
  }
  function storefront(x,variant,repair){
    const colors=['#efa76f','#f5cc83','#ffad91','#7bd0c2'];
    const awning=['#ee624b','#24a5a9','#dc4452','#494e93'];
    local(x,0,0,1,1,()=>{
      const col=variant%4;
      box(-160,-60,320,683,2,colors[col],'#674562',3);
      box(-160,290,320,34,1,'#8753615c',null);
      box(-166,276,332,20,3,'#ffe1a0','#875464',3);
      box(-160,598,320,32,1,'#b66551','#684461',2);
      for(let i of [-96,0,96])windowPane(i-30,69,60,133);
      for(let i=0;i<12;i++){
        let px=(i*47)%274-132,py=318+((i*59)%269);
        seg([[px,py],[px+24,py]],4,'#ca625354');
      }
      windowPane(-125,405,135,151);
      box(45,385,91,239,5,'#513855','#6e4443',2);
      windowPane(59,413,62,131);
      oval(115,576,6,6,'#ffe385','#652e41',2);
      for(let i=0;i<10;i++){
        const p=-159+i*32;
        box(p,314,32,60,11,i%2?'#fff1cd':awning[col],'#7c4643',1.45);
        box(p,320,32,19,0,'#542c3e25',null);
      }
      if(repair){
        box(-143,209,286,107,12,'#342944',INK,4);
        box(-137,202,274,104,12,'#087b79',INK,3);
        box(-129,210,258,88,8,null,'#7bf2d2',2);
        text('REPAIR SHOP',0,252,46,'#fff5d7',230,3);
        for(let i of [-115,115])oval(i,224,3,3,GOLD,null);
      }
    });
  }
  function tree(x,y,k){
    local(x,y,0,k,k,()=>{
      box(-11,-222,22,223,4,'#935948','#68374a',3);
      seg([[-4,-150],[-40,-192]],11,'#935948');
      for(let [cx,cy,r] of [[-37,-220,48],[21,-208,55],[46,-259,41],[0,-286,50],[-43,-267,40]]){
        oval(cx,cy,r,r,'#328871','#295860',2.6);
        oval(cx-4,cy-9,r*.91,r*.82,'#79bc63',null);
        oval(cx-17,cy-25,r*.46,r*.24,'#bde46a',null,0,-.51);
      }
    });
  }
  function street(travel,mode,t) {
    // Buildings, street furniture and foreground paving travel at different rates.
    const wind=mode==='storm', base=mode==='wrong'?-185:mode==='ride'?-304:0;
    box(-600,-520,1900,1900,0,grad(0,0,0,665,wind?'#4b6e91':SKY,'#fff9dd'),null);
    for(let i=-2;i<6;i++) {
      let x=i*277-(travel*.22%277);
      oval(x,176,108,28,'#fff6e1cc',null);
      oval(x,153,60,38,'#fff7e7cc',null);
    }
    const shift=travel*.81-base;
    const start=Math.floor((shift-600)/320), last=Math.ceil((shift+1100)/320);
    for(let i=start;i<=last;i++){
      const x=144+320*i-shift;
      if(x< -430||x>985)continue;
      storefront(x,(i+40)%4,(mode==='march' && i===2)||(mode==='ride' && i===1));
    }
    box(-600,627,1900,227,0,grad(0,627,0,794,'#ffe3b7','#eab391'),'#69475a',3);
    for(let i=-6;i<10;i++){
      const x=i*147-travel%147;
      seg([[x,628],[x+(x-270)*.32,835]],2.2,'#bd836b');
    }
    for(let y of [653,730,815])seg([[-600,y],[1260,y]],2,'#b07669');
    box(-600,819,1900,46,0,'#ac817c','#593853',3);
    box(-600,860,1900,570,0,'#5c5573','#493750',3);
    for(let i=-5;i<7;i++) {
      const x=227*i-travel*1.4%227;
      seg([[x,928],[x+122,928]],12,'#efc885');
    }
    for(let i=-3;i<=5;i++){
      const x=302+640*i-travel*.86+base;
      if(x> -220 && x<825)tree(x,637,.92);
    }
    if(wind)box(-520,-480,1700,1850,0,'#30396729',null);
  }
  function route(t){
    box(0,0,540,960,0,'#9cd9d1',null);
    for(let i=0;i<15;i++){
      seg([[0,i*72],[540,i*72]],1.6,'#fff8d375');
      seg([[i*72,0],[i*72,960]],1.6,'#fff8d375');
    }
    local(270,432,-.065,1,1,()=>{
      box(-249,-202,498,414,18,'#26485d',INK,4);
      box(-249,-210,498,414,18,'#fff7d4',INK,4);
      for(let h of [-99,76])seg([[-230,h],[230,h]],38,'#cfcdbd');
      for(let x of [-196,0,196])seg([[x,-187],[x,156]],37,'#cfcdbd');
      for(let i of [-1,1]){
        box(i*98-66,-61,132,107,8,i<0?'#ffac76':'#fcd65c',INK,3);
        for(let j=0;j<3;j++)box(i*98-53+j*36,-47,29,78,4,'#fff1be73',null);
        const k=ramp(t,i<0?.41:.76,.17);
        if(k>.001)local(i*98,-9,0,k,k,()=>text(i<0?'1':'2',0,0,72,INK));
      }
      const q=ramp(t,.26,.75);
      seg([[-195,76],[-195+390*q,76]],13,BLUE);
      oval(-195,76,13,13,BLUE,PAPER,4);
      oval(-195+390*q,76,12,12,PAPER,BLUE,5);
      for(const i of [-1,1]){
        const xx=i*164;
        box(xx-71,-175,142,54,8,i<0?RUBY:'#088378',INK,3);
        text(i<0?'GYM':'REPAIR',xx,-148,32,PAPER,120,2);
        seg([[i*196,-112],[i*196,42]],4,INK);
      }
    });
  }
  return {text,pop,star,gym,treadmill,pass,button,rack,wheel,bell,scooter,phone,sock,street,route};
}
module.exports={setPieces,GOLD,AQUA,BLUE,NAVY};

