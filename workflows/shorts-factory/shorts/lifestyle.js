// Pocket Drama. Every pose is derived from the frame so parallel renders agree.
const themes = {
    snooze: ['SNOOZE','HOTLINE','#ffc266','#ff6745'],
    'free-shipping': ['FREE','SHIPPING?','#7cded1','#ff765e'],
    'group-chat': ['DINNER','PLANS','#c0b6ff','#ffe364'],
    'focus-mode': ['FOCUS','MODE','#92d0fc','#f395bc'],
    'free-trial': ['BIRTHDAY','SURPRISE','#ffa9bc','#9ef0bb'],
};
const ink='#271f40', cream='#fff6dc', gold='#ffde55', pink='#f86f85';
const {sin,cos,PI,abs,exp}=Math;

export function lifestyle({topic,beats,words,poster}) {
    const [top,bottom,wall,caseColor] = themes[topic];
    const canvas=document.createElement('canvas');
    canvas.width=1080; canvas.height=1920;
    const c=canvas.getContext('2d');
    c.lineJoin='round'; c.lineCap='round'; c.textAlign='center'; c.textBaseline='middle';
    function finish(fill,line) {
        if(fill){ c.fillStyle=fill; c.fill(); }
        if(line){ c.strokeStyle=ink; c.lineWidth=line; c.stroke(); }
    }
    function box(x,y,w,h,r,color,line=0) {
        c.beginPath(); c.roundRect(x,y,w,h,r); finish(color,line);
    }
    function oval(x,y,w,h,color,line=0,rot=0) {
        c.beginPath(); c.ellipse(x,y,w,h,rot,0,2*PI); finish(color,line);
    }
    function stroke(points,color,width) {
        c.beginPath(); c.moveTo(...points[0]);
        for(const pt of points.slice(1)) {
            if(pt.length===4) c.quadraticCurveTo(...pt); else c.lineTo(...pt);
        }
        c.strokeStyle=color; c.lineWidth=width; c.stroke();
    }
    function text(str,x,y,size,color,max=900,face='Impact',outline=0) {
        c.font=size+'px '+face;
        if(outline){c.lineWidth=outline;c.strokeStyle=ink;c.strokeText(str,x,y,max);}
        c.fillStyle=color; c.fillText(str,x,y,max);
    }
    function star(x,y,r,color=gold) {
        c.beginPath(); c.moveTo(x,y-r);
        for(const [u,v] of [[1,0],[0,1],[-1,0],[0,-1]]) c.quadraticCurveTo(x,y,x+r*u,y+r*v);
        finish(color,5);
    }
    function room(t) {
        const grad=c.createLinearGradient(0,0,0,1300);
        grad.addColorStop(0,wall);grad.addColorStop(1,'#ffead0');
        box(0,0,1080,1920,0,grad);
        // Window, passing clouds and distant apartment buildings.
        box(-80,485,354,610,28,cream,10);
        box(-60,510,310,550,12,'#89cbef',8);
        const drift=sin(t*.34)*32;
        oval(72,632,77,77,gold,6);
        for(const [x,y,r] of [[45,719,38],[98,705,58],[151,727,31]]) oval(x+drift,y,r,32,cream);
        for(let j=0;j<3;j++){
            const y=840-45*cos(j*3);
            box(-18+j*89,y,87,1055-y,2,'#9c94ca',5);
            for(let k=0;k<3;k++) box(5+j*89,y+25+k*45,27,20,1,cream);
        }
        box(-3,754,253,17,0,cream,6);
        box(120,512,15,547,0,cream,6);
        box(-30,1070,328,40,12,cream,8);
        // Potted plant and bookshelf.
        box(813,775,320,38,8,'#c77656',9);
        for(let j=0;j<3;j++) box(978+j*39,603+j*26,38,170-j*26,7,[pink,gold,ink][j],6);
        for(let j=-2;j<=2;j++){
            const a=j*.51+.06*sin(t*2+j);
            oval(906+sin(a)*67,667-cos(a)*83,30,86,j%2?'#389987':'#66c881',6,a);
        }
        box(840,666,130,105,24,'#ff845e',8);
        box(829,657,152,29,8,cream,8);
        c.globalAlpha=.22;
        stroke([[0,931],[614,1300]],cream,130);
        c.globalAlpha=1;
        box(-20,1165,1120,800,0,'#d87b56',10);
        box(-20,1171,1120,367,0,'#ffbc82',0);
        for(let j=0;j<19;j++) {
            const x=j*247%1100,y=1195+j*83%313;
            stroke([[x,y],[x+40+j*2,y]],'#e99668',5);
        }
        box(-20,1534,1120,34,4,'#f6a069',8);
        box(178,1641,724,320,31,'#b65f50',9);
        box(417,1687,246,37,18,'#ffc787',8);
        // A steaming mug with a tiny heart.
        oval(982,1254,129,22,'#cc805e');
        oval(899,1150,63,59,cream,9);oval(899,1150,32,30,'#ffca90',7);
        box(901,1058,179,195,44,cream,10);
        oval(990,1066,89,19,'#864939',9);
        text('♥',987,1161,81,pink,100,'Arial');
        for(let j=0;j<2;j++){
            const x=960+j*56;
            stroke([[x,1011],[x+35*sin(t*3+j),976,x,944],[x-30*cos(t*3+j),912,x,883]],'#ffffff99',10);
        }
    }
    function limb(points){
        stroke(points,ink,32);stroke(points,'#554872',12);
    }
    function phone(a,label,t,time) {
        const ring=a==='ring', panic=a==='panic', sleep=a==='sleep', smug=a==='smug';
        const happy=a==='celebrate', call=a==='call'||a==='wait';
        const bounce=happy?abs(sin(5*t))*94:ring?abs(sin(11*t))*27:0;
        const wobble=ring?.084*sin(t*46):panic?.055*sin(t*28):sleep?.14:smug?-.105:.04*sin(3*t);
        const bob=sin(t*4)*8+exp(-t*6)*sin(t*15)*34;
        const y=910+bob-bounce+(sleep?57:0);
        oval(510,1284,255-bounce*.7,37,'#823b4255');
        for(const s of [-1,1]){
            const foot=510+s*128, end=1265-bounce;
            limb([[510+s*91,y+182],[foot+s*(sleep?68:16),end-75,foot,end]]);
            box(foot-55+s*17,end-33,114,54,27,ink,7);
            box(foot-49+s*17,end+2,102,16,8,cream);
        }
        c.save();c.translate(510,y);c.rotate(wobble);
        for(const s of [-1,1]){
            const lift=happy||panic||ring||call&&s===1;
            const handX=s*(lift?303:284),handY=lift?-100+sin(t*11+s)*24:smug?100:152+12*sin(t*5+s);
            limb([[s*187,36],[s*353,112,handX,handY]]);
            oval(handX,handY,39,44,cream,8);
            oval(handX-s*29,handY-14,17,24,cream,6,s*.66);
            if(ring||panic){
                for(let j=0;j<3;j++){
                    const rad=302+sin(t*24)*14;
                    stroke([[s*rad,-187-36*j],[s*(rad+60),-186-j*57]],ink,11);
                }
            }
        }
        box(-221,-303,457,607,75,ink,10);
        box(-226,-317,446,601,70,caseColor,12);
        box(-236,-166,12,74,6,cream,6);
        box(-236,-65,12,55,6,cream,6);
        let screen=a==='paint'?(label.includes('ROSE')?'#ffb7d0':'#8edbff'):sleep?'#cdbaff':panic?'#ffdeac':'#fff7d8';
        box(-199,-288,391,535,47,screen,9);
        box(-65,-270,120,22,11,ink);
        oval(78,-259,9,9,ink);
        box(-62,211,116,10,6,ink);
        box(-177,-214,348,99,23,ink);
        text(label, -3,-161,69,panic?pink:gold,314);
        const blink=(time*1.11)%3<.105;
        for(const s of [-1,1]){
            const x=s*84;
            oval(x+s*25,71,34,16,'#ff9686');
            if(sleep||blink||happy||smug&&s===1) {
                stroke([[x-36,17],[x,happy?-34:55,x+36,17]],ink,13);
            }else{
                oval(x,7,panic?56:45,panic?73:60,'white',9);
                const px=x+(a==='wait'?18*sin(t*6):smug?-12:0);
                oval(px,4,panic?15:26,panic?24:39,ink);
                oval(px-7,-10,8,11,cream);
            }
            if(!sleep) stroke([[x-s*22,-65],[x,-79+s*(smug?21:0),x+s*22,-74]],ink,10);
        }
        if(panic||ring||sleep||call){
            oval(0,102,sleep?13:35,sleep?12:34+sin(t*17)*10,ink);
            if(!sleep) oval(0,115,19,9,pink);
        }else if(happy){
            oval(0,108,56,41,ink); oval(0,123,32,15,pink);
        }else stroke([[-41,98],[2,smug?148:136,50,smug?79:98]],ink,12);
        if(call){
            stroke([[-244,-32],[-269,-416,0,-401],[266,-416,244,-32]],ink,34);
            for(const s of [-1,1]) box(s*230-35,-116,70,174,32,gold,10);
            stroke([[235,18],[247,158,85,143]],ink,13);oval(79,143,30,17,ink);
        }
        c.restore();
        if(happy||smug||a==='paint'){
            for(let j=0;j<10;j++) star(510+cos(j*2.4)*380,846+sin(j*2.4)*350,19+sin(t*6+j)*10,j%2?gold:cream);
        }
        if(['sleep','wait','shop','chat','call'].includes(a)){
            const mark={sleep:'Z',wait:'♫',shop:'$',chat:'…',call:'♪'}[a];
            for(let j=0;j<4;j++){
                const q=(t*.64+j/4)%1,x=510+(j%2?1:-1)*(279+q*87),yy=989-q*492;
                c.globalAlpha=Math.min(1,(1-q)*6,q*6);
                if(a==='chat') box(x-58,yy-47,116,82,28,cream,7);
                text(mark,x,yy,66+q*32,a==='chat'?ink:cream,111,'Arial Black',a==='chat'?0:10);
                c.globalAlpha=1;
            }
        }
    }
    return (i,n)=>{
        const b=beats[i],t=n/30,time=b.start_s+t, u=t/b.seconds;
        room(time);
        c.save(); c.translate(510,287);c.rotate(-.045);
        text(top,0,-54,119,cream,752,'Impact',18);
        text(bottom,0,80,157,gold,800,'Impact',20);
        c.restore();
        c.save();c.translate(510,946);
        const zoom=(i===beats.length-1?1.11:1)+.04*u;
        c.scale(zoom,zoom);c.translate(-510,-946);
        phone(b.action,b.label,t,time);
        c.restore();
        if(poster) return canvas;
        const cue=words.filter(w=>w.id===b.id);
        const active=Math.max(0,cue.findLastIndex(w=>w.start_s<=time));
        const offset=Math.floor(active/3)*3,chunk=cue.slice(offset,offset+3);
        c.font='74px Impact';
        const widths=chunk.map(w=>c.measureText(w.word.toUpperCase()).width+40);
        const width=widths.reduce((a,b)=>a+b);
        c.save();c.translate(510,1422);const scale=Math.min(1,832/width);c.scale(scale,scale);
        box(-width/2-10,-64,width+20,128,29,ink);
        let x=-width/2;
        chunk.forEach((w,k)=>{
            const on=k+offset===active;
            if(on) box(x,-51,widths[k],102,19,gold);
            text(w.word.toUpperCase(),x+widths[k]/2,5,74,on?ink:cream);
            x+=widths[k];
        });
        c.restore();
        return canvas;
    };
}
