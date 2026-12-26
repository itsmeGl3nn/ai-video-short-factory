// Football caricatures. Local coordinates are relative to the planted boots.
export function tunnelMatch(c, ball, captions) {
    const {sin,cos,PI,abs,sqrt,hypot,max,min,floor}=Math;
    const clamp=x=>min(1,max(0,x)), ease=x=>.5-.5*cos(PI*clamp(x));
    const mix=(a,b,q)=>a+(b-a)*q, wrap=(x,n)=>x-n*floor(x/n);
    const ink='#15141e', paper='#fff6e2', gold='#ffcd50', cyan='#6bffe2';
    const red=['#dc2027','#851327','#faf4ea','#191826','#ee3543'];
    const sprint=['#dd1d30','#88102b','#184c47','#b8122b','#f8db5c'];
    const stripes=['#fffaf0','#b7b8bb','#faf7ee','#faf7ee','#ff7347'];
    const yellow=['#ffce29','#da7f21','#133489','#1848a2','#ffe264'];
    const aqua=['#1fdfc6','#007582','#142445','#f4f6e8','#ff754b'];
    const violet=['#ae65fc','#6328b0','#2c1e4a','#582ea0','#fff5bf'];
    function rect(x,y,w,h,f){c.fillStyle=f;c.fillRect(x,y,w,h)}
    function paint(f,w=0,edge=ink){
        if(f){c.fillStyle=f;c.fill()}
        if(w){c.lineWidth=w;c.strokeStyle=edge;c.stroke()}
    }
    function oval(x,y,w,h,f,l=0,edge){c.beginPath();c.ellipse(x,y,w,h,0,0,2*PI);paint(f,l,edge)}
    function path(d,f,w=0,edge=ink){
        const p=new Path2D(d);
        if(f){c.fillStyle=f;c.fill(p)}
        if(w){c.lineWidth=w;c.strokeStyle=edge;c.stroke(p)}
    }
    function line(x,y,X,Y,w,col=ink){c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);paint(null,w,col)}
    function grad(y,r,...cols){
        const g=c.createLinearGradient(0,y,0,r);
        cols.forEach((v,i)=>g.addColorStop(i/(cols.length-1),v));return g;
    }
    function type(str,x,y,size,col,width,weight=0,font='Impact'){
        c.font=size+'px '+font+', sans-serif';c.textAlign='center';c.textBaseline='middle';
        if(weight){c.strokeStyle=ink;c.lineWidth=weight;c.strokeText(str,x,y+3,width)}
        c.fillStyle=col;c.fillText(str,x,y,width);
    }
    function local(x,y,s,rot,draw){
        c.save();c.translate(x,y);c.scale(s,s);c.rotate(rot);draw();c.restore();
    }
    function face(kit,t,mood,gaze){
        const curl=kit===aqua, def=kit===violet, hero=!curl&&!def;
        const skin=def?'#a96043':curl?'#c17b4c':'#e89d70';
        const light=def?'#cd8056':curl?'#f1b47d':'#ffcca0';
        const grin=mood==='grin',shock=mood==='shock';
        for(const k of [-1,1]){
            oval(k*62,4,12,18,skin,3);oval(k*64,5,5,9,'#78343091');
        }
        path('M-62 -38 Q-46 -80 6 -69 Q67 -65 65 -16 L61 22 Q60 47 24 65 Q3 73 -17 66 Q-54 52 -60 26Z',skin,4);
        path('M-53 -35 Q-16 -61 42 -50 Q64 -20 50 22 Q38 50 10 51 Q-30 52 -47 25Z',light);
        path('M-48 17 Q-34 9 -24 23 L-43 28 M31 18 Q47 12 51 22 L32 28','#d44a343c');
        if(hero){
            path('M-61 -7 L-68 -41 Q-66 -68 -48 -74 L-57 -84 L-25 -79 Q-7 -98 21 -91 L41 -103 L36 -91 Q57 -91 71 -66 L62 -69 Q76 -54 61 -9 L52 -38 Q43 -50 18 -47 Q-10 -42 -32 -56 L-51 -43Z','#261e24',4);
            path('M-54 -59 Q-16 -97 39 -86 Q2 -81 -19 -66 Q16 -80 53 -74 Q26 -74 11 -62 L41 -64 Q9 -48 -35 -63 L-58 -46Z','#473539');
            for(let j=0;j<4;j++)path('M'+(-48+j*7)+' -59 q26 -24 59 -25',null,1.2,'#a8867066');
            for(const side of [-1,1])for(let j=0;j<5;j++)line(57*side,-30+j*3,63*side,-34+j*3,1.3,'#664737');
            for(let j=0;j<46;j++){
                const x=(j*37%97)-48,y=61-.012*x*x-(j%4)*2.3;
                line(x,y,x+1,y-1.9,1.2,'#693c34bb');
            }
        } else if(curl){
            for(let j=0;j<11;j++){
                const a=PI+.309*j;
                oval(56*cos(a),-21+42*sin(a),19+cos(j*5)*3,20,'#34242a',3);
            }
            for(let j=0;j<10;j++)oval(-50+j*11,-37-19*sin(PI*j/9),16,14,'#34242a');
            for(let j=0;j<8;j++)path('M'+(-65+j*16)+' '+(-31-35*sin(PI*j/7))+' q3 -11 14 -6',null,3,'#71514a');
        }else{
            path('M-63 -10 L-67 -48 L-49 -74 L50 -72 L65 -46 L62 -10 L49 -39 Q0 -56 -48 -39Z','#211b2c',4);
            path('M-64 -43 Q-3 -59 64 -43 L62 -26 Q0 -41 -62 -26Z',kit[0],3);
        }
        c.save();c.translate(gaze*10,1);
        const blink=wrap(t+.32,3.14)<.096;
        for(const k of [-1,1]){
            c.save();c.scale(k,1);
            const brow=shock?-14:grin?3:0;
            line(9,-9+brow,37,-20+brow,7);
            line(37,-20+brow,45,-17+brow,3.3);
            if(grin||blink)path('M12 6 Q26 -9 41 4',null,4.7);
            else {
                oval(26,3,14,shock?17:10,'#fff9e8',2.6);
                oval(26+gaze*k*6,3,6,shock?7:9,ink);oval(24+gaze*k*6,0,2,2,'white');
            }
            c.restore();
        }
        path('M2 6 l-5 10 8 1',null,2.2,'#874231');
        if(grin){
            path('M-44 19 Q0 35 44 19 Q37 55 2 55 Q-35 54 -44 19Z','#fffdf0',4);
            path('M-38 32 Q2 44 38 32',null,1.5,'#946b60');
            for(let j=-3;j<=3;j++)line(j*9,36-j*j*.47,j*9,39-j*j*.47,1,'#b7a398');
        } else if(shock)oval(3,37,12,14,'#622132',4);
        else {path('M-23 35 Q-3 25 26 34 L23 42 Q-2 37 -21 43Z',paper,3);line(-7,33,-7,38,1)}
        c.restore();
    }
    function boot(x,y,side,kit,rot){
        local(x,y,1,rot,()=>{
            c.scale(side,1);
            for(const u of [-12,-3,16,30])rect(u,-6,6,6,ink);
            path('M-17 -26 L8 -24 Q15 -18 34 -15 Q44 -14 40 -5 Q9 -1 -16 -5 Q-20 -9 -17 -26Z',kit[4],3.2);
            path('M-14 -21 L1 -12 L27 -13 L-1 -7Z',ink);
            line(-15,-6,36,-6,2.5,ink);
            for(let j=0;j<3;j++)line(7+5*j,-21+2*j,4+5*j,-16+2*j,2,paper);
        });
    }
    function player(x,y,s,t,kit,o={}){
        const {dir=1,run=0,d=0,crouch=0,lift=0,reach=0,kick=0,wind=0,
            lean=0,tilt=0,pose='focus',look=0,arms=0}=o;
        const short=kit===aqua, rival=kit===violet, long=kit===red;
        const skin=rival?'#ae6548':short?'#df945e':'#f0ae7e';
        const stride=short?328:506,q=d/stride;
        const hip=-(short?179:194)+crouch*42+run*12*cos(4*PI*q)+2*sin(4*t)-lift;
        const chest=short?109:126;
        const sway=lean+run*(short?33:44);
        local(x,y,s,0,()=>{
            c.scale(dir,1);
            oval(0,1,109-lift*.24,12,'#07162b60');oval(0,0,68-lift*.17,6,'#07162b62');
            for(const k of [-1,1]){
                const v=wrap(q+(k>0?.5:0),1), contact=short?.36:.27;
                const swing=clamp((v-contact)/(1-contact)), pull=sin(PI*swing);
                let fx=mix(k*(43+24*crouch),stride*contact*(v<=contact?.5-v/contact:ease(swing)-.5),run);
                let fy=-19-lift-run*(short?58:92)*pull**1.6;
                if(k===1){fx+=101*kick-153*wind+74*reach;fy-=103*kick+61*wind+20*reach}
                if(o.feet){[fx,fy]=o.feet[k>0?1:0]}
                const hx=k*22,dx=fx-hx,dy=fy-hip,r=hypot(dx,dy);
                const free=clamp(run+abs(crouch)+lift/120+kick+wind+reach);
                const bend=mix(k,1,clamp(run*2))*mix(.07,.78,free)*sqrt(max(0,(short?88:96)**2-r*r/4))/max(1,r);
                const nx=hx+dx/2+dy*bend,ny=hip+dy/2-dx*bend;
                line(hx,hip,nx,ny,30);line(hx,hip,nx,ny,22,skin);
                line(nx,ny,fx,fy,20);line(nx,ny,fx,fy,13,skin);
                oval(nx,ny,13,13,skin,2.5);
                const sx=mix(nx,fx,.22),sy=mix(ny,fy,.22);
                line(sx,sy,fx,fy,23);line(sx,sy,fx,fy,17,kit[3]);
                line(sx,sy,mix(nx,fx,.31),mix(ny,fy,.31),18,kit[0]);
                line(sx-5,sy+7,fx-4,fy-8,2,'#ffffff55');
                boot(fx,fy+19,run>.2||k===1?1:-1,kit,run*pull*(.51+.72*cos(PI*swing))-.6*kick*(k===1)+wind*(k===1));
            }
            const bob=run*sin(2*PI*q),width=51-16*run;
            function arm(k){
                const ax=sway+width*k*.86,ay=hip-chest+19;
                const a=k*(.22+arms*1.06)+bob*k*1.05-.26*run;
                const b=k*(.05+arms*2.23)+bob*k*1.28+run*1.15;
                const ex=ax+sin(a)*73,ey=ay+cos(a)*73;
                const wx=ex+sin(b)*68,wy=ey+cos(b)*68;
                line(ax,ay,ex,ey,long?27:13);line(ex,ey,wx,wy,long?22:12);
                if(long){line(ax,ay,ex,ey,20,kit[1]);line(ex,ey,wx,wy,15,kit[0]);line(ex-3,ey,wx-3,wy,3,'#ff6257')}
                line(ax,ay,mix(ax,ex,.56),mix(ay,ey,.56),38);
                line(ax,ay,mix(ax,ex,.54),mix(ay,ey,.54),31,kit[0]);
                line(mix(ax,ex,.52),mix(ay,ey,.52),mix(ax,ex,.58),mix(ay,ey,.58),30,kit[1]);
                local(wx,wy,1,-b,()=>{
                    c.scale(k,1);
                    path('M-8 -4 Q-19 6 -14 15 L-8 11 Q-5 30 4 25 Q14 20 9 -2Z',skin,3);
                    line(0,16,1,22,1.3,'#ae5e42');
                });
            }
            arm(1);
            path('M-48 '+(hip-8)+' l-11 71 49 4 10 -30 10 30 49 -4 -13 -71Z',kit[2],4);
            path('M-50 '+(hip+3)+' l-6 53 12 -5 6 -43 36 10 38 -12 15 49 6 -1 -13 -54Z','#20152630');
            if(!short&&!rival)type('7',34,hip+37,35,kit===red||kit===stripes?ink:paper,25);
            const H=hip-chest;
            local(0,hip,1,Math.atan2(sway,chest),()=>{
                c.scale(1-.22*run,1);
                path('M-49 -117 Q-26 -134 0 -129 Q36 -130 49 -117 L42 -66 L53 4 Q0 15 -53 4 L-43 -72Z',kit[0],4);
                if(kit===stripes)for(const u of [-33,0,33])rect(u-9,-118,18,123,ink);
                if(short)path('M-45 -104 L45 -80 L44 -59 L-42 -83Z','#fdffed');
                path('M-47 -112 L-29 -96 L-39 -47 L-16 -53 L-36 -34 L-38 -12 L38 -6 L20 -17 L41 -14 L32 -72 L46 -101 L41 -62 L51 3 Q0 13 -51 3 L-42 -73Z','#1e0c2355');
                path('M-36 -111 L-23 -115 L-31 -78Z M38 -28 L22 -25 L32 -31Z','#ffffff55');
                oval(0,-125,20,10,ink);oval(0,-128,14,11,skin);
                if(long){
                    rect(-30,-79,60,29,'#fff5e7');rect(-28,-77,56,25,kit[1]);
                    type('AIG',0,-63,24,paper,50,0,'Georgia');
                }else if(!short&&!rival)type('7',0,-60,55,kit===yellow?'#132d72':paper,44,2);
                path('M21 -104 l15 0 -1 13 -7 5 -7 -5Z',gold,1.5);
                line(24,-100,32,-100,2,kit[1]);line(-31,-97,-21,-97,3,paper);
            });
            line(sway,H,sway,H-27,22,ink);line(sway,H,sway,H-27,16,skin);
            arm(-1);
            local(sway*1.3,H-75,1,tilt+run*.13+sin(t*4)*.017,()=>face(kit,t,pose,look+run*.9));
        });
    }

    // Locker room with light from the open tunnel spilling onto the floor.
    function tunnel(t){
        rect(0,0,1080,1920,grad(0,1920,'#0e1d2b','#49585c','#171929'));
        for(const k of [-1,1]){
            local(540,0,1,0,()=>{
                c.scale(k,1);
                for(let i=0;i<2;i++){
                    const a=335+126*i;
                    rect(a,351,121,910,'#152733');rect(a+6,357,107,897,'#304252');
                    for(let j=0;j<5;j++)rect(a+20,403+j*13,75,6,'#112331');
                    rect(a+18,752,9,70,'#869187');
                }
                rect(366,1204,24,229,ink);rect(500,1204,24,293,ink);
                path('M337 1165 L541 1205 L541 1277 L337 1210Z','#815039',8);
                path('M337 1165 L541 1190 L541 1225 L337 1187Z','#da9759',5);
                for(let j=0;j<4;j++)line(156*j,1330,361*j,1920,3,'#aaa89f3b');
            });
        }
        rect(198,254,684,1084,'#192330');rect(213,269,654,1053,'#ecc486');
        rect(230,284,620,1038,grad(286,1320,'#eaca8c','#fff3bb','#fffef0'));
        for(let j=0;j<7;j++)line(230,322+j*139,850,322+j*139,3,'#76522926');
        for(const k of [-1,1]){
            local(540,0,1,0,()=>{
                c.scale(k,1);
                const edge=mix(6,408,ease(t/.78)), push=159*ease(t/.78);
                path('M310 284 L'+edge+' '+(284-push*.56)+' L'+edge+' '+(1322+push)+' L310 1322Z','#805438',7);
                line(edge,284-push*.56,edge,1322+push,11,'#be8654');
                oval(edge+(.5*(310-edge)),816,13,18,'#eed185',4);
            });
        }
        path('M230 1322 L850 1322 L1080 1890 L1080 1920 L0 1920 L0 1890Z',grad(1322,1920,'#fff8baca','#fff5bd05'));
        const halo=c.createRadialGradient(540,733,170,540,733,632);
        halo.addColorStop(0,'#fff5aeaa');halo.addColorStop(1,'#ffb34600');rect(0,0,1080,1500,halo);
        for(let j=0;j<48;j++)oval(wrap(137*j+sin(t+j)*34,1080),wrap(j*97-47*t,1580),3,3,'#ffefbb82');
    }
    function stadium(cam,t){
        rect(0,0,1080,1920,grad(0,1130,'#071224','#172950','#586680'));
        for(let j=0;j<5;j++){
            const x=wrap(j*457-cam*.05,2285)-304;
            path('M'+x+' 347 l-445 703 812 0 -214 -703Z','#a4e5ff0b');
            rect(x-15,280,203,67,'#40536c');
            for(let m=0;m<18;m++)oval(x+(m%9)*21,298+floor(m/9)*27,8,10,'#fffdea');
            const light=c.createRadialGradient(x+80,310,20,x+80,310,250);
            light.addColorStop(0,'#c5faff80');light.addColorStop(1,'#99dfff00');
            rect(x-175,60,500,500,light);
        }
        for(let j=0;j<2;j++){
            const y=525+j*224,shift=cam*(.1+j*.09);
            rect(0,y-16,1080,222,'#101b30');
            for(let n=0;n<239;n++){
                const i=n%48, seed=n+floor(shift/24);
                const x=i*24-wrap(shift,24), h=y+19+floor(n/48)*38+5*sin(seed*25.6+t*4);
                const color=['#8c7585','#d1ab8b','#ce4946','#f4dbba','#447fb4','#8b96ae','#ffcb71'][wrap(seed*13+floor(seed/8),7)];
                oval(x,h,9,10,color);rect(x-11,h+11,22,20,color);
                if(wrap(seed,33)===0){line(x-5,h,x-19,h-18,6,color);line(x+6,h,x+17,h-23,6,color)}
            }
            rect(0,y-12,1080,214,'#0b112780');
            rect(0,y+185,1080,29,'#091126');rect(0,y+186,1080,5,j?cyan:gold);
        }
        rect(0,967,1080,80,'#192958');
        for(let i=0;i<8;i++){
            const x=i*204-wrap(cam*.36,204);
            path('M'+x+' 981 l-38 49 142 0 38 -49Z',i%2?'#7566ef':'#2fbac3');
        }
        rect(0,1045,1080,875,grad(1045,1920,'#68bf88','#268163','#0b3440'));
        const at=(x,y)=>540+(x-540)*(y-840)/530;
        for(let j=-5;j<7;j++){
            const x=j*700-wrap(cam,700);
            path('M'+at(x,1045)+' 1045 L'+at(x+350,1045)+' 1045 L'+at(x+350,1920)+' 1920 L'+at(x,1920)+' 1920Z','#002f411c');
        }
        for(let j=0;j<164;j++){
            const y=1065+wrap(j*173,840),x=wrap(j*269-cam*(y-840)/530,1110);
            line(x,y,x+6,y-3,3,'#c9ef9940');
        }
        rect(0,1050,1080,6,paper);rect(0,1660,1080,13,'#edffd7b8');
        let x=wrap(1696-cam,3000)-960;
        line(at(x,1045),1045,at(x,1920),1920,11,'#efffeeab');
    }
    function net(x,y,wave){
        local(x,y,1,0,()=>{
            const f=195+wave;
            path('M0 0 L0 -518 L'+f+' -454 L'+(f+47)+' 0Z','#f6fff733');
            for(let j=0;j<=9;j++)line(0,-518+j*57.5,f+47*j/9,-454+j*50.4,3,'#fffdebcc');
            for(let j=0;j<=5;j++)line(f*j/5,-518+j*12.8,(f+47)*j/5,0,3,'#fffdebcc');
            for(const [w,col] of [[22,ink],[13,paper]])path('M0 0 L0 -518 L'+f+' -454 L'+(f+47)+' 0',null,w,col);
        });
    }
    function sparks(x,y,q){
        if(q<0||q>=1)return;
        for(let j=0;j<10;j++){
            const a=j*.628,r=72+q*98;
            line(x+cos(a)*r,y+sin(a)*r,x+cos(a)*(r+63*(1-q)),y+sin(a)*(r+63*(1-q)),8*(1-q),gold);
        }
    }
    function roll(x,y,r,q,h=0){
        oval(x,y+1,r*1.05,r*.18,'#08283877');ball(x,y-r-h,r,q);
    }
    function run(t,time,kit,dribble=false,marker=false){
        const small=kit===aqua,s=small?1.88:1.89;
        const v=small?551:824,d=v*(t-.46*(1-Math.exp(-t/.46)));
        const x=(small?305:347)+168*ease(t/2.85),y=1374;
        stadium(d*s-x,time);
        if(marker){
            const f=clamp((t-.69)/1.23);
            player(x+534-d*s+max(0,t-1.33)*781,1176,1.33,time,violet,
                {run:f,d:max(0,t-1.33)*560,pose:'shock',crouch:1-f,look:-1});
        }
        const power=.2+.8*ease(t/.6);
        player(x,y,s,t,kit,{d,run:power,crouch:1-power});
        if(dribble){
            const u=wrap(d/164,1),arc=4*u*(1-u);
            roll(x+s*(131+22*arc),y,68,d/35,arc*26);
        }
        for(let j=0;j<8;j++){
            const u=wrap(t*3.3+j*.351,1),a=x-154-u*376;
            line(a,642+87*j,a+60+u*112,642+87*j,5,'#effaff60');
        }
    }
    function jump(t,time,replay){
        const q=replay?(t<2.15?(t-2.15)*.31:max(0,t-3.05)*.38):t-2.26;
        const s=1.4,h=151*max(0,1-(q/.48)**2),y=1364;
        const load=sin(PI*ease((q+.94)/.46))+sin(PI*ease((q-.48)/.45));
        const nod=ease((q+.21)/.22)*(1-ease((q-.08)/.42));
        const x=321+76*clamp(q/.96+.5);
        stadium(108+53*clamp(q+1),time);
        const back=max(0,q-.62);
        net(839,y,45*sin(back*16)*Math.exp(-4*back));
        player(571,1179,1.14,time,violet,{look:-1,pose:'shock',tilt:-.23,arms:.17,crouch:.25});
        player(x,y,s,q,stripes,{lift:h,lean:nod*31-9,crouch:load,tilt:nod*.26-.12,look:1,arms:.78*h/151,
            feet:[[-45-.5*h,-19-h*1.23],[45+.25*h,-19-h*1.4]]});
        const X=359+118*s,Y=y-574*s;
        const bx=q<0?X-335*q:X+657*min(.62,q)-104*back;
        const by=q<0?Y+138*q+115*q*q:Y+716*min(.62,q)+274*min(.62,q)**2+min(196,326*back+424*back**2);
        if(replay&&abs(q)<.27){
            c.save();c.globalAlpha=1-ease((abs(q)-.11)/.16);
            line(X,Y,734,Y,6,gold);line(734,Y,734,y,6,gold);
            for(let i=0;i<=10;i++)line(734,Y+i*(y-Y)/10,734-(i%5?20:55),Y+i*(y-Y)/10,6,paper);
            c.restore();
        }
        ball(bx,by,55,q*(q<0?-4:8));sparks(X,Y,abs(q)*5);
    }
    function shot(t,time,kit){
        const s=1.62,y=1370,x=311;
        const a=t-2.65,wind=ease((a+.74)/.56)*(1-ease((a+.18)/.18));
        const kick=ease((a+.18)/.25)*(1-ease((a-.25)/.54)),land=clamp((a-.48)/.8);
        stadium(70,time);net(805,y,42*sin(land*12)*Math.exp(-3*land));
        const goal=ease((a-.42)/.52);
        player(x,y,s,t,kit,{kick,wind,lean:-20*kick,arms:.4*wind+.86*goal,pose:goal>.4?'grin':'focus',look:1,lift:sin(PI*goal)*61});
        const flight=clamp(a/.48);
        const bx=a<0?527-141*a:527+427*flight-land*87;
        const by=a<0?1233+109*a+175*a*a-627*max(0,-a-1.16):1233-233*flight-201*flight*(1-flight)+land*land*312;
        oval(bx,y,60,10,'#0b302c66');ball(bx,by,58,t*6+flight*4);
        sparks(527,1233,a*4);
    }

    function duel(t,time){
        const a=clamp(t/3),rise=1-(1-a)**2;
        const d=4*164*rise,side=ease((t-4.6)/.85)*(1-ease((t-6.02)/.39));
        const wrong=ease((t-5.22)/.9),go=max(0,t-6.32);
        const rush=446*(go-.21*(1-Math.exp(-go/.21)));
        const pan=max(0,rush*1.8-423);
        const x=176+96*rise-56*side+1.8*rush-pan;
        stadium(d*1.8+pan,time);
        player(1245-435*rise-162*wrong-pan,1215+61*wrong,1.57,time,violet,{
            dir:-1,lean:9+63*wrong,crouch:.4*rise+.6*wrong,reach:wrong,arms:.64*wrong,
            pose:t>6.27?'shock':'grin',look:t>6.55?-1:1,tilt:.22*wrong});
        const sprint=ease(go/.35),power=1-ease((t-2.33)/.69)+sprint;
        player(x,1374,1.8,time,aqua,{run:power,d:d+rush,lean:-35*side,tilt:-.27*side,
            crouch:(1-power)*(.34+side*.66),look:1-side*2,arms:side*.34});
        const u=wrap((d+rush)/164,1),arc=4*u*(1-u);
        roll(x+226+arc*36+side*36,1374,64,(d+rush)/36,arc*27);
    }
    function footwork(t,time,close){
        const zoom=close?1+1.64*ease(t/1.25):1;
        const p=t*(close?PI/.57:PI/.95)-PI/2;
        const shift=cos(p),x=513+79*shift,y=1370;
        c.save();c.translate(522-313*shift*(zoom-1),y);c.scale(zoom,zoom);c.translate(-513,-y);
        stadium(267,time);
        for(const k of [-1,1]){
            const cx=513+k*364;
            path('M'+cx+' 1180 l-38 112 76 0Z','#ff5b23',4);
            rect(cx-46,1287,92,12,ink);rect(cx-21,1234,42,12,paper);
        }
        player(x,y,1.95,t,aqua,{lean:31*shift,tilt:.29*shift,crouch:.44+.54*abs(shift),
            arms:.42,look:shift,feet:[[-85,-19-31*max(0,-shift)**5],[85,-19-31*max(0,shift)**5]]});
        roll(x+shift*234,y+14,69,shift*4.2,14*(1-abs(shift)));c.restore();
    }
    function headline(top,lower){
        rect(0,0,1080,442,grad(0,442,'#071021e8','#07102100'));
        type(top,514,156,85,paper,854,11);
        type(lower,514,269,114,gold,909,14);
    }
    function pursuit(t,time){
        const d=824*t, x=275+364*ease(t/3.65);
        stadium(d*1.84-x,time);
        player(781-t*169,1193,1.45,t,violet,{run:1,d:703*t,pose:t>1.6?'shock':'focus'});
        player(x,1374,1.84,t,sprint,{run:1,d});
        const u=wrap(t/.65,1);
        roll(x+228,1374,58,d/31,38*4*u*(1-u));
    }
    function split(t,time){
        // Separate fields fill the portrait frame while leaving room for subtitles.
        for(const top of [true,false]){
            const y=top?116:761;
            c.save();c.beginPath();c.rect(0,y,1080,644);c.clip();
            c.translate(0,y-386);
            const d=t*(top?824:548);
            stadium(d*1.17,time);
            if(top){
                player(573-148*t,925,.95,t,violet,{run:1,d:690*t,pose:'shock'});
                player(325+79*t,995,1.15,t,sprint,{run:1,d});
            }else{
                const x=339+75*sin(3*t);
                player(1049-wrap(475*t,1300),908,.88,t,violet,{dir:-1,crouch:.6,pose:'shock'});
                player(x,995,1.17,t,aqua,{run:1,d,lean:12*cos(t*3)});
                roll(x+161+14*sin(2*PI*d/164),995,43,d/38,10*abs(sin(PI*d/164)));
            }
            c.restore();
            rect(0,y,1080,8,top?gold:cyan);
            type(top?'OPEN SPACE':'TIGHT SPACES',514,y+65,72,top?gold:cyan,750,10);
        }
    }
    return (b,t,time,poster)=>{
        const a=b.action;
        if(a==='ronaldo'||a==='ask'){
            const end=a==='ask',u=end||poster?1:ease(t/1.13);
            tunnel(end||poster?2:t+.32);
            path('M464 1320 L312 1920 H836 L617 1320Z','#11182a48');
            const wave=poster?.72:ease((t-.27)/.8)*.89;
            player(520,1304+71*u,1.49+.49*u,t,red,{pose:t>.3||poster?'grin':'focus',
                arms:wave,tilt:.035*sin(4*t),run:(1-u)*.56,d:485*u});
            if(end){
                roll(794,1377,74,0);
                headline('WHO’S FASTER?','RONALDO OR MESSI?');
            }else headline('HOW FAST IS','RONALDO?');
        }else if(a==='dash'){
            run(t,time,sprint);
            const progress=ease(t/3.64);
            headline('PORTUGAL v SPAIN',progress===1?'34 km/h':'TOP SPEED');
            rect(151,362,710,15,'#111622');
            rect(151,362,710*progress,15,gold);
            for(let j=0;j<=10;j++)rect(151+71*j,356,5,27,paper);
        }else if(a==='record'){
            run(5+.12*ease(t/.68),time,sprint);
            const p=36*ease(t/.62);
            for(const k of [-1,1])for(const l of [-1,1]){
                const x=540+k*(340-p),y=906+l*(500-p);
                line(x,y,x-60*k,y,9,cyan);line(x,y,x,y-l*60,9,cyan);
            }
            headline('FIFA · TRACAB','JOINT FASTEST');
        }else if(a==='breakaway'){
            pursuit(t,time);headline('OPEN SPACE','GOOD LUCK CATCHING HIM');
        }else if(a==='reaction'){
            stadium(125,time);
            const q=ease((t-1.26)/1.17);
            net(785,1370,26*sin(t*11)*Math.exp(-t*2));
            roll(921-76*ease(t/2),1369,53,3*t,130*abs(sin(t*6))*Math.exp(-t*2));
            player(355+119*q,1368,1.63+.34*q,t,violet,{arms:.85*ease(t/1.2),
                pose:'shock',tilt:-.23+.27*q,look:1-2*ease((t-1)/1.4)});
            if(t>2.5)type('?!',766,586+11*sin(8*t),166,gold,203,13);
            if(t<2.1)headline('BALL CONTACT','REPORTED 2.56 M');
            else headline('HOW DO YOU','DEFEND THAT?');
        }else if(a==='contrast'){
            rect(0,0,1080,1920,'#101527');split(t,time);
        }else if(a==='tunnel'||a==='vote'){
            const vote=a==='vote';
            tunnel(vote?1+t:t+.15);
            if(vote){
                player(283,1365,1.64,t,red,{pose:'grin',look:1,arms:.15+.32*ease(t)});
                player(768,1365,1.75,t,aqua,{pose:t<.94?'focus':'grin',look:-1,arms:.15});
                roll(522,1381,73,t*.25);
                headline('WHO’S FASTER?','MESSI OR RONALDO?');
            } else {
                const u=ease(t/.54);
                const s=1.59+.41*u;
                path('M464 1320 L312 1920 H836 L617 1320Z','#11182a48');
                player(531,1312+58*u,s,t,red,{pose:t>.39?'grin':'focus',arms:.86*ease((t-.45)/.75),tilt:-.04*sin(t*3)});
                headline('WHY MESSI FEELS','FASTER THAN RONALDO');
            }
        }else if(a==='radar'||a==='peak'){
            const hold=a==='peak';
            run(hold?5+.18*ease(t/2):t,time,sprint);
            if(hold)headline('PORTUGAL v SPAIN','TRACAB');
            else headline('FIFA WORLD CUP','34 km/h');
        }else if(a==='leap'||a==='header'){
            jump(t,time,a==='header');
            if(a==='leap')headline('THE HEADER','EXPLOSIVE POWER');
            else headline('JUVENTUS','REPORTED 2.56 M');
        }else if(a==='winner'){
            shot(t,time,yellow);headline('AL NASSR','STILL SCORING');
        }else if(a==='switch'||a==='feint'){
            duel(a==='switch'?t:t+4,time);
            if(b.label==='Why does Messi feel faster?')headline('WHY DOES MESSI','FEEL FASTER?');
            else if(b.label==='Acceleration and agility')headline('ACCELERATION','AND AGILITY');
            else headline(a==='switch'?'THE DEFENDER':'THE FEINT',a==='switch'?'YOU’VE GOT THIS…':t<2.25?'WATCH THE SHOULDER':'WRONG WAY!');
        }else if(a==='gap'){
            run(t,time,aqua,true,true);headline('ACCELERATION','QUICK FIRST STEPS');
        }else if(a==='balance'||a==='cut'){
            footwork(t,time,a==='cut');
            if(a==='balance')headline('SHARP TURNS','LOW CENTER OF GRAVITY');
            else if(t<.86){c.save();c.globalAlpha=1-ease((t-.42)/.44);headline('CLOSE CONTROL','WATCH THE TOUCHES');c.restore()}
        }else if(a==='test'){
            if(t<1.45)run(1.1+t,time,sprint);
            else if(t<2.76)run(t-1.45,time,aqua,true);
            else shot(t-1.98,time,aqua);
            headline('WHAT MATTERS MORE?',t<1.45?'TOP SPEED':t<2.76?'ACCELERATION':'BALL CONTROL');
        }
        if(!poster)captions(b,time);
    };
}

