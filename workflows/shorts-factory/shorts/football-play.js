// Side-on football drills. All distances are in the player's local drawing units.
const {drawStickman}=require('../../core/stickman.js');
const {PI,sin,cos,abs,sqrt,hypot,floor}=Math;
const clamp=x=>Math.max(0,Math.min(1,x)), smooth=x=>.5-.5*cos(PI*clamp(x));
const mix=(a,b,v)=>a+(b-a)*v, mod=(x,n)=>x-floor(x/n)*n;
const ink='#231e2b', ivory='#fff9e1', gold='#ffdc4c';
const radius=37, step=147;
function makePitch(c,ball) {
    function line(points,color,width){
        c.strokeStyle=color;c.lineWidth=width;c.beginPath();c.moveTo(...points[0]);
        for (const p of points.slice(1)) c.lineTo(...p);
        c.stroke();
    }
    function oval(x,y,w,h,col){
        c.fillStyle=col;c.beginPath();c.ellipse(x,y,w,h,0,0,2*PI);c.fill();
    }
    function rect(x,y,w,h,col){c.fillStyle=col;c.fillRect(x,y,w,h)}
    function poly(pts,color){
        c.fillStyle=color;c.beginPath();for(const p of pts)c.lineTo(...p);c.closePath();c.fill();
    }
    function path(d,color,width=0){
        const p=new Path2D(d);c.fillStyle=color;c.fill(p);
        if(width){c.strokeStyle=ink;c.lineWidth=width;c.stroke(p)}
    }
    const sky=c.createLinearGradient(0,0,0,985);
    for(const [pos,col] of [[0,'#4c4d9c'],[.37,'#e28096'],[.61,'#ffb66b'],[.89,'#ffe8a1']]) sky.addColorStop(pos,col);
    function park(camera,time,base,scale){
        rect(0,0,1080,1920,sky);
        const sun=820-45*sin(time*.25);
        for(const r of [238,193,145])oval(sun,626,r,r,r===145?'#fff6bd':'#ffec9f35');
        for(let i=0;i<7;i++){
            const x=mod(i*371+time*15-camera*.009,1470)-190,y=443+i*48;
            oval(x,y,141,11,'#fff4d877');oval(x-50,y-7,68,15,'#fff4d877');
        }
        for(let j=0;j<2;j++){
            const ridge=[[0,1020]];
            for(let x=0;x<1130;x+=48){
                const v=(x+camera*(.035+.045*j))/160;
                ridge.push([x,736+83*j+65*sin(v+j)+21*sin(3.4*v)]);
            }
            poly([...ridge,[1170,1020]],j?'#885073':'#c36c85');
        }
        for(let k=0;k<13;k++){
            const x=k*112-mod(camera*.12,112);
            const h=96+70*sin(6.9*(k+floor(camera*.12/112)));
            rect(x,925-h,106,h+40,'#724c70');
            for(let j=0;j<3;j++)rect(x+14+j*27,941-h,12,13,'#ffdc8d');
        }
        for(let k=0;k<5;k++){
            const x=k*425-mod(camera*.22,425);
            rect(x,590,10,374,'#473653');
            rect(x-80,574,170,68,'#493652');
            for(let j=0;j<10;j++)oval(x-60+32*(j%5),592+31*floor(j/5),11,11,'#fffad1');
            oval(x,610,116,83,'#fff3a825');
        }
        // Floodlit stand and a fence at a slower parallax speed than the touchline.
        rect(0,858,1080,168,'#372f58');
        for(let i=0;i<6;i++){
            const v=camera*.32+i*28;
            for(let j=0;j<42;j++){
                const seed=j+floor(v/28)+71*i;
                const y=895+i*19+5*sin(seed*1.2+time*4);
                oval(j*28-mod(v,28),y,11,12,['#ff9679','#eadbaa','#8d8cc8','#554683','#6cc9b1'][mod(seed*7,5)]);
            }
        }
        rect(0,846,1080,16,'#ffca74');
        rect(0,990,1080,50,'#315371');
        for(let k=0;k<8;k++)rect(k*184-mod(camera*.37,368),996,160,30,k%2?'#66c9af':'#ffb752');
        const grass=c.createLinearGradient(0,1030,0,1920);
        grass.addColorStop(0,'#97d95e');grass.addColorStop(.41,'#3ba562');grass.addColorStop(1,'#075451');
        rect(0,1030,1080,900,grass);
        const perspective=(y)=>(y-880)/(base-880);
        const at=(x,y)=>[540+(x-540)*perspective(y),y];
        const band=275*scale;
        for(let k=-5;k<=6;k++){
            const x=k*band*2-mod(camera,band*2);
            poly([at(x,1030),at(x+band,1030),at(x+band,1920),at(x,1920)],'#084b441d');
        }
        rect(0,1045,1080,7,'#f7ffce');
        rect(0,1668,1080,16,'#ecffb1bd');
        for(let k=0;k<150;k++){
            const y=1070+mod(k*317,840);
            const x=mod(411*k-camera*perspective(y),1150)-35;
            line([[x-4,y-4],[x,y],[x+9,y-7]],k%2?'#0e674324':'#dcff932e',3);
        }
        const stripe=mod(230-camera,3180)-950;
        line([at(stripe,1030),at(stripe,1920)],'#f1ffd696',14);
    }
    function shoe(x,y,rot,side,kit){
        c.save();c.translate(x,y);c.rotate(rot);c.scale(side,1);
        path('M-17 -17 L8 -18 Q12 -10 26 -9 Q39 -8 36 5 Q31 12 -15 9 Q-22 6 -17 -17Z',kit,4);
        line([[-14,5],[31,5]],ink,4);
        line([[8,-11],[4,-5]],ivory,3);line([[16,-9],[12,-4]],ivory,3);
        c.restore();
    }
    function player(x,y,s,t,opt={}){
        const {rival=false,dir=1,travel=0,run=0,stance=0,tilt=0,lean=0,cheer=false,shot=0,wind=0}=opt;
        const stride=opt.sprint?390:step*2;
        const cycle=travel/stride;
        const height=132-29*stance+run*12*cos(4*PI*(cycle+.053))+2*sin(t*4);
        const kit=rival?'#4b99fa':'#ff8534', trim=rival?'#334d9b':'#db451a';
        c.save();c.translate(x,y);c.scale(s*dir,s);
        const lift=opt.lift||0;
        oval(0,2+lift,117-lift*.21,16,'#12343850');oval(0,1+lift,80-lift*.21,10,'#14353536');
        function leg(side,hip){
            const q=mod(cycle+(side===1?.5:0),1);
            const contact=opt.sprint?.33:.38;
            const swing=clamp((q-contact)/(1-contact));
            const reach=stride*contact;
            const dx=reach*(q<=contact?.5-q/contact:smooth(swing)-.5);
            const lift=(opt.sprint?67:48)*sin(PI*swing)**1.45;
            const fixed=opt.feet?.[side] || [side*(48+stance*24),-11];
            let fx=mix(fixed[0],dx,run),fy=mix(fixed[1],-11-lift,run);
            let rot=sin(PI*swing)*(.52+.82*cos(PI*swing))*run;
            if(side===1 && (shot || wind)){
                fx+=-140*wind+75*shot;fy-=65*wind+83*shot**2;rot+=wind-.55*shot;
            }
            const dy=fy-hip[1],d=hypot(fx,dy);
            const bend=mix(side,1,smooth(run/.55))*sqrt(Math.max(0,81**2-d*d*.25))/Math.max(1,d);
            const knee=[fx/2+dy*bend,hip[1]+dy/2-fx*bend];
            const sock=[mix(fx,knee[0],.55),mix(fy,knee[1],.55)];
            line([hip,knee,[fx,fy]],ink,10);
            line([sock,[fx,fy]],ink,17);line([sock,[fx,fy]],ivory,10);
            line([sock,[mix(fx,knee[0],.43),mix(fy,knee[1],.43)]],kit,11);
            shoe(fx,fy,rot,run>.25||side===1?1:-1,rival?'#9efadb':gold);
        }
        drawStickman(c,cheer?'celebrate':opt.shock?'shrug':run>.2?'run':'idle',t,3,{
            rival,kit,trim,leg,height,cycle,lean:lean+run*(opt.sprint?43:28),
            tilt:tilt+run*.105,look:cheer?0:opt.look??17,pump:run
        });
        c.restore();
    }
    function football(x,y,s,d,h=0){
        const r=s*radius;
        oval(x,y+1,r*.98,r*.23,'#0e393858');
        ball(x,y-r-h*s,r,d/radius);
    }
    // Contact falls on every other foot's plant. Drag slows the ball until the next touch.
    function dribble(x,y,s,t,d,dir=1,pace=1,extra={}){
        player(x,y,s,t,{travel:d,dir,run:pace,...extra});
        const q=mod(d/step,1), kick=4*q*(1-q);
        const offset=120+kick*26*pace;
        football(x+dir*s*offset,y,s,dir*(d+offset),9*kick*pace);
    }
    function grassKick(x,y,s,q){
        for(let j=0;j<7;j++){
            const dx=q*(22+j*11),rise=4*q*(1-q)*(12+12*(j%3));
            oval(x-dx*s,y-s*rise,4*s*(1-q),3*s*(1-q),j%2?'#faf79a':'#206642');
        }
    }

    function goal(x,y,s,hit){
        c.save();c.translate(x,y);c.scale(s,s);
        const pull=33*hit;
        poly([[0,-376],[135+pull,-338],[211+pull,0],[0,0]],'#fff9df44');
        for(let j=0;j<=8;j++)line([[0,-376+j*47],[135+pull+j*9.5,-338+j*42.25]],ivory,3);
        for(let j=0;j<=6;j++)line([[(135+pull)*j/6,-376+38*j/6],[(211+pull)*j/6,0]],ivory,3);
        line([[0,0],[0,-376],[135+pull,-338],[211+pull,0]],ink,17);
        line([[0,0],[0,-376],[135+pull,-338],[211+pull,0]],ivory,10);
        c.restore();
    }
    // One training jump, replayed with a brief hold at forehead contact.
    function header(t,time,replay){
        const dt=replay ? (t<2.15?(t-2.15)*.27:Math.max(0,t-3.08)*.36) : t-2.26;
        const s=1.34, base=1340, x=357;
        const lift=137*Math.max(0,1-(dt/.46)**2);
        const load=sin(PI*smooth((dt+.94)/.48));
        const land=sin(PI*smooth((dt-.46)/.45));
        const nod=smooth((dt+.22)/.26)*(1-smooth((dt-.18)/.38));
        const impact=smooth(dt/.11)*(1-smooth((dt-.11)/.35));
        const reach=lift/137;
        park(716,time,base,s);
        const after=Math.max(0,dt-.62);
        goal(816,base,1.19,sin(after*PI*5)*Math.exp(-after*3));
        player(x,base-lift*s,s,dt,{
            lift,stance:load+.77*land,lean:24*nod-12*reach*(1-nod),
            tilt:-.18*reach+.34*nod,look:16,shock:lift>0,
            feet:{'-1':[-48-31*reach,-11-30*reach],1:[48+6*reach,-11-46*reach]}
        });
        const cx=x+144*s,cy=base-545*s;
        const bx=dt<0?cx-315*dt:cx+650*Math.min(.62,dt)-104*after;
        const by=dt<0?cy+226*dt+121*dt*dt:
            cy+246*Math.min(.62,dt)+403*Math.min(.62,dt)**2+Math.min(375,539*after+385*after**2);
        if(replay){
            const alpha=smooth((t-1.28)/.7)*(1-smooth((t-3.09)/.46));
            c.save();c.globalAlpha=alpha;
            line([[cx,cy],[714,cy],[714,base]],gold,7);
            for(let j=0;j<=10;j++){
                const y=mix(cy,base,j/10);
                line([[714-(j%5?17:43),y],[732,y]],ink,10);
                line([[714-(j%5?17:43),y],[732,y]],ivory,5);
            }
            c.restore();
        }
        if(abs(dt)<.18){
            const q=abs(dt)/.18;
            for(let j=0;j<7;j++){
                const angle=j*.45-1.89;
                const ray=r=>[cx+r*cos(angle),cy+r*sin(angle)];
                line([ray(67+q*30),ray(98+q*9)],gold,7);
            }
        }
        ball(bx,by,s*radius*(1-.06*impact),dt*(dt<0?-3:7));
    }
    return (a,t,duration,time,poster)=>{
        const u=t/duration;
        if(a==='leap'||a==='header')return header(t,time,a==='header');
        if(a==='winner'){a='test';t*=5/duration}
        if(a==='feint'){a='burst';t*=5/duration}
        if(a==='kickoff'||a==='tight'){
            const intro=a==='kickoff',s=intro?1.77:1.47,y=1325;
            const distance=t*(intro?450:532)+(poster?16:53);
            const x=318+86*u;
            park(distance*s-x,time,y,s);
            for(const pass of (intro?[1.14]:[.95,2.65])){
                const v=t-pass, lunge=smooth((v+.6)/.45);
                const rx=x+115-(intro?685:634)*v;
                if(rx>-360&&rx<1440){
                    player(rx,1126,s*.77,t,{rival:true,dir:-1,stance:lunge,lean:43*lunge,shock:v>.13,tilt:.12*lunge});
                }
            }
            dribble(x,y+13*sin(t*4),s,t,distance);
            grassKick(x-80,y,s,mod(distance/step,1));
        }else if(['radar','peak','race'].includes(a)){
            const sprint=a==='race',finish=a==='peak';
            const s=finish?1.35:sprint?1.76:1.69,y=1326;
            const d=finish?710*t:sprint?770*t:790*(t-.84*(1-Math.exp(-t/.84)));
            const x=finish?592+35*u:sprint?478+123*u:286+228*u;
            park(s*d-x,time,y,s);
            if(finish||sprint){
                const width=finish?-333+36*cos(PI*u):-288-234*u;
                player(x+width,1132,s*.79,t,{rival:true,run:1,sprint:true,travel:d+width/s});
                rect(0,1195,1080,9,'#fcffbf9f');
            }
            if(finish){
                const flag=x+(1.92-t)*710*s;
                line([[flag+10,1055],[flag-12,1605]],ivory,26);
                line([[flag,1100],[flag,650]],ink,10);
                for(let j=0;j<4;j++)for(let k=0;k<6;k++)rect(flag+k*25,653+j*25,25,25,(j+k)%2?ink:ivory);
            }
            const run=finish||sprint?1:.48+.52*smooth(t/.5);
            player(x,y,s,t,{run,sprint:true,travel:d});
            grassKick(x-112,y,s,mod(d/195,1));
            for(let j=0;j<5;j++){
                const q=mod(t*2.4+j*.31,1), xx=x-113-q*272;
                line([[xx,805+j*89],[xx+86,805+j*89]],'#ffefaa70',8);
            }
        }else if(a==='switch'||a==='burst'||a==='gap'){
            const stop=a==='switch',replay=a==='gap';
            const beat=replay?.45:2.35, go=replay?1.05:3.09;
            const lean=stop?0:smooth((t-beat+.36)/.57)*(1-smooth((t-go)/.49));
            const approach=stop?1-(1-clamp(t/2.55))**2:1;
            const x=151+127*approach-41*lean;
            const rush=stop?0:Math.max(0,t-go);
            const d=stop?step*5*approach:(replay?270:604)*(rush-.24*(1-Math.exp(-rush/.24)));
            const run=stop?1-smooth((t-1.94)/.62):smooth(rush/.29);
            const s=replay?1.48:1.32,y=1313;
            const camera=Math.max(0,d*s-296)*.96;
            park(135+camera+(stop?d*s-127*approach:step*5*1.32-127),time,y,s);
            const defenderX=839+500*(1-approach)-93*lean-camera;
            const follow=smooth((rush-(replay?1.38:.66))/.62);
            player(defenderX+follow*72,1114,1.14,t,{dir:-1,rival:true,look:17-34*follow,
                stance:approach*.56+lean*.44,lean:47*lean-25*follow,tilt:.16*lean-.22*follow,shock:follow>.24});
            const px=x+d*s-camera;
            dribble(px,y+lean*25,s,t,d,1,run,{stance:(1-run)*(.33+lean*.67),lean:-33*lean,tilt:-.14*lean});
            if(rush>0&&rush<.36)grassKick(px-55,y,s,rush/.36);
        }else if(a==='balance'||a==='touch'){
            // Alternating inside-foot touches. When the ball reaches a boot it reverses.
            const cut=a==='touch', depart=cut?smooth((t-1.64)/.38):0;
            const q=cut?Math.min(2,t/.82):t/.95+.5;
            const shift=cos(q*PI), sink=abs(shift);
            const d=cut?Math.max(0,t-1.64)*450*depart:0;
            const x=491+shift*59-214*depart,s=1.82,y=1326;
            park(431+s*d+214*depart,time,y,s);
            if(depart>0){
                dribble(x,y+26*(1-depart),s,t,d,1,depart,{stance:1-depart,lean:23*(1-depart)});
            }else{
                const offset=shift*118;
                const legs={};
                for(const k of [-1,1]){
                    const tap=Math.max(0,k*shift)**3;
                    legs[k]=[k*(72+12*tap),-11-23*tap];
                }
                player(x,y,s,t,{stance:.45+.55*sink,lean:shift*30,look:shift*18,tilt:.16*shift,feet:legs});
                football(x+s*offset,y+26,s,offset+shift*34,7*(1-sink));
            }
        }else if(a==='cut'){
            const zoom=smooth((t-.78)/.88);
            const s=1.93+2.66*zoom,d=step*(t/.57+.11);
            park(d*s,time,1350,s);
            dribble(344-164*zoom,1350,s,t,d);
        }else if(a==='test'){
            const drive=clamp(t/2.8);
            const d=step*7*(1-(1-drive)**1.55);
            const s=1.37,x=252+38*drive,y=1310;
            const wind=smooth((t-2.74)/.45)*(1-smooth((t-3.19)/.23));
            const kick=smooth((t-3.19)/.23)*(1-smooth((t-3.75)/.69));
            const flight=clamp((t-3.32)/.61);
            const rebound=clamp((t-3.93)/.89);
            park(d*s,time,y,s);
            const post=758+(step*7-d)*s;
            goal(post,y,1.16,sin(rebound*PI*4)*Math.exp(-rebound*3));
            const run=1-smooth((t-2.28)/.51);
            if(t<2.8)dribble(x,y,s,t,d,1,run);
            else{
                player(x,y,s,t,{wind,shot:kick,lean:-28*wind+32*kick,tilt:-.13*wind,stance:.32*wind});
                const bx=mix(x+120*s,910,flight)-rebound*110;
                football(bx,y,s,d+(bx-x)/s,158*flight+4*flight*(1-flight)*71-158*rebound**2);
            }
        }else{
            park(709,time,1310,1.69);
            const hop=abs(sin(t*4.3))*Math.exp(-t*.5);
            oval(486,1321,178,26,'#18493650');
            player(486,1312-hop*90,1.65,t,{cheer:true});
            football(797,1318,1.77,0);
            for(let j=0;j<94;j++){
                const x=mod(211*j+64*sin(j+t*3),1080),y=mod(449*j+t*488,1890);
                if(abs(x-503)<202&&y>480&&y<1310)continue;
                c.save();c.translate(x,y);c.rotate(j+t*4);
                rect(-6,-13,12,26,[gold,ivory,'#f86858','#6affcb'][j%4]);c.restore();
            }
        }
    };
}
module.exports={makePitch};
