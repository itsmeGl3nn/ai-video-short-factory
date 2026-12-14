// Coordinates are relative to the center of the face. Arms pivot from the shoulders.
export const ink='#211930', cream='#fff6db', mint='#49ead1', yellow='#ffcf38', red='#ff5860';
export const cast = {
    Dex:{shirt:'#00aeab',shade:'#02747f',skin:'#ffbb82',blush:'#f48b5a',hair:'#703631',pants:'#224878',eyes:'#2f896d'},
    Nina:{shirt:'#ffb81d',shade:'#d57a1e',skin:'#b86647',blush:'#974037',hair:'#241d37',pants:'#232a52',eyes:'#945528'},
    'Mr. Fee':{shirt:'#9956de',shade:'#592b99',skin:'#ffcc96',blush:'#ea8a63',hair:'#34203b',pants:'#62349f',eyes:'#5374ba'}
};
export function art(c) {
    c.lineJoin='round';c.lineCap='round';c.textAlign='center';c.textBaseline='middle';
    const fill=(color,w=0,edge=ink)=>{if(color){c.fillStyle=color;c.fill()}if(w){c.lineWidth=w;c.strokeStyle=edge;c.stroke()}};
    const box=(x,y,w,h,r,f,s=0,edge)=>{c.beginPath();c.roundRect(x,y,w,h,r);fill(f,s,edge)};
    const oval=(x,y,w,h,f,s=0,a=0,edge)=>{c.beginPath();c.ellipse(x,y,w,h,a,0,Math.PI*2);fill(f,s,edge)};
    function path(d,f,s=0,edge){c.beginPath();c.moveTo(...d[0]);
        for (const v of d.slice(1)) {
            if(v.length===2)c.lineTo(...v);else if(v.length===4)c.quadraticCurveTo(...v);else c.bezierCurveTo(...v);
        }
        if(f)c.closePath();fill(f,s,edge);
    }
    const line=(d,w=8,color=ink)=>path(d,null,w,color);
    function local(x,y,s,a,fn){c.save();c.translate(x,y);c.rotate(a);c.scale(s,s);fn();c.restore()}
    function text(str,x,y,size,col,max=950,w=0,font='Impact'){
        c.font=size+'px '+font;
        if(w){c.strokeStyle=ink;c.lineWidth=w;c.strokeText(str,x,y,max)}
        c.fillStyle=col;c.fillText(str,x,y,max);
    }
    function person(name,x,y,scale,t,mood,open,pose='talk',look=0,tilt=0,onlyHead=false){
        const {shirt,shade,skin,blush,hair,pants,eyes}=cast[name];
        const dex=name==='Dex',nina=name==='Nina',fee=!dex&&!nina;
        const shock=mood==='shock', sly=mood==='sly', pleased=mood==='pleased';
        const {sin,cos}=Math, dy=4*sin(3.8*t)+open*3;
        local(x,y,scale,tilt,()=>{
            if (!onlyHead) {
                const len=fee?660:763;
                for (let s of [-1,1]){
                    const foot=89*s;
                    path([[s*8,417],[s*120,423],[foot+50*s,len],[foot-49*s,len]],pants,11);
                    line([[s*102,499],[foot+s*32,len-40]],6,'#ffffff25');
                    local(foot,len,1,0,()=>{c.scale(s,1);
                        box(-50,-25,149,63,25,fee?ink:cream,10);
                        line([[-43,15],[89,15]],6,fee?'#9e78c6':dex?shirt:ink);
                        line([[20,-22],[13,-9]],6);line([[42,-22],[34,-9]],6);
                    });
                }
                path([[-135,223],[-92,184,0,186],[118,192,153,244],[151,450],[0,483,-151,450]],shirt,12);
                path([[-146,271],[-83,333,-97,428],[113,436,144,386],[144,445],[0,475,-144,445]],shade);
                box(-58,123,116,119,42,skin,10);
                if (dex){
                    path([[-15,251],[-162,248,-172,195],[-180,152,-118,150],[0,224,118,150],[180,152,172,195],[164,251,15,251],[0,265]],shade,10);
                    for (const s of [-1,1]){line([[s*37,245],[s*44,325]],7,cream);oval(s*44,330,7,10,ink)}
                    path([[-92,419],[-59,361],[59,361],[92,419]],shade,7);
                } else {
                    path([[-74,196],[0,240],[74,196],[47,fee?360:460],[-47,fee?360:460]],cream,8);
                    for(const s of [-1,1]) {
                        if(fee)path([[s*72,186],[s*117,239],[s*85,253],[s*111,270],[0,392]],shade,7);
                        else line([[s*83,215],[s*52,451]],7,shade);
                    }
                    if(fee){
                        path([[-28,244],[28,244],[18,274],[36,332],[0,365],[-36,332],[-18,274]],yellow,7);
                        oval(0,410,11,11,yellow,5);
                    } else {
                        line([[-52,226],[0,298,52,226]],5,'#ddb239');oval(0,266,12,12,yellow,4);
                        for(let j=0;j<3;j++) oval(-68,310+54*j,9,9,cream,4);
                    }
                }
                for (let s of [-1,1]){
                    const lift=(s===1&&pose==='point')||pose==='up'||(pose==='talk'&&s===-1);
                    const wave=lift?(14*sin(5*t)-open*15):4*sin(t*4);
                    const handX=s*(lift?245:175),handY=(lift?(pose==='point'?92:174):432)+wave;
                    const arm=[[s*126,256],[s*192,365,handX,handY]];
                    line(arm,90);line(arm,68,shirt);
                    oval(handX,handY,45,48,skin,9);
                    if(lift&&pose==='point')box(handX-12,handY-96,34,86,17,skin,8);
                    oval(handX-s*30,handY-16,18,28,skin,6,.6*s);
                    line([[handX+s*13,handY-19],[handX+s*16,handY-5]],4,blush);
                }
            }
            local(0,dy,1,.028*sin(3*t)+(sly?-.064:shock?.032:0),()=>{
                if(nina){
                    local(-142,-88,1,.09*sin(t*4),()=>{
                        path([[8,-21],[-74,-122,-180,-41],[-254,38,-125,164,-224,249],[-72,272,-14,180,-22,64]],hair,12);
                        line([[-72,-25],[-123,-43,-146,3]],15,'#554166');
                        oval(-23,6,29,56,red,7,-.32);
                    });
                    oval(0,-34,173,178,hair,10);
                }
                for (const s of [-1,1]){
                    oval(149*s,48,40,47,skin,10);
                    line([[s*150,49],[s*172,29,s*166,63]],8,blush);
                    if(nina)oval(165*s,92,13,18,yellow,5);
                }
                path([[-152,3],[-176,-142,-83,-161],[0,-203,120,-142],[168,-111,153,17],
                      [155,126,fee?76:91,162],[20,211,-80,169],[-154,134,-152,3]],skin,12);
                path([[-145,22],[-141,141,-36,149],[52,179,117,127],[80,184,4,180],[-130,180,-145,69]],blush);
                if(dex){
                    path([[-145,48],[-163,1,-191,-28],[-163,-36],[-234,-99,-201,-143],[-164,-120],
                          [-208,-200,-101,-243],[-114,-205],[-8,-302,62,-241],[33,-213],[130,-253,182,-168],
                          [157,-167],[222,-121,179,-53],[166,-16,146,27],[124,-44,103,-107],[27,-50,-23,-79],
                          [4,-101],[-72,-67,-113,-78]],hair,12);
                    path([[-153,-166],[-106,-216,-40,-198],[-106,-190,-153,-139]],'#a45438');
                    line([[16,-194],[76,-222,115,-187]],14,'#ae593d');
                } else if (nina){
                    path([[-151,36],[-197,-115,-103,-175],[2,-243,100,-172],[194,-129,150,37],
                          [91,8,58,-108],[-28,-39,-116,-56]],hair,10);
                    line([[-112,-107],[-75,-146,-19,-143]],14,'#50406a');
                    line([[108,-131],[128,-113,139,-97]],10,yellow);
                } else {
                    path([[-149,33],[-182,-16,-162,-86],[-206,-133,-189,-214],[-155,-176],
                          [-124,-242,-13,-214],[92,-188,177,-238],[194,-153,138,-123],
                          [180,-74,148,28],[118,-76,91,-122],[35,-119,0,-72],[-76,-142,-110,-96]],hair,11);
                    line([[-100,-174],[-56,-196,69,-140,128,-192]],14,'#675177');
                    path([[-150,-55],[-120,-86],[-143,6]],'#a89aaf');
                    path([[150,-55],[120,-86],[143,6]],'#a89aaf');
                }
                const blink=(t+(.4*(dex?1:2)))%3.3<.115;
                for (const s of [-1,1]){
                    const x=s*69,h=shock?55:sly?32:45;
                    oval(x+s*28,77,27,12,blush);
                    if (blink || pleased&&t%2<.46) line([[x-34,24],[x,blink?32:-12,x+34,24]],9);
                    else {
                        oval(x,21,40,h,'#fffdf5',7);
                        const pupil=x+look*13+sin(1.7*t)*3;
                        oval(pupil,24,shock?16:21,shock?23:27,eyes,5);
                        oval(pupil,26,12,18,ink);
                        oval(pupil-5,14,6,8,'white');
                    }
                    const lift=shock?-15:sly?s*13:0;
                    line([[x-s*32,-33+lift],[x,-52+lift,x+s*32,-41+lift]],fee?17:12,hair);
                    if(nina){
                        oval(x,24,62,60,'#ffffff13',10);
                        line([[x+s*60,17],[s*155,8]],8);
                    }
                }
                if(nina)line([[-7,21],[0,14,7,21]],7);
                line([[-1,41],[-12,58,6,57]],6,blush);
                if(open>.12){
                    const h=open*42;
                    path([[-42,96],[0,104,42,92],[40,97+h,0,109+h],[-38,105+h,-42,96]],'#602238',7);
                    if(open>.52)oval(0,92+h,20,8,'#ff7891');
                    line([[-28,101],[0,105,28,99]],6,cream);
                } else if(shock) oval(0,117,19,25,'#582542',7);
                else if(sly||fee)path([[-45,99],[6,112,53,89],[25,155,-45,99]],cream,7);
                else line([[-32,103],[0,136,41,97]],8);
                if(fee)for(const s of [-1,1])path([[0,76],[25*s,47,47*s,75],[74*s,91,76*s,62],[92*s,114,0,87]],hair,4);
            });
        });
    }
    return {box,oval,path,line,text,local,person};
}
