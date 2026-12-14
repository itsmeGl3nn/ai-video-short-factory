import {art,cast,ink,cream,mint,yellow,red} from './cast';

export function draw(c,props,frame){
    const {box,oval,path,line,text,local,person}=art(c);
    const {sin,cos,PI,exp,max,min}=Math;
    const time=frame/30;
    const {sheet,beats,words}=props;
    function star(x,y,r,col=yellow){
        path([[x,y-r],[x+r*.11,y-r*.12,x+r,y],[x+r*.11,y+r*.12,x,y+r],[x-r*.11,y+r*.12,x-r,y],[x-r*.11,y-r*.12,x,y-r]],col,6);
    }
    if(sheet){
        const style=cast[sheet],k=Object.keys(cast).indexOf(sheet);
        const moods=[['sly','shock','pleased'],['sly','teach','pleased'],['sly','smile','shock']][k];
        const names=[['SMUG','ALARMED','INFORMED'],['AMUSED','TEACHING','SATISFIED'],['CONFIDENT','COLLECTING','EXPOSED']][k];
        box(0,0,1920,1080,0,cream);
        box(0,0,1920,156,0,ink);
        text(sheet.toUpperCase(),294,86,98,style.shirt,506);
        text('FREE CHECKING    /    CAST   0'+(k+1),1320,81,47,cream,911);
        box(44,196,513,835,48,style.shirt);
        oval(301,973,188,27,'#28153844');
        person(sheet,302,k===2?435:407,k===2?.796:.73,1,moods[0],0,'talk');
        for(let i=0;i<3;i++){
            const x=809+427*i;
            oval(x,477,190,192,'#ffdfad');
            person(sheet,x,479,.88,1,moods[i],i===1?.8:0,'talk',0,0,true);
            text(names[i],x,722,48,ink,359);
        }
        line([[630,795],[1840,795]],5);
        text(['26  /  Teal hoodie, dark denim, white sneakers','28  /  Round glasses, mustard cardigan, navy pants','Slick hair, purple suit, gold tie, compact build'][k],1230,861,40,ink,1190,0,'Arial');
        Object.values(style).forEach((color,i)=>{box(638+174*i,933,156,65,18,color,4)});
        return;
    }
    const index=beats.findIndex(b=>time<b.end_s),b=beats[index],t=time-b.start_s,u=t/b.seconds;
    const ease=x=>1-(1-min(1,max(0,x)))**3;
    const cue=words.filter(w=>w.id===b.id);
    const current=cue.findLastIndex(w=>time>=w.start_s);
    const word=cue[current],ph=word?time-word.start_s:0;
    const mouth=word&&time<word.end_s?(.2+.78*Math.abs(sin(17*ph+.1)))*min(1,(word.end_s-time)*32):0;
    const speech=(x,y,s,mood,pose='talk',dir=0,angle=0)=>person(b.speaker,x,y,s,time,mood,mouth,pose,dir,angle);
    function banner(str,col=yellow,y=250){
        local(513,y+21*exp(-8*t)*cos(t*16),.96,-.035,()=>{
            c.font='100px Impact';
            const w=min(842,c.measureText(str).width+98);
            box(-w/2+9,-67,w,151,24,ink);
            box(-w/2,-79,w,151,24,col,10);
            text(str,0,2,100,ink,w-70);
        });
    }
    function apartment(){
        box(0,0,1080,1920,0,'#ffc279');
        box(-80,279,521,772,22,cream,11);
        box(-30,317,432,697,4,'#73d2f4',9);
        oval(184+sin(time)*9,477,102,102,'#fff0a0');
        for(let j=0;j<5;j++){
            const x=-39+87*j,h=213+67*cos(4*j);
            box(x,1014-h,83,h,4,j%2?'#af98ce':'#7973b0',6);
            for(let k=0;k<3;k++)box(x+22,1043-h+45*k,32,21,2,'#e5dcf9');
        }
        box(-12,607,426,27,2,cream,7);
        box(224,312,26,709,5,cream,7);
        box(-20,1012,490,42,12,cream,8);
        box(796,387,355,407,8,ink,6);
        box(818,408,308,367,3,cream);
        box(846,438,280,303,0,'#ec6a69');
        oval(970,537,61,61,yellow);
        path([[846,666],[951,550],[1110,684],[1110,742],[846,742]],'#653f8a');
        path([[846,721],[1027,586],[1120,728],[1120,742],[846,742]],'#1d8d90');
        for(let j=-2;j<=2;j++)oval(960+sin(j*.52)*118,966-cos(j*.52)*82,48,135,j%2?'#23987f':'#76c371',8,j*.62);
        box(870,998,192,193,17,'#da6241',10);
        box(-19,1087,1130,785,102,'#ca5d5c',12);
        box(-20,1245,1140,642,100,'#f88069',10);
        line([[171,1202],[171,1798]],8,'#bc4748');
        line([[885,1202],[885,1798]],8,'#bc4748');
        box(-20,1586,1130,386,0,'#a64942',12);
        box(-20,1587,1130,137,6,'#f79a51',10);
    }
    function burst(bg,ray){
        box(0,0,1080,1920,0,bg);
        local(520,852,1,.05*time,()=>{
            for(let i=0;i<19;i++){
                c.rotate(2*PI/19);
                path([[0,0],[1450,-104],[1450,93]],ray);
            }
        });
    }
    function taco(x,y,s,angle,bites){
        local(x,y,s,angle,()=>{
            c.save();
            c.beginPath();c.rect(-400,-270,770,560);
            for(let i=0;i<bites;i++){
                const f=i===0?1:-1;
                c.moveTo(224*f+105,-79);c.arc(224*f,-79,105,0,-2*PI,true);
            }
            c.clip('evenodd');
            path([[-282,60],[-270,-226,0,-200],[242,-190,277,83],[273,137],[-276,132]],'#e99019',12);
            for(let j=0;j<13;j++){
                const v=-244+j*40;
                oval(v,-138+.0025*v*v,47,48,j%2?'#66b84e':'#a0db51',7);
            }
            for(let j=0;j<7;j++){
                const v=-211+j*68;
                local(v,-123+.002*v*v,1,j*.86,()=>box(-21,-22,50,50,8,'#ef4738',6));
            }
            path([[-278,123],[-282,-106,-64,-106],[192,-136,268,64],[290,125,243,133],[-244,148,-278,123]],yellow,12);
            path([[-236,117],[142,109,228,57],[264,74,252,118]],'#f7a329');
            for(let i=0;i<17;i++)oval(sin(i*13)*174,23+sin(i*5)*65,7,6,'#da761d');
            c.restore();
        });
    }
    function laptop(x,y,s=1){
        local(x,y,s,0,()=>{
            box(-343,-159,686,386,30,'#868ccd',12);
            box(-319,-136,639,333,22,'#b5befc');
            box(-399,209,798,41,19,cream,10);
            oval(0,24,51,51,ink);text('$',0,29,72,mint);
        });
    }
    function note(x,y,s,title,detail,color,angle=0){
        local(x,y,s,angle,()=>{
            box(-345,-113,720,272,27,ink);
            box(-359,-127,720,272,27,cream,11);
            box(-334,-106,667,83,14,color);
            text(title,0,-59,60,ink,621);
            text(detail,0,61,85,ink,627);
        });
    }
    function atm(x,y,s,yes=false){
        local(x,y,s,0,()=>{
            box(-267,-303,534,791,53,'#44507b',13);
            box(-244,-280,487,737,45,'#6976ad',6);
            box(-193,-369,386,121,30,mint,12);
            text('ATM',0,-303,97,ink);
            box(-203,-204,406,292,22,ink,9);
            text(yes?'ACCEPT FEE?':'CASH',0,-123,65,yes?yellow:cream,367);
            if(yes){
                box(-171,-46,158,92,14,red);
                text('NO',-92,3,55,ink);
                box(10,-46,162,92,14,t>=1.83?yellow:mint);
                text('YES',92,3,55,ink);
            }else text('$',0,-4,126,mint);
            box(-184,136,368,63,16,ink);
            if(!yes)box(-114,165,228,112,9,'#8eec96',8);
            for(let k=0;k<6;k++)box(-150+101*(k%3),301+62*Math.floor(k/3),83,47,9,cream,6);
        });
    }
    function street(){
        box(0,0,1080,1920,0,'#7bd9f3');
        oval(849,343,143,143,'#ffe88d');
        for(let j=0;j<5;j++){
            const y=649-97*sin(j*5);
            box(j*219-15,y,216,907,8,'#9399c9',6);
            for(let k=0;k<4;k++)box(j*219+24,y+64+k*122,129,65,5,'#c9d0ff');
        }
        box(-50,1266,1200,900,0,'#9b90a5',11);
        local(199+62*ease(t*2),952,1,0,()=>{
            box(-464,-394,764,662,71,red,15);
            box(-359,-265,558,338,28,ink,9);
            for(let j=0;j<7;j++)box(-404+90*j,-295,90,108,20,j%2?yellow:cream,6);
            text('TACOS',-25,-110,112,cream,417);
            taco(-50,21,.38,-.06,0);
            box(-369,73,606,59,17,cream,9);
            oval(128,261,97,97,ink);oval(128,261,53,53,cream);
        });
    }
    function loss(q,loop=false){
        burst('#f84f5d','#ff7865');
        const pp=loop?0:ease(q*1.45);
        banner('TACO MONEY!');
        person('Dex',510,705+pp*15,1.43+.09*pp,loop?0:q,pp>.18?'shock':'sly',loop?0:mouth,'up');
        const bites=q>.45?1+(q>1.26):0;
        taco(510,1151+17*sin(q*5),1.06,-.09+.05*sin(q*4),bites);
        for(let j=0;j<bites;j++){
            const a=q-(j?1.26:.45);
            if(a<1){
                for(let k=0;k<8;k++)oval(512+(j?-1:1)*(230+175*a)+sin(k)*72*a,1070-410*a+660*a*a+sin(k*6.1)*160*a,10,9,yellow,3);
                text('− $',516+(j?-1:1)*324,1067-291*a,110,cream,207,14);
            }
        }
    }
    function cover(){
        burst('#ef4455','#ff7854');
        local(530,357,1,-.048,()=>{
            text('ONE ATM',0,-109,179,cream,825,24);
            text('TWO FEES?',0,96,212,yellow,940,28);
        });
        person('Mr. Fee',802,918,1.34,1,'sly',0,'rest',-1,.13);
        person('Dex',287,932,1.5,1,'shock',.88,'rest',1,-.13);
        for(const s of [-1,1]){
            local(536+s*373,1464,1,s*.28,()=>{
                box(-104,-114,208,239,17,cream,11);
                text('FEE',0,-53,83,ink,171);
                text('− $',0,58,94,red,171,6);
            });
        }
        atm(520,1620,1);
        star(505,641,55);
        star(628,718,23,cream);
    }
    const revised=beats.at(-1).action==='saved';
    switch(b.action){
    case 'loss': loss(t); break;
    case 'question':
        apartment();banner('HOW IS IT FREE?',mint);
        speech(525,717,1.31+.085*u,'shock','talk',-1);
        note(506,1140,1,'CHECKING','FREE',mint,-.08);
        if(t>1.36)local(768,1258,1,-.12,()=>{box(-148,-65,296,130,25,red,9);text('FEE?!',0,6,87,cream,257,8)});
        break;
    case 'smug':
        apartment();banner('EARLIER…');
        speech(514,661,1.29,'sly','up',0,-.045);
        laptop(520,1210);text('FREE CHECKING',520,1152,68,ink,564);
        if(t>.43)for(const s of [-1,1])star(518+s*326,739,42+11*sin(8*t));
        break;
    case 'interview':
        apartment();banner('HOLD ON.',mint);
        person('Dex',844,817,.96,time,t>.72?'shock':'sly',0,'rest',-1,.05);
        speech(358,730,1.26+.08*u,'sly','point',1,-.08);
        laptop(700,1370,.92);
        break;
    case 'truck':
        street();banner('OUT OF NETWORK');atm(772,928,.88);
        speech(252,1148,1.14,'pleased','point',1,-.12);
        break;
    case 'owner':
        street();banner('ATM OWNER',mint);
        speech(514,678+727*(1-ease(t*2.6)),1.41,'sly','up',0,.06*cos(4*t));
        atm(507,1452,1.18);
        break;
    case 'accept':
        burst('#6c55b2','#8964c8');banner('THE FEE PROMPT');
        atm(506,907,1.28,true);
        speech(167,1278,.84,'sly','rest',1,-.08);
        local(805-154*ease((t-1.36)*2.1),1123-188*ease((t-1.36)*2.1),1,-.42,()=>{
            box(-41,-60,82,229,39,cast.Dex.skin,10);box(-92,88,202,290,62,cast.Dex.skin,10);
            box(-109,315,230,942,39,cast.Dex.shirt,10);
        });break;
    case 'split':
        apartment();banner('WHAT “FREE” MEANS');
        speech(497,648,1.17,'teach','point',0);
        note(396,1000,.74,'MONTHLY SERVICE','NO FEE',mint,-.062);
        note(622+716*(1-ease((t-.9)*2)),1207,.76,'ATM WITHDRAWAL','FEE POSSIBLE',red,.045);
        break;
    case 'bite':
        apartment();banner('CASE CLOSED?',mint);
        speech(515,671,1.4,'sly','point',0);
        box(643,1282-376*ease((t-2.6)*1.35),287,417,16,cream,9);
        text('MORE?',786,1339-376*ease((t-2.6)*1.35),58,ink,253);
        laptop(535,1432,.98);
        taco(473-102*ease((t-2.6)*1.35),1133+12*sin(6*t),.97,-.1,t>=1.46?1:0);
        break;
    case 'reveal':
        if(revised&&t>=2.4){cover();break}
        burst('#ed5266','#ff8765');banner('SECOND BITE?');
        speech(487,668,1.3,'sly','up',0);
        if(t<2.38)taco(513,1119,1.03+.12*ease((t-1.66)*3),.025,t<1.66?1:2);
        else{
            note(515,1119,.98+.09*sin(t*14)*exp(-4*(t-2.38)),'ONE WITHDRAWAL','TWO FEES?',yellow,.03);
            for(const s of [-1,1])star(514+s*326,962,39+12*sin(9*t));
        }break;
    case 'both':
        burst('#6850ac','#8767c0');banner('WHO GOT PAID?');
        speech(515,682,1.26-.16*u,'shock','rest',sin(5*t));
        note(430,986,.8,'FIRST BITE','ATM OWNER',yellow,-.045);
        note(608+732*(1-ease((t-.76)*1.8)),1205,.8,'POSSIBLE SECOND FEE','YOUR BANK',mint,.04);
        break;
    case 'terms':
        apartment();banner('1   CHECK THE TERMS',mint);
        speech(520,666,1.25,'pleased','point',0);
        note(516,1106,1,'BANK FEE SCHEDULE','ATM FEES',yellow,-.045);
        line([[318,1234],[318+395*ease((t-1.1)*3),1215]],14,red);break;
    case 'cancel': {
        apartment();banner('2   READ THE SCREEN',mint);
        speech(495,661,1.29,t<1.8?'shock':'sly','point');
        const hit=cue.at(-1).start_s-b.start_s;
        note(509,1110,1,'ATM FEE NOTICE',t<hit?'CANCEL   /   YES':'CANCELED',t<hit?yellow:mint);
        if(t<hit+.13){
            const y=1380-170*ease((t-hit+.46)*2.2);
            path([[294,y-41],[304,y+58],[328,y+34],[347,y+71],[372,y+58],[353,y+22],[389,y+18]],cream,8);
        }else line([[705,1168],[736,1198],[792,1134]],16,'#008c6a');
        break;
    }
    case 'saved':
    case 'map':
        if(revised&&t>=1.52){
            const q=t-1.52;
            burst('#148478','#17ab94');
            banner('TACO SAVED!');
            speech(510,705,1.43,'pleased','up');
            taco(510,1150+266*(1-ease(q*4)),1.07,-.08,0);
            for(const s of [-1,1]){
                star(510+s*354,1098,44+7*sin(7*q),cream);
                star(510+s*288,1215,24+6*cos(6*q));
            }
            break;
        }
        apartment();banner(revised?'3   FIND A FREE ATM':'2   FIND A FREE ATM',mint);
        speech(520,659,1.24,'pleased','point',1);
        box(183,917,668,386,32,cream,12);
        for(let j=0;j<4;j++)box(204+j*156,937,121,342,12,'#b4d8ba');
        line([[196,1199],[673,1050],[835,1073]],36,cream);
        line([[316,1196],[543,1128],[664,1025]],13,'#48408f');
        oval(314,1196,18,18,ink);
        local(665,1010-380*(1-ease((t-(revised?.1:.95))*3)),1,0,()=>{
            path([[-63,-41],[-58,-125,60,-125,63,-41],[62,4,0,64],[-62,4,-63,-41]],red,8);
            oval(0,-43,23,23,cream);
        });
        text('BANK MAP',375,993,54,ink,290);text('FEE-FREE',686,1214,61,cream,271,10);
        break;
    case 'loop':
        if(t>2.65){loss(0,true);break}
        apartment();banner('3   READ BEFORE YES',mint);
        speech(480,659,1.34,'pleased','point');
        note(510,1112,1,'ATM FEE NOTICE','CONTINUE?',yellow);
        break;
    }
    if(['question','smug','interview','split','bite','terms','map','loop','cancel'].includes(b.action)&&!(b.action==='loop'&&t>2.65)){
        box(-28,1517,1136,489,30,'#993f3d',12);
        box(-20,1528,1120,133,9,'#e98e52',8);
        box(227,1700,626,233,28,'#c45f45',8);
        box(429,1733,222,36,16,cream,8);
    }
    if(current>=0&&time<cue.at(-1).end_s+.18){
        const groupSize=revised&&['cancel','saved'].includes(b.action)?4:3;
        const n=Math.floor(current/groupSize)*groupSize,group=cue.slice(n,n+groupSize);
        c.font='84px Impact';
        const widths=group.map(w=>c.measureText(w.word.toUpperCase()).width+39);
        const total=widths.reduce((x,y)=>x+y,0);
        local(514,1410,min(1,836/total),0,()=>{
            let x=-total/2;
            box(x-14,-74,total+28,148,27,ink);
            for(let i=0;i<group.length;i++){
                const on=i+n===current;
                if(on)box(x,-60,widths[i],120,17,b.speaker==='Nina'?mint:yellow);
                text(group[i].word.toUpperCase(),x+widths[i]/2,5,84,on?ink:'white');
                x+=widths[i];
            }
        });
    }
}
