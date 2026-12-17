'use strict';
const $=id=>document.getElementById(id), T=THREE;
const canvas=$('world'), scene=new T.Scene(), cam=new T.PerspectiveCamera(50,1,1.5,5500);
const v=(x,y,z)=>new T.Vector3(x,y,z);
const keyframes=[
 [1044,582,24,615,.625,.471], [1024,576,0,1202,0,1.564],
 [1140,624,31,234,.44,.35],[687,548,13,445,.53,.507],
 [1047,759,22,293,-.68,.38],[1398,765,10,376,.7,.5],
 [1318,847,7,203,.027,.251],[540,391,16,533,-.32,.49],[1627,740,17,384,.36,.47],
 [1018,737,19,76,-.127,.28],[1142,642,33,128,.43,.29],
 [665,487,15,91,.38,.24],[1303,901,5,88,.146,.24],[1444,772,9,207,.68,.224]
];
// Camera and look-at points in plan x,plan z,height. Focal field of view in degrees.
// The same temporal spline drives position, focus and field of view.
const duration=100;
const chapters=[
 [0,'南门 · 空港大道',6],[10,'慧智园',6],[19,'教学楼群',4],[32,'主楼庭院',2],
 [43,'体育馆与田径场',3],[56,'学生公寓与球场',7],[75,'飞梦湖与湖畔楼群',5],[90,'空港校区全景',0]
];
const routeKeys=[
 [0,1302,1007,29,1304,891,5,39],
 [3,1311,976,28,1316,870,6,41],
 [7,1318,900,31,1316,775,6,46],
 [11,1318,798,34,1311,679,5,47],
 [15,1323,728,45,1300,628,5,47],
 [18,1360,754,91,1229,668,15,49],
 [22,1309,916,131,1152,731,26,46],
 [26,1140,958,117,1016,756,24,44],
 [29,985,887,97,1000,739,23,43],
 [32,1018,805,86,1119,649,28,44],
 [36,1149,784,82,1136,626,32,43],
 [39,1243,765,106,1114,608,28,44],
 [43,1160,805,183,912,577,23,48],
 [47,904,793,170,691,576,10,48],
 [51,707,674,96,671,464,20,42],
 [54,675,593,66,663,473,20,41],
 [57,634,608,104,514,435,17,45],
 [61,499,664,145,341,495,19,47],
 [65,349,793,168,370,575,15,49],
 [69,530,937,215,707,625,15,49],
 [72,850,990,210,1052,704,16,49],
 [75,1158,962,150,1350,752,13,48],
 [79,1358,895,83,1446,750,9,46],
 [82,1452,851,56,1495,734,13,47],
 [85,1573,913,97,1667,717,15,48],
 [88,1793,960,173,1637,697,16,49],
 [91,1828,1094,266,1322,615,28,50],
 [94,1656,1262,428,1103,582,23,51],
 [97,1354,1430,630,1012,578,20,52],
 [100,1046,1515,794,1009,571,12,52]
];
function routeAt(time){
 const t=Math.min(duration,Math.max(0,time));
 let i=0;while(i<routeKeys.length-2&&t>routeKeys[i+1][0])i++;
 const a=routeKeys[Math.max(0,i-1)],b=routeKeys[i],c=routeKeys[i+1],d=routeKeys[Math.min(i+2,routeKeys.length-1)];
 const dt=c[0]-b[0],q=(t-b[0])/dt,e=q*q*(3-2*q);
 return b.map((p,j)=>{
  if(!j)return t;
  let l=i===0?0:(c[j]-a[j])/(c[0]-a[0]);
  let r=i===routeKeys.length-2?0:(d[j]-b[j])/(d[0]-b[0]);
  return p+(c[j]-p)*e+dt*q*(1-q)*((1-q)*l-q*r)
 });
}
function frameAt(time){
 const [,x,z,h,u,w,y,fov]=routeAt(time);
 const dx=x-u,dz=(z-w)*1.1,dy=h-y;
 return [u,w,y,Math.hypot(dx,dz,dy),Math.atan2(dx,dz),Math.atan2(dy,Math.hypot(dx,dz)),fov]
}
function chapterAt(t){let j=0;while(j+1<chapters.length&&chapters[j+1][0]<=t)j++;return j}


const names=['暮色全景','总平面','主楼庭院','体育场馆','教学连廊','飞梦湖','南门中轴','西北组团','湖畔楼群','幕墙连廊','主楼立面','体育馆入口','南门路口','湖岸护栏'];
const frag=`
precision highp float;
uniform sampler2D atlas,trees,photo,occlusion,crest;
uniform float dusk,lights,gain,sheen,clockSec,study;
varying vec3 P,N,B;
varying float M;
varying vec2 st;
float seed(vec2 p){
 vec3 q=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);
}
float grid(vec2 p,float w){
 vec2 e=abs(fract(p)-.5);
 vec2 f=clamp(fwidth(p)*.53,vec2(.0005),vec2(.31));
 vec2 b=smoothstep(.5-w-f,.5-w+f,e);return max(b.x,b.y)*(1.-smoothstep(.12,.35,max(f.x,f.y)));
}
vec3 sky(vec3 d){
 float a=atan(-d.x,-d.z)-.625;
 a=atan(sin(a),cos(a));
 float angle=asin(sin(a));
 float u=.5-.60*tan(clamp(angle,-.68,.68))-.93*sign(angle)*max(0.,abs(angle)-.68);
 u=1.-abs(mod(u,2.)-1.);
 float b=1.06*atan(-d.y,length(d.xz));
 float tilt=asin(clamp(viewMatrix[1][2],0.,.999));
 float farCam=smoothstep(307.,831.,cameraPosition.y);
 float h=b*max(.85,cos(a))-.022+max(0.,.468-tilt)*.85-farCam*.151;
 float raw=h;
 if(h<.018)h=.018*exp((h-.018)*48.);
 vec3 tex=texture2D(photo,vec2(u,clamp(h,0.,.242))).rgb;
 tex=mix(tex,vec3(.095,.12,.159),smoothstep(.025,.21,-raw));
 tex=mix(tex,vec3(.127,.147,.141),smoothstep(.213,.285,h));
 return mix(tex,tex*vec3(.24,.39,.61)+vec3(.005,.016,.045),dusk);
}
// Fresnel layer above a local height field. It samples the nearest proxy
// massing when available, then blends into an environment at long distance.
vec3 environment(vec3 R,float blur){
 float a=atan(-R.x,-R.z)-.625;
 float u=.5-.73*asin(sin(a));
 u=1.-abs(mod(u,2.)-1.);
 float ty=clamp(.145-.34*R.y,.007,.219);
 vec3 skyTint=texture2D(photo,vec2(u,ty),blur).rgb;
 skyTint=mix(skyTint,vec3(.22,.30,.434),smoothstep(.31,.95,R.y)*.64);
 skyTint=mix(vec3(.085,.112,.128),skyTint,smoothstep(-.21,.052,R.y));
 return skyTint*mix(vec3(1.05,1.015,1.02),vec3(.27,.41,.68),dusk);
}
float glint(vec3 R,float sharp){
 float x=clamp(dot(normalize(vec3(-.76,.222,-.64)),R),0.,1.);
 return pow(x,sharp)*(1.-dusk);
}
vec3 localMirror(vec3 R,vec3 n,float blur){
 vec3 env=environment(R,blur);
 vec3 hit=P+n*3.2;
 float fill=0.;
 vec3 bounced=vec3(0.);
 for(int j=0;j<6;j++){
  float len=7.+float(j)*(float(j)*4.4+6.);
  vec3 p=hit+len*R;
  vec2 uv=clamp(p.xz/vec2(2048.,1267.2),vec2(0.),vec2(1.));
  vec4 field=texture2D(occlusion,uv);
  float H=field.a*100.;
  float wall=smoothstep(18.,31.,H);
  float coverage=(1.-fill)*(1.-smoothstep(H-2.,H+2.,p.y));
  vec3 ground=vec3(.09,.113,.137)*(.46+.54*field.r)+lights*field.g*vec3(.48,.296,.148);
  vec3 face=mix(vec3(.11,.154,.138),vec3(.182,.218,.259),wall);
  float band=1.-smoothstep(.5,2.,abs(p.y-H+1.25));
  face+=wall*vec3(.56,.396,.24)*lights*band;
  bounced+=mix(ground,face,smoothstep(.05,4.,p.y))*coverage;
  fill+=coverage;
 }
 return env*(1.-fill)+bounced*(1.-.30*dusk);
}
void main(){
 vec3 ray=P-cameraPosition;float dist=length(ray);vec3 D=ray/dist;
 int m=int(M+.5);
 if(m==99){gl_FragColor=vec4(study>.5?vec3(.74,.766,.78):sky(D)*gain,1.);return;}
 vec3 n=normalize(N);if(dot(n,D)>0.)n=-n;
 float warmKey=max(0.,dot(n,normalize(vec3(-.64,.55,-.22))));
 float ndv=clamp(dot(-D,n),0.,1.);
 float rim=pow(1.-ndv,3.);
 vec3 mirrorRay=reflect(D,n);
 float random=seed(floor(P.xz*2.6));
 vec3 tone=vec3(.55,.56,.625)+vec3(.45,.30,.19)*warmKey;
 vec3 c=B*tone;
 float night=1.-.38*dusk;
 float horizon=0.;
 vec2 landUV=vec2(P.x/2048.,P.z/1267.2);
 vec4 field=texture2D(occlusion,landUV);
 float shadow=field.r;
 float fadeDetail=1.-smoothstep(94.,460.,dist);
 float rough=seed(floor(P.xz*1.86+P.y));
 vec3 gold=vec3(1.,.81,.59);
 if(study>.5){
  if(m==LEAF)discard;
  float lighting=.49+.19*n.y+.29*max(0.,dot(n,normalize(vec3(.51,.81,.32))));
  if(m==GLASS||m==HALL||m==COOLGLASS)lighting*=.62;
  if(m==SLATE||m==DARK||m==LOUVER)lighting*=.74;
  if(m==RIM||m==METAL)lighting*=1.14;
  if(m==ASPHALT||m==LAKE||m==SITE)lighting*=.72;
  lighting*=.68+.32*smoothstep(.0,7.,P.y);
  lighting*=.64+.36*mix(field.r,1.,smoothstep(.0,6.,P.y));
  vec3 clay=mix(vec3(.96,.98,1.)*lighting,vec3(.72,.75,.776),smoothstep(160.,1540.,dist)*.61);
  gl_FragColor=vec4(clay,1.);return;
 }
 if(m==SIGNAGE){
  vec4 logo=texture2D(crest,st);
  c=mix(vec3(.086,.081,.084),vec3(1.,.84,.64)*(.54+.50*lights),logo.a);
 }else if(m==LINE){
  c=vec3(.65,.78,.85)*night;
 }else if(m==ASPHALT){
  vec2 world=P.xz;
  float noise=seed(floor(world*3.3));
  float fines=seed(floor(world*14.));
  float grain=mix(.49,noise*.65+fines*.35,fadeDetail);
  float rolled=.5+.5*sin(st.x*2.13+sin(st.y*.063)*.32);
  float tire=smoothstep(.67,.96,rolled);
  c=vec3(.173,.171,.185)*(.46+.54*shadow)*night;
  c+=night*((grain-.5)*.086-.019*tire+.012*(seed(floor(world*.31))-.5))*fadeDetail;
  c+=gold*sheen*.125*glint(mirrorRay,22.)*(.64+.44*random);
  c+=environment(mirrorRay,3.8)*sheen*(.022+rim*.136)*(.79+.21*tire)*field.r;
 }else if(m==KERB){
  c=vec3(.49,.486,.46)*night*(.87+.18*random);
 }else if(m==OCHRE){
  c=vec3(.88,.637,.32)*night;
 }else if(m==LAKE){
  vec2 pt=P.xz;
  float t=clockSec;
  float q=sin(dot(pt,vec2(.17,.61))+.49*t+sin(pt.x*.27+pt.y*.14))+.64*sin(dot(pt,vec2(-.35,.87))-.89*t)+.33*(random-.5);
  float w=cos(dot(pt,vec2(.46,.077))+.85*t)+.38*cos(pt.y*2.52+t);
  vec3 wn=normalize(vec3(.039*w,1.,.043*q));
  vec3 R=reflect(D,wn);
  float f=.21+.69*pow(1.-clamp(dot(-D,wn),0.,1.),3.);
  vec3 waterColor=texture2D(atlas,landUV+vec2(w,q)*.0013).rgb*vec3(.31,.56,.62);
  R=normalize(R+.015*vec3(random-.5,rough-.5,0.));
  vec3 refl=localMirror(R,wn,1.8);
  c=mix(waterColor*night,refl*(1.15+.43*lights),min(.86,(f+.18)*sheen));
  c+=vec3(.0,.10,.15)*lights*night+gold*sheen*glint(R,124.)*.88;
  c+=vec3(.0,.013,.021)*q;
 }else if(m==SITE ||m==WATER ||m==TRACK){
  vec2 uv=vec2(P.x/2048.,P.z/1267.2);
  vec3 land=texture2D(atlas,uv).rgb;
  c=land*vec3(.98,.92,.87)*(.32+.68*shadow);
  if(m==WATER||m==TRACK){
   float wave=sin(P.z*1.6+sin(P.x*.91)+sin(P.z*3.1+P.x*.62));
   c=land*.72+B*.23+vec3(0.,.26,.33)*(.3+rim+wave*.049)*lights;
   c+=vec3(.025,.052,.073)*smoothstep(.35,.9,random);
  }
  c*=mix(vec3(1.),vec3(.63,.79,1.03),dusk);
  if(m==SITE){
   float edge=min(min(P.x,2048.-P.x),min(P.z,1267.2-P.z));
   horizon=(1.-smoothstep(0.,198.,edge))*(1.-smoothstep(.57,.83,-D.y));
  }
 }else if(m==LEAF){
  vec4 tex=texture2D(trees,st);if(tex.a<.4)discard;
  float sun=1.-st.y;
  c=tex.rgb*mix(vec3(.11,.135,.14),vec3(.54,.43,.31),sun);
  c+=vec3(.017,.026,.033);
  c*=night*(.71+.29*shadow);
  c=mix(c,vec3(dot(c,vec3(.27,.56,.17))),.28);
  horizon=(1.-smoothstep(42.,240.,P.z))*(1.-smoothstep(.47,.77,-D.y));
 }else if(m==GLASS||m==COOLGLASS||m==HALL){
  vec2 coord=vec2(st.x/3.05,st.y/6.);
  float lit=seed(floor(coord)+floor(P.xz*.014));
  float grad=fract(coord.y);
  vec3 R=reflect(D,n);
  float refl=smoothstep(.07,.62,R.y);
  vec3 wall=mix(vec3(.084,.091,.113),vec3(.38,.43,.48),refl);
  wall+=vec3(.36,.169,.058)*max(0.,-R.x)*refl*(1.-dusk);
  wall+=vec3(.085,.098,.126)*rim;
  wall*=.92+lit*.15;
  float pane=seed(floor(coord));
  vec3 paneN=normalize(n+vec3(.011*(pane-.5),.016*(lit-.5),.013*(pane-.43)));
  vec3 reflRay=reflect(D,paneN);
  float F=.075+.82*pow(1.-ndv,4.);
  vec3 local=localMirror(reflRay,paneN,1.1);
  vec3 distant=environment(normalize(reflRay+vec3(0.,.34,0.)),1.6);
  vec3 reflected=mix(local,distant,.39*smoothstep(3.,44.,P.y));
  wall=mix(wall,reflected*vec3(1.20,1.30,1.41),min(.93,sheen*(.42+F)));
  wall+=sheen*vec3(1.,.69,.43)*glint(reflRay,97.)*.72;
  wall+=vec3(.086,.062,.047)*warmKey;
  wall*=night;
  if(m==COOLGLASS)wall*=vec3(.54,.93,1.34);
  vec3 interior=m==COOLGLASS?vec3(.35,.81,1.):mix(vec3(1.,.68,.35),vec3(.96,.93,.82),seed(vec2(floor(st.x),floor(st.y))));
  vec2 localUV=fract(coord);
  float blinds=smoothstep(.45,.93,pane)*step(.56,grad);
  float room=smoothstep(.76,.99,lit)*smoothstep(.10,.93,grad);
  room*=1.-.45*blinds*(.82+.18*sin(grad*65.)*fadeDetail);
  float jamb=1.-smoothstep(.025,.078,min(localUV.x,1.-localUV.x));
  wall*=1.-.34*jamb*fadeDetail;
  wall+=vec3(.06,.059,.057)*fadeDetail*smoothstep(.79,.9,grad);
  wall+=interior*lights*(room*.58+exp(-abs(grad-.86)*26.)*step(.59,lit)*.48);
  wall*=.76+.24*smoothstep(.02,.25,grad);
  float edge=grid(coord,.031);
  c=mix(wall,vec3(.34,.35,.38)*night,edge*.69);
  c+=vec3(.048,.045,.039)*grid(coord*vec2(2.,3.),.015);
  c*=.57+.43*smoothstep(0.,9.,P.y);
  c+=vec3(.08,.097,.12)*sheen*rim;
 }else if(m==LOUVER){
  c=mix(vec3(.154,.166,.179),vec3(.36,.38,.42),smoothstep(.12,.82,fract(P.y*3.6)))*night;
 }else if(m==GUIDE){
  c=vec3(1.05,.676,.389)*(.24+.85*lights);
 }else if(m==GRASS){
  c=vec3(.074,.104,.089)*(.72+.62*rough)*night;
 }else if(m==WARM||m==ICE){
  c=m==WARM?vec3(1.08,.86,.63):vec3(.34,.78,1.);
  c*=.21+.81*lights;
 }else if(m==CELL){
  c=mix(vec3(.153,.19,.24),vec3(.405,.439,.49),.73*grid(P.xz/vec2(4.7,7.6),.032));
  c+=vec3(.065,.055,.048)*seed(floor(P.xz/vec2(4.7,7.6)));
  c+=environment(mirrorRay,1.8)*(.21+.42*rim)*sheen+gold*sheen*glint(mirrorRay,106.)*.42;
  c+=vec3(.04,.048,.065)*fadeDetail*grid(P.xz/vec2(.79,1.27),.04);
  c*=night;
 }else{
  float h=P.y;
  c*=.973+.051*random;
  c*=.58+.42*smoothstep(0.,8.,h);
  if(m==ROOF||m==RIM||m==METAL||m==BRONZE||m==SLATE){
   float polished=m==METAL||m==RIM||m==BRONZE?1.:.35;
   vec3 env=environment(mirrorRay,3.1);
   vec3 brushed=m==BRONZE?vec3(.92,.65,.45):vec3(.92,.979,1.05);
   float spec=.59*glint(mirrorRay,m==ROOF?29.:84.);
   c+=brushed*sheen*((.23+.46*rim)*polished*env+gold*.55*spec);
   c+=sheen*polished*.032*(rough-.52)*fadeDetail;
   c+=vec3(.12,.11,.093)*rim;
   if(n.y>.65)c+=vec3(.09,.084,.081)*(1.-.73*grid(P.xz/5.,.022));
   if(m==ROOF) c+=vec3(.115,.057,.011)*max(0.,-D.x)*(1.-dusk)*abs(n.y);
  }
  if(m==ROOF&&n.y>.75){
   float sheet=seed(floor(P.xz/vec2(5.,8.)));
   c+=.033*(sheet-.5);
  }
  if(m==STONE){
   float seam=grid(vec2(st.x*.29,h*.34),.021);
   c*=1.-.17*seam-.047*rough*fadeDetail;
   c+=gold*lights*.19*pow(max(0.,1.-fract(h/6.)),6.);c+=gold*.12*lights*exp(-abs(h-5.5)*.17);
  }
  if(m==WALK||m==SAND){c*=1.25-.16*grid(P.xz/vec2(3.,2.),.025);c*=.88+.23*seed(floor(P.xz/vec2(3.,2.)));}
  c*=mix(vec3(1.),vec3(.47,.61,.82),dusk);
 }
 if(m!=ICE&&m!=WARM&&m!=LEAF&&m!=SIGNAGE){
  float occ=(1.-field.b)*(1.-smoothstep(.7,28.,P.y));
  c*=1.-.43*occ*(1.-dusk);
  c+=vec3(1.,.618,.31)*lights*field.g*.255*exp(-abs(P.y)*.14);
 }
 float fog=smoothstep(175.,2050.,dist)*.30;
 c=mix(c,mix(vec3(.36,.327,.328),vec3(.113,.169,.253),dusk),fog);
 if(horizon>0.)c=mix(c,sky(D),horizon);
 c *= 1.-.075*smoothstep(.15,.92,abs(D.y));
 c=max(vec3(.0),c);
 c=c*(1.024+.03*smoothstep(.1,.58,c.g))-.004;
 c*=gain;
 vec3 over=max(vec3(0.),c-.72);
 c=min(c,.72)+.282*(1.-exp(-3.6*over));
 gl_FragColor=vec4(c,1.);
}`;
const vert=`attribute float part;attribute vec3 tint;varying float M;varying vec3 P,N,B;varying vec2 st;
void main(){P=position;N=normal;M=part;B=tint;st=uv;
 if(part>98.)P+=cameraPosition;
 gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}`;
let renderer,controls,sceneBuilt=false,uniforms,anim=null,frame=0,prev=0,tour=false,step=0,selected=0,stopped=false,renderNeeded=true;
let targetScale=1,points,skyMesh;
const meshTargets=[];
function decode(encoded){
 const raw=atob(encoded);
 const bytes=new Uint8Array(raw.length);
 for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
 return bytes;
}
async function inflate(encoded){
 const stream=new Blob([decode(encoded)]).stream().pipeThrough(new DecompressionStream('gzip'));
 return new Response(stream).arrayBuffer();
}
async function loadGeometry(data){
 const bytes=new Uint8Array(await inflate(data));
 const headerSize=new DataView(bytes.buffer).getUint32(0,true);
 const header=JSON.parse(new TextDecoder().decode(bytes.subarray(4,4+headerSize)));
 // Restore transposed IEEE-754 bytes and delta-encoded indices.
 let offset=4+headerSize;
 const attrs=[];
 for(const [components,count,isIndex] of header.streams){
  const values=new Uint32Array(components*count);
  const raw=new Uint8Array(values.buffer);
  for(let channel=0;channel<components*4;channel++){
   for(let i=channel;i<raw.length;i+=components*4)raw[i]=bytes[offset++];
  }
  if(isIndex)for(let i=1;i<count;i++)values[i]+=values[i-1];
  attrs.push(isIndex?values:new Float32Array(values.buffer));
 }
 return {header,attrs}
}
function getTex(blob){
 return new Promise((resolve,reject)=>{
  const url=URL.createObjectURL(blob);
  new T.TextureLoader().load(url,t=>{
   URL.revokeObjectURL(url);t.flipY=false;t.anisotropy=Math.min(2,renderer.capabilities.getMaxAnisotropy());
   resolve(t)
  },undefined,reject)
 })
}
function join({header,attrs}){
 const total=attrs[0].length/3;
 const rgb=new Uint8Array(total*3),ids=new Uint8Array(total);
 let first=0;
 for(const [material,count,color] of header.groups){
  ids.fill(material,first,first+count);
  for(let i=3*first;i<3*(first+count);i+=3){
   rgb[i]=color[0];rgb[i+1]=color[1];rgb[i+2]=color[2]
  }
  first+=count;
 }
 const materialNames=header.names;
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.BufferAttribute(attrs[0],3));
 g.setAttribute('normal',new T.BufferAttribute(attrs[1],3));
 g.setAttribute('uv',new T.BufferAttribute(attrs[2],2));
 g.setAttribute('part',new T.BufferAttribute(ids,1));
 g.setAttribute('tint',new T.BufferAttribute(rgb,3,true));
 g.setIndex(new T.BufferAttribute(attrs[3],1));
 if(meshTargets.length){
  const extra=new T.Mesh(g,meshTargets[0].material);
  meshTargets.push(extra);
  scene.add(extra);
  return;
 }
 let source=frag;
 materialNames.forEach((m,i)=>source=source.replace(new RegExp('\\b'+m.toUpperCase()+'\\b','g'),String(i)));
 const mat=new T.ShaderMaterial({extensions:{derivatives:true},vertexShader:vert,fragmentShader:source,side:T.DoubleSide,uniforms});
 const model=new T.Mesh(g,mat);scene.add(model);meshTargets.push(model);
 const s=new T.SphereGeometry(4000,36,20);
 s.setAttribute('part',new T.BufferAttribute(new Uint8Array(s.attributes.position.count).fill(99),1));
 s.setAttribute('tint',new T.BufferAttribute(new Uint8Array(s.attributes.position.count*3),3));
 skyMesh=new T.Mesh(s,mat);skyMesh.frustumCulled=false;skyMesh.renderOrder=5;scene.add(skyMesh)
}
async function occlusionMap(data,width,height){
 const pixels=new Uint8Array(await inflate(data));
 const t=new T.DataTexture(pixels,width,height,T.RGBAFormat);
 t.minFilter=T.LinearFilter;t.magFilter=T.LinearFilter;t.needsUpdate=true;return t
}
function swapTexture(name,texture){
 const old=uniforms[name].value;
 uniforms[name].value=texture;
 old.dispose();
 request()
}
function enhance(){
 const download=document.createElement('script');
 download.src=detailURL;
 download.fetchPriority='low';
 download.onload=async()=>{
  download.remove();
  const data=window.campusDetail;
  delete window.campusDetail;
  try{
   const extra=await loadGeometry(data.mesh);
   data.mesh=null;
   join(extra);
   request();
   swapTexture('occlusion',await occlusionMap(data.light,1024,576));
   data.light=null;
  }catch(error){console.warn('Detail layer',error)}
 };
 download.onerror=()=>download.remove();
 document.head.append(download);
 if(location.protocol==='file:')return;
 for(const [key,path] of Object.entries({photo:src[1],atlas:src[0],trees:'./src/tree.png'})){
  fetch(path,{priority:'low'}).then(response=>{
   if(!response.ok)throw Error(response.status);
   return response.blob()
  }).then(getTex).then(texture=>swapTexture(key,texture)).catch(()=>{});
 }
}
function lighting(){
 const g=new T.BufferGeometry();
 const lamps=layout.lamps.map(([x,z,h])=>[x,h+.3,z]);
 const strengths=lamps.map(()=>1);
 for(const [x,z,w,d,a,h] of layout.pads){
  if(w>55){lamps.push([x,5,(z+d*.5+7)*1.1]);strengths.push(1.5)}
  if(w>31)for(let i=-w/2+3;i<w/2-1;i+=5)for(let sign of [-1,1]){
   let q=(d/2+1.42)*sign;
   lamps.push([x+i*Math.cos(a)-q*Math.sin(a),h-.1,(z+q*Math.cos(a)+i*Math.sin(a))*1.1]);strengths.push(.21)
  }
 }
 g.setAttribute('strength',new T.Float32BufferAttribute(strengths,1));
 g.setAttribute('position',new T.Float32BufferAttribute(lamps.flat(),3));
 points=new T.Points(g,new T.ShaderMaterial({uniforms,transparent:true,depthWrite:false,blending:T.AdditiveBlending,vertexShader:`
 uniform float resolution;attribute float strength;varying float intensity;
 void main(){intensity=strength;vec4 v=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*v;gl_PointSize=clamp(resolution*25./-v.z,3.,84.);}`,fragmentShader:`
 uniform float lights;varying float intensity;
 void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(1.,.59,.23,lights*intensity*(.64*exp(-4.7*d)+.97*exp(-25.*d)));}`}));
 scene.add(points)
}

const icons={map:'M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2zm6-2v16m6 2V5',sun:'M12 7a5 5 0 1 0 .01 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1',image:'M3 4h18v16H3zM3 17l6-7 5 6 3-3 4 4M16 8h.1',hide:'M4 9V4h5m6 0h5v5M4 15v5h5m6 0h5v-5',home:'M3 11l9-8 9 8M6 9v11h12V9M10 20v-7h4v7',plus:'M5 12h14M12 5v14',minus:'M5 12h14',close:'M6 6l12 12M6 18 18 6',play:'M8 5v14l11-7Z',pause:'M7 5h3v14H7zM14 5h3v14h-3z'};
const icon=k=>'<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+icons[k]+'"/></svg>';
document.querySelectorAll('[data-icon]').forEach(b=>b.insertAdjacentHTML('afterbegin',icon(b.dataset.icon)));
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
let fine=false,drag=false,paused=false,high=false,hold=0,src=[],tourSeq=[0,6,2,4,3,7,5,8,1];
let travel=false,running=false,scrubbing=false,returning=false,elapsed=0,speed=1,lens=50.78,chapter=-1;
const playClock=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(Math.floor(t%60)).padStart(2,'0');
function playUI(){
 const act=elapsed>=duration?'重新播放':running?'暂停巡游':'继续巡游';
 $('run').innerHTML=icon(running?'pause':'play');$('run').title=act;$('run').setAttribute('aria-label',act);
 $('caption').parentElement.querySelector('span').textContent=travel?'空港校区　·　全校巡游':'空港校区　·　三维漫游';
}
function seek(t){
 elapsed=Math.max(0,Math.min(duration,t));const j=chapterAt(elapsed);
 if(chapter!==j){
  chapter=j;selected=chapters[j][2];$('caption').textContent=chapters[j][1];
  $('counter').textContent='KONGGANG　/　0'+(j+1)+'　·　08';
  Array.from($('stops').children).forEach((b,i)=>b.setAttribute('aria-current',i===j?'step':'false'));
  const line=$('stops'),node=line.children[j];line.scrollLeft=node.offsetLeft-line.children[0].offsetLeft-(line.clientWidth-node.offsetWidth)*.5
 }
 $('stamp').textContent=playClock(elapsed)+' / 01:40';
 $('seek').value=elapsed;$('seek').style.setProperty('--done',elapsed+'%');
 if(elapsed>=duration){running=false;playUI()}
 move(frameAt(elapsed));uniforms.clockSec.value=elapsed;request()
}
function leaveFilm(){
 if(!travel)return;
 running=false;travel=false;scrubbing=false;returning=false;chapter=-1;
 $('ribbon').hidden=false;$('player').hidden=true;playUI();mark(-1);prev=0;request()
}
function beginFilm(auto=true){
 setStudy(false);
 if(!sceneBuilt)return;
 play(false);compare(false);panels();travel=true;prev=0;
 $('ribbon').hidden=true;$('player').hidden=false;
 running=auto;seek(0);playUI()
}
function runFilm(){
 if(!$('reference').hidden)compare(false);
 if(!travel){beginFilm();return}
 if(elapsed>=duration)seek(0);
 running=!running;prev=0;playUI();request()
}
function setStudy(on){
 if(!uniforms)return;
 uniforms.study.value=on?1:0;
 points.visible=!on;$('study').setAttribute('aria-pressed',on);
 $('study').textContent=on?'恢复材质':'查看素模';
 $('structure').setAttribute('aria-pressed',on);
 request()
}
function setupFilm(){
 $('structure').onclick=()=>{
  compare(false);if(running)runFilm();if(tour)play(false);
  panels($('modelPanel').hidden?'modelPanel':'')
 };
 $('study').onclick=()=>setStudy(!uniforms.study.value);
 for(let i=9;i<names.length;i++){
  let b=document.createElement('button');b.textContent=names[i];b.onclick=()=>{
   play(false);navigate(keyframes[i],i,1420);panels('modelPanel')
  };$('details').append(b)
 }

 $('journey').onclick=()=>beginFilm();$('run').onclick=runFilm;
 $('exit').onclick=()=>{leaveFilm();navigate(keyframes[0],0)};
 $('restart').onclick=()=>{running=true;prev=0;seek(0);playUI()};
 $('speed').onclick=()=>{
  const values=[1,1.5,2,.5];speed=values[(values.indexOf(speed)+1)%values.length];
  $('speed').textContent=speed+'×'
 };
 chapters.forEach(([t,name])=>{
  const b=document.createElement('button');b.textContent=name.split(' · ')[0];b.title=playClock(t)+'　'+name;
  b.onclick=()=>{prev=0;seek(t);playUI()};$('stops').append(b)
 });
 const track=$('seek');
 track.onpointerdown=()=>{scrubbing=true;returning=running;running=false;playUI()};
 track.oninput=()=>{prev=0;seek(+track.value)};
 track.onpointerup=track.onpointercancel=track.onlostpointercapture=()=>{
  if(!scrubbing)return;
  scrubbing=false;running=returning&&elapsed<duration;prev=0;playUI();request()
 };
}


const handheld=matchMedia("(pointer: coarse)").matches;
let budget=handheld?430000:670000,slow=0,fast=0;
function adapt(ms){
 if(ms>73){slow++;fast=0}else if(ms<46){fast++;slow=0}else{fast=0}
 if(slow>=7){budget=Math.max(358400,Math.round(budget*.75));slow=0}
 if(fast>=115&&budget<920000){budget=Math.min(920000,Math.round(budget*1.12));fast=0}
}
function resize(){
 if(!renderer)return;
 let w=innerWidth,h=innerHeight,cap=high?3686400:drag||anim||tour||running||scrubbing?budget:1670000;
 targetScale=Math.min(high?Math.max(1.4,devicePixelRatio||1):devicePixelRatio||1,high?2:1.55,Math.sqrt(cap/(w*h)));
 if(handheld)targetScale=Math.min(targetScale,Math.sqrt((high?1600000:960000)/(w*h)));
 let a=Math.round(targetScale*w),b=Math.round(targetScale*h);
 if(a!==canvas.width||b!==canvas.height)renderer.setSize(a,b,false);
 cam.aspect=w/h;cam.near=Math.max(2.8,Math.min(35,cam.position.y*.065));cam.fov=2*Math.atan(Math.tan(lens*Math.PI/360)*Math.min(1.72,Math.max(1,1.59/cam.aspect)))*180/Math.PI;cam.updateProjectionMatrix();
 if(uniforms)uniforms.resolution.value=b;
}
function request(){
 renderNeeded=true;
 if(sceneBuilt&&!frame&&!stopped&&!paused&&!document.hidden&&$('reference').hidden)frame=requestAnimationFrame(render)
}
function move(k){
 const [x,z,y,r,a,p,f=50.78]=k;lens=f;
 controls.target.set(x,y,z*1.1);
 cam.position.copy(controls.target).add(v(Math.sin(a)*Math.cos(p)*r,r*Math.sin(p),Math.cos(a)*Math.cos(p)*r));
 controls.update()
}
function state(){
 let d=cam.position.clone().sub(controls.target),q=controls.target;
 return [q.x,q.z/1.1,q.y,d.length(),Math.atan2(d.x,d.z),Math.asin(d.y/d.length())]
}
function mark(i){
 selected=i;
 $('counter').textContent='KONGGANG　/　'+(i<0?'FREE':String(i+1).padStart(2,'0'));
 $('caption').textContent=i<0?'自由视角':names[i];
 Array.from($('places').children).forEach((b,j)=>b.setAttribute('aria-pressed',i===j));
 if(i>=0&&i<9){
  const b=$('places').children[i];
  $('places').scrollTo({left:b.offsetLeft-$('places').children[0].offsetLeft-$('places').clientWidth/2+b.offsetWidth/2,behavior:reduced.matches?'instant':'smooth'})
 }
}
function navigate(k,i=-1,ms=1270){
 leaveFilm();
 if(!sceneBuilt)return;
 compare(false);panels();mark(i);
 const from=state(),to=k.slice();
 to[4]=from[4]+Math.atan2(Math.sin(to[4]-from[4]),Math.cos(to[4]-from[4]));
 anim={from,to,elapsed:0,ms:reduced.matches?1:ms};prev=0;request()
}
function play(flag){
 leaveFilm();clearTimeout(idleTimer);tour=flag;hold=0;
 $('play').innerHTML=icon(tour?'pause':'play');$('play').title=tour?'暂停轮播':'九景轮播';$('play').setAttribute('aria-label',$('play').title);
 if(tour){step=tourSeq.indexOf(selected);next()}else{anim=null;request()}
}
function next(){step=(step+1)%tourSeq.length;const i=tourSeq[step];navigate(keyframes[i],i,5100)}
let idleTimer;
function render(now){
 frame=0;if(!sceneBuilt||document.hidden||paused||stopped||!$('reference').hidden)return;
 const gap=prev?now-prev:50;
 if(gap<32){request();return}
 if((anim||running)&&prev)adapt(gap);
 prev=now;
 if(running)seek(elapsed+Math.min(gap,140)*.001*speed);
 if(anim){
  let {from,to,ms}=anim;anim.elapsed+=Math.min(92,gap);
  let f=Math.min(1,anim.elapsed/ms),u=f*f*(3-2*f),m=from.map((n,j)=>n+(to[j]-n)*u);
  if(!reduced.matches){
   let arc=Math.min(1,Math.hypot(from[0]-to[0],from[1]-to[1])/310)*Math.sin(Math.PI*u);
   m[3]+=52*arc;m[5]=Math.min(1.564,m[5]+.17*arc)
  }
  move(m);
  if(f===1){anim=null;if(tour){hold=1;idleTimer=setTimeout(()=>{if(tour&&hold&&!document.hidden&&!paused){hold=0;next()}},1750)}}
 }
 if(renderNeeded){
  high=fine&&!anim&&!drag&&!tour&&!running&&!scrubbing;resize();
  const q=controls.target;
  $('pin').style.left=q.x/20.48+'%';$('pin').style.top=q.z/12.672+'%';
  renderer.render(scene,cam);renderNeeded=false
 }
 if(anim||running)request();else prev=0
}
function panels(k){
 for(const [id,b] of [['panel','mood'],['plan','layoutBtn'],['modelPanel','structure']]){
  $(id).hidden=id!==k;$(b).setAttribute('aria-expanded',id===k)
 }
}
function compare(on){
 if(on){if(travel){running=false;playUI()}else play(false);panels();const i=selected===1?0:1;
  $('reference').src=src[i];$('tag').textContent=(i?'图二 · 取景参考':'图一 · 布局参考')+'　再次点原图返回'
 }
 $('reference').hidden=!on;$('tag').hidden=!on;$('compare').setAttribute('aria-pressed',on);if(!on)request()
}
function immersive(flag){panels();$('shell').hidden=flag;if(flag)canvas.focus()}
function grade(){
 for(const id of ['gain','dusk','lights','sheen']){
  const l=$(id);l.nextElementSibling.value=l.value+'%';if(uniforms)uniforms[id].value=l.value/100
 }
 request()
}
function wake(){
 prev=0;
 if(document.hidden||paused){cancelAnimationFrame(frame);frame=0}
 else if(tour&&hold){clearTimeout(idleTimer);hold=0;next()}else request()
}
function setup(){
 setupFilm();
 names.slice(0,9).forEach((name,i)=>{let b=document.createElement('button');b.textContent=name;b.onclick=()=>{play(false);navigate(keyframes[i],i)};$('places').append(b)});
 $('play').onclick=()=>play(!tour);
 $('home').onclick=()=>{setStudy(false);play(false);navigate(keyframes[0],0)};
 for(let id of ['plus','minus'])$(id).onclick=()=>{play(false);const q=state();q[3]=Math.max(64,Math.min(1500,q[3]*(id==='plus'?.75:1.33)));navigate(q,selected,420)};
 $('layoutBtn').onclick=()=>{$('map').src=src[0];compare(false);panels($('plan').hidden?'plan':'')};
 $('mood').onclick=()=>{setStudy(false);compare(false);panels($('panel').hidden?'panel':'')};
 $('compare').onclick=()=>compare($('reference').hidden);
 $('mapbox').onclick=e=>{
  const b=$('map').getBoundingClientRect(),x=2048*(e.clientX-b.x)/b.width,z=1152*(e.clientY-b.y)/b.height;
  play(false);navigate([x,z,17,300,.52,.665])
 };
 $('hide').onclick=()=>immersive(true);
 document.querySelectorAll('.close').forEach(b=>b.onclick=()=>panels());
 for(const id of ['gain','dusk','lights','sheen'])$(id).oninput=grade;
 $('detail').onclick=()=>{$('detail').setAttribute('aria-pressed',fine=!fine);request()};
 $('reset').onclick=()=>{for(const id of ['gain','dusk','lights','sheen'])$(id).value=$(id).defaultValue;grade()};
 let tap;
 addEventListener('pointerdown',e=>{if($('shell').hidden)tap=e},true);
 addEventListener('pointerup',e=>{if(tap&&Math.hypot(e.clientX-tap.clientX,e.clientY-tap.clientY)<6)immersive(false);tap=null});
 addEventListener('keydown',e=>{
  if(e.metaKey||e.ctrlKey||e.altKey)return;
  if(e.key==='Escape'){immersive(false);compare(false);panels()}
  if(e.key.toLowerCase()==='h')immersive(!$('shell').hidden);
  if(e.target.matches('input')&&!(e.target.id==='seek'&&e.key===' '))return;
  if(e.key===' '&&(travel||!e.target.closest('button,a'))){e.preventDefault();if(travel)runFilm();else play(!tour);return}
  if(travel&&['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();seek(elapsed+(e.key==='ArrowLeft'?-5:5));return}
  if(['ArrowLeft','ArrowRight'].includes(e.key)){let i=(selected+(e.key==='ArrowRight'?1:-1)+names.length)%names.length;play(false);navigate(keyframes[i],i)}
 });
 canvas.ondblclick=e=>{
  const r=new T.Raycaster();r.setFromCamera(new T.Vector2(e.clientX*2/innerWidth-1,1-e.clientY*2/innerHeight),cam);
  const p=r.ray.intersectPlane(new T.Plane(v(0,1,0),0),v(0,0,0));if(!p)return;
  let k=state();navigate([p.x,p.z/1.1,12,Math.max(105,k[3]*.63),k[4],Math.max(.4,k[5])])
 };
 addEventListener('resize',request);document.addEventListener('visibilitychange',wake);
 canvas.addEventListener('contentvisibilityautostatechange',e=>{paused=e.skipped;wake()});
 if(!('contentVisibility' in canvas.style)&&'IntersectionObserver' in window)new IntersectionObserver(([e])=>{paused=!e.isIntersecting;wake()}).observe(canvas)
}
function fail(e){
 console.warn(String(e));stopped=true;sceneBuilt=false;
 try{renderer?.dispose()}catch{}
 $('wait').hidden=true;$('shell').hidden=true;
 $('reference').src=src[1]||'./src/shot.jpg';$('reference').hidden=false
 $('error').hidden=false;
 $('error').innerHTML='当前设备没有可用的三维渲染环境，已停止绘制。<br><a href="Konggang.html">返回光影漫游</a> <button id="see">查看图一</button>';
 $('see').hidden=!src.length; $('see').onclick=()=>{const p=$('reference');p.src=p.getAttribute('src')===src[0]?src[1]:src[0];$('see').textContent=p.getAttribute('src')===src[0]?'查看图二':'查看图一'}
}
async function init(){
 if(!window.DecompressionStream){
  location.replace('./Konggang.html');
  return
 }
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();fail('WebGL context lost')});
 renderer=new T.WebGLRenderer({canvas,antialias:true,powerPreference:'low-power',alpha:false});
 renderer.debug.onShaderError=(gl,program,vs,fs)=>{throw Error(gl.getShaderInfoLog(vs)+gl.getShaderInfoLog(fs))};
 src=['./src/map.jpg','./src/shot.jpg'];
 const [core,atlas,photo,trees,crest,occlusion]=await Promise.all([
  loadGeometry(startup.mesh),
  ...startup.textures.map(value=>getTex(new Blob([decode(value)],{type:'image/webp'}))),
  getTex(new Blob([decode(startup.logo)],{type:'image/png'})),
  occlusionMap(startup.light,256,144)
 ]);
 startup=null;
 controls=new OrbitControls(cam,canvas);
 controls.enableDamping=false;controls.minDistance=63;controls.maxDistance=1520;controls.minPolarAngle=.006;controls.maxPolarAngle=1.41;controls.screenSpacePanning=false;
 controls.addEventListener('start',()=>{drag=true;if(!travel)play(false);panels()});
 canvas.addEventListener('wheel',()=>{if(travel)leaveFilm()},{passive:true,capture:true});
 canvas.addEventListener('pointermove',e=>{if(travel&&drag&&(e.buttons||e.pointerType==='touch')&&Math.hypot(e.movementX,e.movementY)>0)leaveFilm()},{capture:true});
 controls.addEventListener('end',()=>{drag=false;request()});
 controls.addEventListener('change',()=>{
  let q=controls.target;const clipped=v(T.MathUtils.clamp(q.x,95,1960),T.MathUtils.clamp(q.y,0,75),T.MathUtils.clamp(q.z,89,1160));
  cam.position.add(clipped.clone().sub(q));q.copy(clipped);request()
 });
 uniforms={crest:{value:crest},occlusion:{value:occlusion},study:{value:0},sheen:{value:1},clockSec:{value:0},atlas:{value:atlas},trees:{value:trees},photo:{value:photo},dusk:{value:0},lights:{value:1},gain:{value:1},resolution:{value:1}};
 join(core);lighting();setup();move(keyframes[0]);mark(0);play(false);grade();resize();
 if(location.hash==="#clean")immersive(true);
 if(location.hash==="#details"){move(keyframes[9]);mark(9);panels('modelPanel')}
 sceneBuilt=true;
 if(location.hash==='#tour')beginFilm(!reduced.matches);
 resize();renderer.render(scene,cam);$('wait').hidden=true;
 requestAnimationFrame(()=>requestAnimationFrame(enhance))
}
init().catch(fail)
