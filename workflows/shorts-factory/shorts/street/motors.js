import * as T from 'three'
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js'
const pi=Math.PI
const group=(p)=>{let g=new T.Group();p?.add(g);return g}
const materials=new Map()
function paint(color,finish='metal'){
 const key=color+finish
 if(materials.has(key))return materials.get(key)
 let m=finish==='lit'?new T.MeshBasicMaterial({color}):new T.ShaderMaterial({
 uniforms:{base:{value:new T.Color(color)},gloss:{value:({glass:.47,metal:.48,rubber:.045,chrome:.69,satin:.21})[finish]}},
 vertexShader:`varying vec3 N,P; void main(){N=normalMatrix*normal;vec4 p=modelViewMatrix*vec4(position,1.);P=p.xyz;gl_Position=projectionMatrix*p;}`,
 fragmentShader:`uniform vec3 base;uniform float gloss;varying vec3 N,P;
 float soft(float x,float lo,float hi,float f){return smoothstep(lo-f,lo+f,x)*(1.-smoothstep(hi-f,hi+f,x));}
 void main(){
 vec3 n=normalize(N)*(gl_FrontFacing?1.:-1.),v=-normalize(P),r=reflect(-v,n);
 float y=r.y,x=r.x,z=r.z,edge=pow(1.-clamp(dot(v,n),0.,1.),3.);
 vec3 ice=vec3(.12,.65,1.),pink=vec3(1.,.07,.24),gold=vec3(1.,.48,.11);
 float a=atan(r.x,r.z);
 vec3 env=vec3(.016,.033,.075)+vec3(.036,.057,.1)*max(0.,y);
 env+=soft(y,.19,.59,.045)*(.05+.31*pow(abs(cos(a*5.)),6.))*vec3(.52,.66,.95);
 env+=soft(y,.39+.16*x,.43+.16*x,.015)*mix(ice,gold,smoothstep(-.05,.2,x))*2.;
 env+=soft(y,.62,.74,.022)*vec3(1.35,1.49,1.7)*smoothstep(-.7,.18,z);
 env+=soft(y,.93,.98,.02)*vec3(1.,1.18,1.38);
 env+=soft(y,-.04,.035,.03)*mix(ice,pink,smoothstep(-.4,.6,x))*(.09+pow(abs(cos(29.*a)),6.));
 env+=soft(y,-.85,-.64,.04)*vec3(.16,.18,.25);
 env+=soft(y,-.55,.85,.1)*(soft(a,-1.34,-1.17,.025)*ice*1.8+soft(a,.88,.98,.02)*gold+soft(a,1.6,1.72,.035)*pink);
 float d=max(0.,dot(n,normalize(vec3(.35,.86,.45))));
 vec3 col=base*(vec3(.18,.26,.36)+vec3(1.14,1.03,1.02)*d+.51*max(0.,n.y));
 col+=base*max(0.,dot(n,normalize(vec3(-.9,.18,.6))))*ice*1.6;
 col+=env*(gloss*gloss*(.37+1.6*edge)+.09*gloss);
 col+=edge*(.02+gloss)*mix(ice,pink,smoothstep(-.6,.9,n.x))*.65;
 col+=pow(max(0.,dot(r,normalize(vec3(-.65,.7,.35)))),75.)*gloss*3.;
 col+=pow(max(0.,dot(r,normalize(vec3(.75,.45,.55)))),120.)*gloss*2.4;
 gl_FragColor=vec4(col,1.);
 #include <colorspace_fragment>
 }`})
 materials.set(key,m);return m
}
function mesh(p,geo,material,x=0,y=0,z=0){let o=new T.Mesh(geo,material);p.add(o);o.position.set(x,y,z);return o}
function box(p,m,x,y,z,w,h,d,b=0){return mesh(p,b?new RoundedBoxGeometry(w,h,d,2,b):new T.BoxGeometry(w,h,d),m,x,y,z)}
function rod(p,m,a,b,r){let A=new T.Vector3(...a),B=new T.Vector3(...b),D=B.clone().sub(A),q=mesh(p,new T.CylinderGeometry(r,r,D.length(),10),m,...A.lerp(B,.5).toArray());q.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),D.normalize());return q}
function disk(p,m,x,y,z,r,d){let a=mesh(p,new T.CylinderGeometry(r,r,d,48),m,x,y,z);a.rotation.x=pi/2;return a}
function ring(p,m,x,y,z,r,t){return mesh(p,new T.TorusGeometry(r,t,8,56),m,x,y,z)}
function surface(p,m,rows){
 let geo=new T.BufferGeometry(),v=rows.flat(2),idx=[],l=rows[0].length
 for(let i=0;i<rows.length-1;i++)for(let j=0;j<l-1;j++){let a=i*l+j;idx.push(a,a+l,a+1,a+1,a+l,a+l+1)}
 geo.setAttribute('position',new T.Float32BufferAttribute(v,3));geo.setIndex(idx);geo.computeVertexNormals();m.side=T.DoubleSide
 return mesh(p,geo,m)
}
function bake(p){
 p.updateWorldMatrix(true,true)
 let map=new Map()
 for(let c of p.children){if(!c.isMesh)continue
 let g=c.geometry.index?c.geometry.toNonIndexed():c.geometry.clone();g.deleteAttribute('uv');g.applyMatrix4(c.matrix)
 if(!map.has(c.material))map.set(c.material,[])
 map.get(c.material).push(g)}
 p.remove(...p.children.filter(c=>c.isMesh))
 for(let [m,gs] of map)mesh(p,mergeGeometries(gs),m)
}
const black=paint('#080811','rubber'),trim=paint('#111522','satin'),rim=paint('#5a6171','chrome'),glass=paint('#030613','glass'),white=paint('#ffffff','lit'),red=paint('#ff2111','lit')
export function motor(k){
 const root=group(),p=group(root),chip=k===0,vex=k===1,body=paint(['#0058d3','#0c0d14','#7e8491'][k]),accent=paint(['#ff6504','#ffba26','#11c5b4'][k]),led=paint(['#51cdff','#ffdb72','#53ffe3'][k],'lit'),wheels=[],beams=[],tail=[]
 const cab=chip?1.66:vex?1.31:1.48,top=chip?1.08:vex?.987:1.0,back=chip?-1.76:vex?-1.21:-1.18,front=chip?.28:vex?-.24:.23
 let rows=[[-2.07,.87,top-.12],[-2,1,top],[-1.7,1.03,top+.02],[-1.3,1.055,top+.025],[-.9,1,top],[-.27,.992,top-.025],[.5,.999,top-.02],[1.06,1.025,top-.015],[1.43,1.055,top-.03],[1.82,1.018,top-.083],[2.02,.969,top-.124],[2.115,.9,top-.17]]
 for(let s of [-1,1]){
 surface(p,body,rows.map(([x,w,h])=>[[x,.22,0],[x,.22,s*(w-.1)],[x,.28,s*(w-.035)],[x,.5,s*w],[x,h-.12,s*w],[x,h-.035,s*(w-.05)],[x,h+.023,s*(w-.152)],[x,h,s*(w-.23)],[x,h-.01,0]]))
 // Mirror-finish wraparound cabin, A-pillars and beltline.
 let roof=[[back-(chip?.19:.66),top-.04,.888],[back-.14,cab-.087,.772],[back,cab,.74],[front,cab,.737],[front+.13,cab-.065,.758],[front+.82,top-.04,.892]]
 surface(p,glass,roof.map(([x,h,w])=>[[x,top-.095,s*.936],[x,h-.035,s*w],[x,h,s*(w-.05)],[x,h+.025,0]]))
 for(let j of [0,4]){let [x,y,w]=roof[j],[xx,yy,ww]=roof[j+1];rod(p,body,[x,y,s*w],[xx,yy,s*ww],j?.045:.076)}
 rod(p,body,[back-.14,cab-.086,s*.782],[front+.1,cab-.041,s*.76],.042)
 rod(p,trim,[-.58,top-.05,s*.942],[-.53,cab,s*.75],.052)
 rod(p,rim,[back-.16,top-.041,s*.942],[front+.68,top-.041,s*.942],.014)
 box(p,body,front+.34,top+.068,s*1.037,.24,.119,.241,.05)
 box(p,black,front+.32,top+.014,s*.938,.14,.078,.218,.023)
 box(p,trim,0,.219,s*1.007,2.42,.138,.121,.03)
 box(p,accent,0,.195,s*1.073,2.36,.035,.021)
 box(p,trim,-.53,top-.17,s*1.009,.235,.042,.032,.013)
 for(let a of [-.735,.676])rod(p,black,[a,.316,s*1.007],[a+.02,top-.09,s*1.015],.009)
 if(chip){
 for(let i of [0,1,2]){let x=-.77+i*.29;surface(p,accent,[[[x,.306,s*1.017],[x+.186,.306,s*1.017]],[[x+.49,.846-i*.058,s*1.018],[x+.568,.86-i*.058,s*1.018]]])}
 }else box(p,vex?accent:paint("#019f97"),0,top-.218,s*1.026,2.27,vex?.029:.088,.016)
 // Headlamp assemblies, bumper intakes, rocker strips.
 let lamp=top-.254
 box(p,trim,2.109,lamp,s*.632,.113,.19,.633,.053)
 box(p,led,2.169,lamp+.018,s*.638,.027,.064,.544,.014)
 box(p,white,2.184,lamp+.025,s*.638,.025,.031,.492,.009)
 for(let t of [.47,.76]){let e=disk(p,white,2.19,lamp,s*t,.048,.031);e.rotation.y=pi/2;e.rotation.x=0}
 beams.push([2.21,lamp,s*.705])
 box(p,black,2.143,.358,s*.756,.081,.224,.38,.032)
 for(let j=0;j<3;j++)box(p,trim,2.191,.285+j*.061,s*.756,.02,.022,.313)
 box(p,trim,-2.095,top-.277,s*.633,.123,.19,.59,.028)
 box(p,red,-2.16,top-.258,s*.633,.025,.061,.517)
 tail.push([-2.18,top-.258,s*.633])
 rod(p,rim,[-2.15,.291,s*.67],[-1.994,.291,s*.67],.091)
 rod(p,black,[-2.16,.291,s*.67],[-2.148,.291,s*.67],.073)
 for(let x of [-1.361,1.373]){
 let y=vex?.414:.471
 disk(p,black,x,y,s*1.024,vex?.443:.503,.089)
 let fender=mesh(p,new T.TorusGeometry(vex?.459:.516,.044,8,40,pi*1.09),body,x,y,s*1.056);fender.rotation.z=-.14
 let wh=group(p);wh.position.set(x,y,s*1.04);if(vex)wh.scale.set(.89,.89,1);wheels.push(wh)
 disk(wh,black,0,0,0,.45,.326)
 ring(wh,black,0,0,s*.123,.393,.079)
 ring(wh,trim,0,0,s*.193,.379,.009)
 ring(wh,rim,0,0,s*.19,.329,.018)
 disk(wh,trim,0,0,s*.174,.317,.022)
 disk(wh,paint('#394051','satin'),0,0,s*.191,.25,.007)
 ring(wh,accent,0,0,s*.197,.298,.008)
 for(let j=0;j<10;j++){
 let a=j*pi/5;rod(wh,rim,[0,0,s*.208],[.318*Math.cos(a),.318*Math.sin(a),s*.203],.023)
 let z=box(wh,black,.433*Math.cos(a),.433*Math.sin(a),s*.188,.044,.008,.016);z.rotation.z=a}
 disk(wh,rim,0,0,s*.212,.096,.031);disk(wh,black,0,0,s*.234,.061,.025)
 for(let j=0;j<5;j++)disk(wh,accent,.073*Math.sin(j*1.257),.073*Math.cos(j*1.257),s*.236,.011,.012)
 }
 }
 box(p,body,0,.521,0,4.2,.53,1.91,.112)
 box(p,body,2.052,.505,0,.144,vex?.61:top-.305,1.865,.067)
 box(p,body,-2.018,.52,0,.185,top-.304,1.898,.069)
 box(p,black,2.133,.481,0,.122,vex?.501:top-.455,1.076,.078)
 for(let j=0;j<(vex?7:8);j++)box(p,trim,2.205,.289+j*.06,0,.032,.026,.966)
 box(p,accent,2.205,.236,0,.075,.03,1.82)
 box(p,black,2.039,.186,0,.411,.106,2.078,.042)
 box(p,black,-2.029,.187,0,.289,.146,1.936,.048)
 box(p,body,(front+back)/2,cab+.028,0,front-back+.15,.077,1.53,.038)
 for(let z of (chip?[-.236,-.04]:[.26])){
 let m=chip||vex?accent:rim,w=chip?(z<-.1?.286:.063):vex?.045:.195
 surface(p,m,rows.filter(r=>r[0]>=1.06).map(([x,b,h])=>[[x,h+.007,z],[x,h+.007,z+w]]))
 box(p,m,(front+back)/2,cab+.07,z+w/2,front-back+.02,.009,w)}
 if(chip){
 for(let s of [-1,1]){
 rod(p,trim,[-1.887,top-.09,.715*s],[-2.14,1.68,.715*s],.049)
 box(p,accent,-2.11,1.718,s*1.058,.566,.269,.057,.018).rotation.z=-.135}
 box(p,trim,-2.1,1.75,0,.474,.098,2.11,.035).rotation.z=-.135
 box(p,accent,-2.287,1.814,0,.121,.065,2.11,.02)
 }
 for(let side of [-1,1]){
  box(p,trim,-2.108,.506,side*.41,.067,.192,.951,.018)
  box(p,black,-2.15,.498,side*.42,.041,.127,.768,.01)
  for(let j=0;j<3;j++)box(p,rim,-2.18,.456+j*.044,side*.42,.021,.012,.721)
  box(p,accent,-2.164,.377,side*.48,.042,.026,.862)
  if(!chip){box(p,trim,-1.961,top+.012,side*.51,.251,.05,.81,.021)}
  for(let j=0;j<4;j++)box(p,trim,1.28+j*.097,top-.011-j*.01,side*.581,.046,.029,.231,.012).rotation.y=.151*side
 }
 box(p,trim,-2.206,.525,0,.018,.152,.4,.009)
 box(p,rim,-2.218,.525,0,.012,.119,.334,.005)
 for(let j=0;j<7;j++)box(p,black,-2.23,.524,.032*j-.098,.008,.054,.016)
 if(k===2){for(let i=0;i<3;i++)rod(p,black,[2.224,top-.25,.61],[2.224,top-.34+i*.083,.53+i*.096],.012)}
 box(p,black,0,.182,0,3.79,.09,1.76,.04)
 for(let a of [-1.35,1.35]){rod(p,trim,[a,.291,-1.057],[a,.291,1.057],.096);box(p,trim,a,.125,0,.76,.093,1.396,.035)}
 for(let z of [-.46,.46])rod(p,rim,[-2.02,.143,z],[1.643,.143,z],.037)
 for(let i=0;i<8;i++)box(p,trim,-.756+i*.21,.116,0,.076,.05,.758)
 bake(p)
 p.position.y=-.813
 root.scale.x=k===2?1.14:1
 return {root,p,wheels,beams,tail}
}
export function sphere(){
 let g=group()
 mesh(g,new T.SphereGeometry(.994,48,32),paint('#cad4e0','metal'))
 let ico=new T.IcosahedronGeometry(1,0),pts=ico.getAttribute('position'),verts=[]
 for(let i=0;i<pts.count;i++){let p=new T.Vector3().fromBufferAttribute(pts,i);if(!verts.some(v=>v.distanceTo(p)<.01))verts.push(p)}
 for(let v of verts){
 let ns=verts.filter(x=>x.distanceTo(v)<1.12&&x!==v),a=ns[0].clone().projectOnPlane(v).normalize(),b=v.clone().cross(a)
 ns.sort((p,q)=>Math.atan2(p.dot(b),p.dot(a))-Math.atan2(q.dot(b),q.dot(a)))
 let corner=ns.map(n=>v.clone().lerp(n,1/3).normalize())
 let panel=new T.SphereGeometry(1.017,30,8,0,2*pi,0,.407)
 let patch=mesh(g,panel,trim);patch.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),v)
 let center=mesh(g,new T.SphereGeometry(1.011,12,4,0,pi*2,0,.099),paint('#85f5ff','lit'));center.quaternion.copy(patch.quaternion)
 for(let i=0;i<5;i++){
 let p=corner[i]
 for(let dest of [corner[(i+1)%5],ns[i].clone().lerp(v,1/3).normalize()]){
 let prev=p;for(let j=1;j<=4;j++){let next=p.clone().lerp(dest,j/4).normalize();rod(g,trim,prev.toArray(),next.toArray(),.019);prev=next}
 }}
 }
 bake(g);return g
}




