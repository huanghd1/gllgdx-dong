"""Image 1 plan space. Pixel units before glTF scene scaling, +X right, +Z south."""
from math import *
import os,json,random,struct
from pathlib import Path
from array import array
from PIL import Image
os.chdir(Path(__file__).resolve().parent)
random.seed(2718)
U=random.uniform
K=1.10
# base PBR values for Blender. The web viewer adds its own twilight lighting.
palette=dict(site='ffffff',stone='b9ad9f',rim='d7d3cc',glass='364552',dark='454752',deck='657181',metal='928f91',roof='979eab',cell='374655',warm='ffe0ab',ice='9aeaff',walk='584e49',asphalt='282a30',grass='213028',line='b6c6d0',water='0985ba',track='066686',leaf='b6b9ae',bronze='876d5d',coolglass='234c67',court='335566',sand='948676',hall='2b3645',signage='ffffff',lake='146675',slate='5b616b',guide='ffa764',louver='7c838b',kerb='a59f94',ochre='daa65d')
groups={};zone='00 Terrain'; shells=[]
def put(mat,p,uv=None):
 pos,nor,tex,idx=groups.setdefault((zone,mat),(array('f'),array('f'),array('f'),array('I')))
 base=len(pos)//3
 verts=[(x,h,z*K) for x,z,h in p]
 a,b,c=verts[:3]
 u,v,w=[b[i]-a[i] for i in range(3)];j,k,l=[c[i]-a[i] for i in range(3)]
 t=(v*l-w*k,w*j-u*l,u*k-v*j);q=hypot(*t)
 if q<1e-7:return
 if uv is None:uv=[(x/2048,z/1152) for x,z,h in p]
 for pt,st in zip(verts,uv):
  pos.extend(pt);tex.extend(st);nor.extend([i/q for i in t])
 for i in range(1,len(verts)-1):idx.extend((base,base+i,base+i+1))
def rect(x,z,w,d,a=0,r=0,sub=None):
 c,s=cos(a),sin(a);p=[]
 for i,(sx,sz) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
  steps=sub or (7 if r>1.1 else 3)
  for j in range(steps+1 if r else 1):
   angle=(i+j/steps)*pi/2
   u=sx*(w*.5-r)+r*cos(angle);v=sz*(d*.5-r)+r*sin(angle)
   p.append((x+c*u-s*v,z+s*u+c*v))
 return p
def top(path,h,m):
 put(m,[(x,z,h) for x,z in reversed(path)])
def sides(path,y,h,m):
 for i,(x,z) in enumerate(path):
  X,Z=path[(i+1)%len(path)]
  width=hypot(X-x,(Z-z)*K)
  put(m,[(X,Z,y),(x,z,y),(x,z,h),(X,Z,h)],[(0,y),(width,y),(width,h),(0,h)])
def slab(path,y,h,m,cap=None):
 sides(path,y,h,m)
 top(path,h,cap or m)
def box(x,z,w,d,y,h,m,a=0,r=0,cap=None):
 slab(rect(x,z,w,d,a,r),y,h,m,cap)
def band(x,z,w,d,y,wid,m,a=0,r=0):
 outer=rect(x,z,w,d,a,r);inner=rect(x,z,w-2*wid,d-2*wid,a,max(.12,r-wid) if r else 0,7 if r>1.1 else 3)
 for i in range(len(outer)):
  put(m,[(*p,y) for p in [outer[i-1],inner[i-1],inner[i],outer[i]]])
def ell(x,z,rx,rz,N=40,off=0,sweep=tau):
 return [(x+rx*cos(off+sweep*i/N),z+rz*sin(off+sweep*i/N)) for i in range(N+(sweep<tau))]
def stroke(path,y,w,m):
 for (x,z),(X,Z) in zip(path,path[1:]):
  if hypot(x-X,z-Z)<.01:continue
  top(rect((x+X)/2,(z+Z)/2,hypot(x-X,z-Z)+w*.27,w,atan2(Z-z,X-x)),y,m)
def hill(x,z):
 # Low hills only outside the level building pads. No heights inferred from the paintings.
 f=lambda t:max(0,min(1,t))
 u=f((255-z)/240)*f((abs(x-733)-50)/260)
 v=f((x-1110)/260)*f((490-z)/195)
 return (u*.42+v*.66)*(32+13*sin(x*.017+z*.01)+7*cos(z*.059+x*.023)+2*sin(z*.084-x*.16))
for z in range(0,1152,16):
 for x in range(0,2048,16):
  p=[(i,j,hill(i,j)) for i,j in [(x,z),(x,z+16),(x+16,z+16),(x+16,z)]]
  put('site',p)
def roofhip(x,z,w,d,y,lift=5,a=0):
 e=rect(x,z,w,d,a);b=rect(x,z,max(w-d*.85,w*.12),d*.09,a)
 for i in range(4):put('roof',[(*e[i-1],y),(*b[i-1],y+lift),(*b[i],y+lift),(*e[i],y)])
 top(b,y+lift,'metal')
def member(a,b,w,m,thick=None):
 # Rectangular section beam with cut ends, local coordinates x,z,y.
 dx,dz,dy=[q-p for p,q in zip(a,b)]
 g=hypot(dx,dz)
 if g<1e-6:return
 L=hypot(g,dy);h=(thick or w)*.5
 u=(-dz/g*w*.5,dx/g*w*.5,0)
 v=(-dx/g*dy/L*h,-dz/g*dy/L*h,g/L*h)
 def ring(P):
  return [tuple(y+i*f+j*k for y,f,k in zip(P,u,v)) for i,j in [(1,1),(1,-1),(-1,-1),(-1,1)]]
 A,B=ring(a),ring(b)
 for j in range(4):put(m,[A[j-1],A[j],B[j],B[j-1]])
 put(m,A);put(m,B[::-1])
def reveal(outer,inner,high,low,m):
 assert len(outer)==len(inner)
 for j in range(len(outer)):
  put(m,[(*outer[j-1],high),(*outer[j],high),(*inner[j],low),(*inner[j-1],low)])
def wallgrid(x,z,w,d,h,a,r,recess,kind):
 # Discrete U-channel mullions on four sides. Depth varies by bay.
 c,s=cos(a),sin(a)
 for side in range(4):
  width=(d if side%2 else w)
  span=width-2*r
  if span<4:continue
  half=(w if side%2 else d)*.5
  A=a+side*pi/2;U,V=cos(A),sin(A)
  def point(u,v):return (x+u*U-v*V,z+u*V+v*U)
  n=max(2,round(span/(3.62 if kind==3 else 4.65)))
  for j in range(1,n):
   u=span*(j/n-.5)
   primary=(j%3==0)
   b=.22 if primary else .105
   y=half-recess-.035
   front=half+(.68 if primary else -.14)
   k=[point(u-b,y),point(u-b,front),point(u+b,front),point(u+b,y)]
   sides(k,2.2,h-.23,'metal' if not primary else 'stone')
   if primary:
    sides([point(u-b*1.4,front-.04),point(u+b*1.4,front-.04),point(u+b*1.4,front+.14),point(u-b*1.4,front+.14)],2.23,h-.23,'rim')
  for y in range(6,h,6):
   # Cove between floor slab and vision glass; shade the actual underside.
   lip=half+.42
   A1,A2=point(-span/2,half-recess),point(span/2,half-recess)
   B1,B2=point(-span/2,lip),point(span/2,lip)
   put('slate',[(*A1,y-.76),(*A2,y-.76),(*B2,y-.38),(*B1,y-.38)])
   put('metal',[(*B1,y-.38),(*B2,y-.38),(*B2,y-.18),(*B1,y-.18)])
def tower(x,z,w,d,h,a=0,r=0,kind=0):
 # glazed skin, spandrels, columns, recessed plant deck, penthouses, light coves
 h=round(h/6)*6; c,s=cos(a),sin(a)
 def local(u,v):return (x+c*u-s*v,z+s*u+c*v)
 def block(u,v,b,t,y,Y,m,rad=0,cap=None):
  box(*local(u,v),b,t,y,Y,m,a,rad,cap)
 shells.append((x,z,w,d,a,h))
 block(0,1,w+8,d+9,0,.5,'walk',r+1 if r else 0)
 block(0,0,w+2,d+2,.5,2.3,'dark',r)
 detailed=(w>58 or (z>550 and w>22) or (x>910 and w>28))
 bay=.76 if detailed else .24
 pane=rect(x,z,w-bay*2,d-bay*2,a,max(.35,r-bay) if r else 0,7 if r>1.1 else 3)
 sides(pane,2.26,h,'coolglass' if kind==2 else 'glass')
 if detailed:
  wallgrid(x,z,w,d,h,a,r,bay,kind)
  if r>=5:
   # Curved glazing follows a concentric grid around each corner.
   for su,sv in [(1,1),(1,-1),(-1,1),(-1,-1)]:
    for j in range(1,round(r*.39)+1):
     theta=(j/(round(r*.39)+1))*pi/2
     A=a+atan2(cos(theta)*su,-sin(theta)*sv)-pi/2
     px,pz=local(su*(w/2-r+(r-bay+.19)*cos(theta)),sv*(d/2-r+(r-bay+.19)*sin(theta)))
     box(px,pz,.56,.165,2.29,h-1.4,'metal',a+atan2(sv*sin(theta),su*cos(theta)))
  reveal(rect(x,z,w+1.45,d+1.45,a,r),pane,h-1.5,h-1.5,'slate')
  reveal(rect(x,z,w+2.52,d+2.52,a,r),rect(x,z,w+1.45,d+1.45,a,r),h-.89,h-1.46,'bronze')
  for sign in [-1,1]:
   for u in (-1,1):
    block(u*(w/2-r-1.05),sign*(d/2-.18),.85,1.61,.57,h-.5,'stone')
    block(u*(w/2-r-1.05),sign*(d/2+.74),.58,.31,1.77,h-.75,'metal')
 for y in range(6,h,6):
  reveal(rect(x,z,w+.65,d+.65,a,r),pane,y+.18,y+.18,'deck')
  sides(rect(x,z,w+.65,d+.65,a,r),y-.3,y+.17,'deck' if y%12 else 'metal')
  if not detailed:reveal(rect(x,z,w+.65,d+.65,a,r),pane,y-.30,y-.30,'slate')
 n=max(2,round((w-2*r)/12))
 for j in range(n+1):
  u=(j/n-.5)*(w-r*2-1.8)
  for sg in (-1,1):
   fat=j in (0,n) or (kind==3 and j%2==0)
   block(u,sg*d*.5,1.45 if fat else .54,1.7 if fat else .84,1.1,h+.45,'stone' if fat else 'metal')
 for sg in (-1,1):
  for j in range(1,max(2,round(d/10))):
   block(sg*w/2,(j/round(max(d/10,2))-.5)*(d-r*2),1,.76,2,h,'stone')
  if kind in (1,3):
   b=min(13,w*.19)
   block(sg*(w/2-b/2-r-.3),0,b,d+3,1,h+1.9,'stone',.72,'roof')
   for k in (-1,1):
    mid=sg*(w/2-b/2-r-.3)
    block(mid,k*(d/2+1.55),b*.63,.26,4,h-.1,'glass')
    for y in range(6,h,6):block(mid,k*(d/2+1.81),b*.72,.7,y-.26,y+.12,'rim')
    for q in [-1,0,1]:block(mid+b*q*.3,k*(d/2+1.78),.29,.56,3.56,h-.19,'bronze')
    block(mid,k*(d/2+1.82),b*.93,.98,h-.17,h+.49,'rim')
 block(0,0,w+1.5,d+1.5,h-1.55,h-.91,'dark',r)
 block(0,0,w+2.2,d+2.2,h-.34,h+.85,'metal',r,'roof')
 block(0,0,w+2.52,d+2.52,h-.89,h+.11,'warm' if kind!=2 else 'ice',r)
 band(x,z,w+2,d+2,h+.88,1.05,'rim',a,r)
 # Raised cap, metal reveals and a narrow line under the soffit.
 if w>42:
  band(x,z,w+1.8,d+1.8,h+1.21,.35,'metal',a,r)
  sides(rect(x,z,w+1.8,d+1.8,a,r),h+.875,h+1.21,'rim')
  for sign in [-1,1]:
   for u in [-w*.31,w*.31]:
    block(u,sign*(d*.5+.48),.25,.6,1.16,h-.2,'bronze')
 if detailed:
  # Inner and outer faces of a capped parapet.
  R=rect(x,z,w+1.1,d+1.1,a,max(.24,r-.35) if r else 0)
  sides(R,h+.86,h+1.21,'slate')
  for side in [-1,1]:
   for u in (-.41,.41):
    block(w*u,side*d*.5,1.5,1.26,.52,2.71,'slate')
 if kind==4:
  roofhip(x,z,w+2,d+2,h+1,5,a);return
 if w>24 and d>=11:
  block(0,0,w*.67,d*.57,h+.86,h+1.44,'dark',0,'cell')
  for j in [-1,1]:
   block(0,j*d*.31,w*.7,1,h+1,h+1.7,'rim')
  if w>62:
   for j in range(-3,4):block(j*w*.091,0,.39,d*.56,h+1.41,h+1.84,'metal')
  for j in range(min(5,int(w/28))):
   block(-w*.4+3.5*j,-d*.17,2.95,4.5,h+.9,h+2.52,'metal',0,'deck')
   if detailed and j<3:
    X,Z=local(-w*.4+3.5*j,-d*.17)
    slab(ell(X,Z,1.13,1.05,8),h+2.52,h+2.86,'rim','dark')
    for t in range(3):
     A=a+t*pi/3;u=cos(A);v=sin(A)
     member((X-u,Z-v,h+2.92),(X+u,Z+v,h+2.92),.121,'metal')
  if w>62:
   block(w*.34,1,w*.11,d*.52,h+1,h+3.8,'stone',0,'roof')
   block(w*.34,d*.26+.06,w*.085,.21,h+1.44,h+3.52,'louver')
   for j in (-1,1):
    block(-w*.32,j*d*.2,w*.18,.38,h+1.42,h+1.98,'rim')
   block(0,d*.5+2,14,6.8,6,7.1,'metal',0,'deck')
   for j in [-5,-2.5,0,2.5,5]:
    block(j,d*.5+1.12,.18,.21,1,5.94,'rim')
    block(j,d*.5+1.64,.14,5.9,7.08,7.31,'metal')
   for sign in [-1,1]:
    block(sign*7,d*.5+5.6,.18,5.8,2,2.27,'metal')
    for q in (3.4,7.5):block(sign*7,d*.5+q,.18,.2,.46,2.05,'metal')
   for u in (-6,6):block(u,d*.5+4,.78,.78,.55,6.2,'stone')
   block(0,d*.5+.4,11,.48,1,5.9,'hall')
   block(0,d*.5+5.3,14,.24,5.9,6.26,'warm')
   for j in range(4):block(0,d*.5+6+j*.74,14+j*.8,1,.1,1.15-j*.25,'stone')
   for sign in (-1,1):
    for u in (1.13,3.62):
     block(sign*u,d*.5+1.36,.12,.34,1.86,3.45,'bronze')
    member((*local(sign*6.7,d*.5+5.5),2.75),(*local(sign*6.7,d*.5+9),1.94),.17,'metal')
    block(sign*6.7,d*.5+8.79,.16,.18,.27,1.95,'metal')
   block(0,d*.5+1.19,10.6,.27,4.87,5.09,'metal')
   block(0,d*.5+4.88,14,.85,5.7,6,'slate')
   put('slate',[(*local(u,d*.5+v),5.97) for u,v in ((-7,-.5),(-7,5.25),(7,5.25),(7,-.5))])
def link(x,z,X,Z,h=16,w=8):
 a=atan2(Z-z,X-x);d=hypot(X-x,Z-z)
 for y,Y,m in [(h-1,h,'deck'),(h,h+5,'glass'),(h+5,h+5.74,'metal'),(h+4.6,h+5,'warm')]:box((x+X)/2,(z+Z)/2,d,w,y,Y,m,a)
 for k in range(1,ceil(d/5)):
  along=d*k/ceil(d/5)
  for q in [-w/2,w/2]:
   box(x+along*cos(a)-q*sin(a),z+along*sin(a)+q*cos(a),.35,.4,h,h+5,'rim',a)
 for side in (-1,1):
  def pt(u,q,h):return (x+u*cos(a)-q*sin(a),z+u*sin(a)+q*cos(a),h)
  q=side*(w/2+.27)
  member(pt(0,q,h+.77),pt(d,q,h+.77),.25,'metal')
  member(pt(0,q,h+4.34),pt(d,q,h+4.34),.25,'slate')
  count=ceil(d/8.)
  for k in range(count):
   Y=3.49 if k%2 else 0
   member(pt(k*d/count,q,h+.81+Y),pt((k+1)*d/count,q,h+4.30-Y),.31,'metal')
  # Cap the truss with two rails and connect its gussets to the edge beam.
  for height in (h-.76,h+5.52):
   member(pt(0,q,height),pt(d,q,height),.46,'metal',.24)
  for k in range(count+1):
   station=d*k/count
   gusset_height=h+(.8 if k%2==0 else 4.28)
   box(*pt(station,q+side*.18,0)[:2],.88,.18,gusset_height-.36,gusset_height+.36,'bronze',a)
   for delta in (-.22,.22):
    bolt=pt(station+delta,q+side*.31,gusset_height)
    box(bolt[0],bolt[1],.12,.12,gusset_height-.12,gusset_height+.12,'rim',a)
   member(pt(station,q,h-.87),pt(station,q-side*.84,h-1.63),.28,'slate')
 for k in range(count+1):
  station=d*k/count
  member(pt(station,-w/2,h-1.22),pt(station,w/2,h-1.22),.4,'slate',.52)
  member(pt(station,-w/2,h+5.81),pt(station,w/2,h+5.81),.23,'rim',.17)
 put('deck',[pt(0,-w/2,h-1),pt(d,-w/2,h-1),pt(d,w/2,h-1),pt(0,w/2,h-1)])
zone='01 Academic quadrangle'
for x,z,w,d,h,a,r,k in [(927,578,155,27,48,.036,12,1),(939,656,134,25,36,.008,8,1),(929,736,143,27,36,.025,11,1),(1086,737,118,24,36,.03,8,2),(1232,737,119,23,36,-.025,9,1),(928,810,142,26,36,.04,9,1),(1085,817,112,23,36,.045,7,1),(1221,815,124,24,36,-.018,9,1)]:
 tower(x,z,w,d,h,a,r,k)
link(985,737,1037,737);link(1085,751,1085,805,13);link(1228,746,1228,806,19)
zone='02 Grand court'
tower(1139,590,115,32,60,0,6,3)
tower(1138,589,79,19,66,0,1,4)
for x in [1082,1193]:
 tower(x,608,26,44,48,0,4,4)
 tower(x,669,28,25,30,0,3,4)
 tower(x,648,20,16,36,0,3,4)
 link(x,625,x,652,18,11)
tower(1138,664,77,19,30,0,1,0)
for x in range(1110,1171,10):
 box(x,607,2.9,4.7,1,60,'rim')
box(1139,609,70,6,58,60,'stone')
for x in (1094,1185):
 box(x,602,1.5,17,44,51,'stone')
for x in (1112,1166):
 for j in [-1,1]:box(x+j*1.62,610,.67,.94,2,58,'rim')
for x in [1086,1190]:
 for j in range(-1,2):box(x+j*6,682,.9,1,2.5,28,'metal')
for x in (1099,1178):
 box(x,675,2,5,1,32,'stone')
box(1139,677,20,7,7,10,'stone')
for x in range(1131,1149,3):box(x,680,.36,.46,1,7.5,'bronze')
box(1139,612,71,.52,58.4,59.3,'warm')
for x in [1082,1193]:
 for z in [628,681]:
  box(x,z,26,.6,28,29,'warm')
for z in (612,606):
 put('stone',[(1105,z,60),(1173,z,60),(1139,z,70)])
# Terraced entrance, front stonework and layered triangular cornices
for side in [-1,1]:
 xa=1139+side*35
 for t in (0,1.05,1.5):
  put('warm' if t==1.05 else 'rim',[(xa,613.3,59+t),(1139,613.3,69+t),(1139,613.3,70+t),(xa,613.3,60+t)])
 put('roof',[(xa,613.3,61.5),(1139,613.3,71.5),(1139,597,71.5),(xa,597,61.5)])
 put('stone',[(xa,613,59),(1139,613,69),(1139,613,59)])
 for x in (1082+side*10,1193+side*10):
  box(x,670,2.9,26,.5,29,'stone')
  box(x,683,3.4,1,25,26.3,'rim')
  box(x,683,3.4,1,.5,3,'dark')
 for x in (1082,1193):
  if side>0:
   box(x,682,22,1,1,5,'sand')
   box(x,682,26,1.2,5,5.85,'rim')
   for dx in (-6,0,6):
    arch=ell(x+dx,0,2.15,2.15,12,0,pi)
    put('hall',[(x+dx+2.15,682.68,.7)]+[(X,682.68,2.37+Y) for X,Y in arch]+[(x+dx-2.15,682.68,.7)])
    box(x+dx,682.75,.15,.23,.7,4.38,'bronze')
 for k in range(2):
  x=1138+side*(9+k*2)
  box(x,680,1.15,1.55,.4,10.6,'stone')
  box(x,680,1.78,1.87,9.4,10.8,'rim')
  box(x,680,1.78,1.87,1,2.7,'sand')
box(1138,679,24,7.4,10.76,11.32,'warm')
box(1138,679,25,8.1,11.36,12.3,'rim')
for i in range(8):box(1138,682+i*1.1,27+i,1.3,.01,2.24-i*.26,'stone')
box(1138,679,24,10,7,8,'metal')
for x in (1128,1148):box(x,682,1.2,1.2,.7,7,'stone')
top(rect(1139,691,134,23),.30,'walk')
top(rect(1139,695,34,16),.39,'sand')
for x in range(1080,1200,5):
 top(rect(x,692,.17,21),.43,'metal')
for i in (-1,1):
 for k in range(6):
  x=1139+i*(21+7*k)
  box(x,695,5.7,3,.32,1,'stone',0,0,'grass')
  if k%2:box(x,692,.5,.5,.39,5.4,'bronze');box(x,692,1,1,5.45,6.05,'warm')
# Courtyard stone caps, colonnade plinths and gable flashings
for x in range(1110,1171,10):
 for y in (2,54,56):
  box(x,607,4.15,5.86,y,y+1.42,'stone')
 for q in (-1,1):
  box(x+q*.94,609.46,.16,.32,4.1,53.96,'bronze')
for q in (-1,1):
 member((1139,613.91,72.08),(1139+q*35.87,613.91,61.7),1.16,'rim',.84)
 member((1139,613.97,68.54),(1139+q*28.18,613.97,60.53),.51,'bronze',.56)
 for x in [1082+q*10,1193+q*10]:
  for y in (1.2,6.3,26.1):box(x,681,3.6,3.25,y,y+.76,'rim')
 for x in range(1128,1149,4):
  member((x,674,12.42),(x,682.77,12.42),.29,'metal')
for i in range(9):
 box(1139,687+i*.9,31,1.04,.11,2.32-.23*i,'sand')
for x in (1126,1152):
 member((x,686,4.15),(x,695,2.04),.19,'bronze')
 for j in range(4):box(x,686+3*j,.23,.23,.3,4.03-.69*j,'metal')
zone='03 Arena and north wing'
tower(665,464,122,57,30,0,2,3)
roofhip(665,464,124,59,31,6)
for s in [-1,1]:
 put('cell',[(665+s*58,441,32.6),(665+s*58,487,32.6),(665+s*33,464,37.2)])
for x in [606,733]:tower(x,467,11,51,24,0,0,0)
for x in range(620,716,9):
 box(x,494,1.1,2.2,1,30,'stone')
box(665,498,31,9,8,9,'metal')
for x in range(612,724,5):
 box(x,493.68,.37,.9,3,29.65,'bronze')
for z in (436.7,492.):
 box(665,z,120,.95,30.95,31.9,'rim')
for x in range(651,682,6):
 box(x,498,.56,9.65,9,9.45,'rim')
for x in (649,681):box(x,501.8,1.1,1.1,1.4,8,'stone')
for x in (623,707):
 for j in range(5):box(x,496,20,.76,9+j*.83,9.28+j*.83,'metal')

for i in range(7):
 box(665,503+i*1.12,32+i*2,1.26,.12,1.88-.24*i,'sand')
for x in [653,659,665,671,677]:
 box(x,497,5.65,1.1,1,8,'hall')
 for sign in (-1,1):box(x+sign*2.76,497.65,.25,.3,1,8,'rim')
 box(x,502.6,5.7,.24,7.59,8,'warm')
for x in [607,725]:
 for j in range(5):box(x,493.5,8,.88,12+2.42*j,12.48+2.42*j,'metal')
# Roof crown, ribs and a steel truss with returns below the entrance canopy.
for x in [610+i*5 for i in range(23)]:
 for side in (-1,1):
  length=max(.0,min(1.,(62-abs(x-665))/25.))
  member((x,464+side*29.3,31.18),(x,464+side*(29.3-26.45*length),31.2+length*6.05),.31,'metal')
for i in range(12):
 y=7.05 if i%2 else 8.08
 member((649+i*2.66,502.54,y),(649+(i+1)*2.66,502.54,15.13-y),.144,'bronze')
member((649,502.54,7.02),(681,502.54,7.02),.25,'metal')
# Recessed glazing, transoms and paired pull handles below the arena canopy.
for center in (653,659,665,671,677):
 box(center,497.86,5.46,.33,2,6.71,'coolglass')
 box(center,498.1,5.74,.43,6.64,6.97,'rim')
 box(center,498.12,.2,.31,1.98,6.64,'metal')
 for sign in (-1,1):
  handle=center+sign*.43
  box(handle,498.53,.12,.17,3.15,4.59,'bronze')
  for level in (3.22,4.42):
   box(handle,498.33,.12,.43,level,level+.1,'rim')
for x in (647,683):
 member((x,502,3.76),(x,512,2.58),.21,'metal')
 for j in range(5):box(x,502+j*2.5,.18,.18,.34,3.72-j*.28,'metal')
for z in [358,396]:tower(674,z,208,15,36,0,6)
for x in [579,770]:
 tower(x,377,18,42,36,0,5)
 for z in (359,395):slab(ell(x,z,8,7,12),36.9,39,'rim','cell')
zone='04 East terraces'
for x,z,w,d,h,a in [(968,349,126,32,42,.016),(972,408,120,16,36,.007),(935,475,91,28,42,-.01),(1043,476,74,29,42,-.016),(896,390,21,88,36,.012),(1026,415,21,84,36,.015),(982,313,32,24,24,.7),(1075,349,27,18,16,-.05)]:
 tower(x,z,w,d,h,a,2,1)
link(972,476,1014,476,13,12)
zone='05 North residences'
for x,z,w,d,h,a in [(455,299,88,20,36,-.13),(565,293,73,20,36,-.05),(628,297,64,22,36,.25),(729,282,83,25,36,.005),(731,318,76,22,30,0),(788,277,56,15,30,-.45),(823,231,58,16,24,-.52)]:
 tower(x,z,w,d,h,a,2)
zone='06 West gardens'
for x,z,w,d,h,a in [(303,391,146,24,36,0),(256,443,67,18,30,-.03),(357,443,73,19,30,-.01),(228,468,21,37,30,.12),(373,475,22,41,30,.06),(310,490,133,18,30,.044),(311,552,129,26,36,.02),(253,573,22,44,30,.14),(375,571,22,48,30,-.08),(267,634,25,35,30,.04),(350,612,73,18,30,0),(377,636,25,53,30,.03),(325,656,121,21,30,.04),(325,723,110,29,24,.03),(339,789,123,25,30,-.05),(348,858,122,26,24,-.21),(554,657,32,130,30,.016),(492,668,58,107,30,.018),(460,611,39,16,18,.63),(464,793,19,80,24,.015),(559,787,21,85,24,.05),(506,797,68,18,24,0),(508,833,63,16,24,.02),(506,767,20,40,24,.03)]:
 tower(x,z,w,d,h,a,min(5,d*.15,w*.16),0)
zone='07 Lakeside labs'
for x,z,w,d,h,a in [(1613,649,129,17,36,.02),(1664,667,22,48,36,-.1),(1643,699,75,29,30,.015),(1588,718,24,91,24,.07),(1640,772,102,19,36,.04),(1630,809,107,18,30,-.32),(1775,698,112,20,30,.04),(1816,720,28,64,30,-.23),(1784,761,105,25,36,-.38),(1666,796,22,23,30,-.18),(1656,737,26,22,30,0)]:
 tower(x,z,w,d,h,a,2,4 if x==1643 else 0)
link(1670,705,1723,705,12);link(1680,780,1742,776,10)

zone='08 Track and field'
def loop(rx,rz):
 return ell(701,630,rx,rz,32,pi,pi)+ell(701,768,rx,rz,32,0,pi)
slab(loop(80,67),.05,.62,'track')
top(loop(62,51),.69,'water')
for j in range(8):
 a=loop(62+j*2.36,52+j*1.98)
 stroke(a+[a[0]],.78,.49 if j in [0,7] else .24,'ice' if j in (0,7) else 'line')
band(701,698,116,164,.83,.55,'line')
stroke([(643,698),(759,698)],.83,.48,'line')
circle=ell(701,698,17,15)
stroke(circle+[circle[0]],.83,.46,'line')
for z,s in [(616,1),(780,-1)]:
 stroke([(671,z),(671,z+s*21),(731,z+s*21),(731,z)],.83,.47,'line')
 for x in [692,710]:box(x,z,.38,.4,.7,5,'rim')
 box(701,z,18,.42,4.7,5.1,'rim')
for i in range(4):
 a=(i-1.5)*.463
 x,z=701+90*sin(a),636-82*cos(a)
 for j in range(6):
  box(x+j*1.9*sin(a),z-j*1.9*cos(a),40,2.1,.1,j*1.06+1.2,'deck',a)
 box(x,z,40,14,13.4,14.45,'metal',a,0,'coolglass')
 box(x-6*sin(a),z+6*cos(a),40,.62,12.8,13.5,'ice',a)
 for j in [-17,17]:box(x+j*cos(a),z+j*sin(a),.7,1,.1,13.8,'metal')
for z in [666,695,723]:
 box(602,z,18,24,.4,4,'glass')
 box(602,z,20,25,4,5,'ice',0,0,'cell')
for x,z in [(459,495),(522,491),(494,375),(492,413)]:
 w,d=(53,87) if x in [459,522] else (90,32)
 top(rect(x,z,w,d),.4,'court')
 band(x,z,w-3,d-3,.48,.4,'line')
 stroke([(x-w/2,z),(x+w/2,z)],.48,.42,'line')
 for i in [-1,1]:
  top(rect(x,z+i*(d*.5-6),12,9),.49,'bronze')
  if d>45:
   box(x,z+i*(d*.5-3),.46,.46,.46,6,'rim')
   box(x,z+i*(d*.5-4),4,.35,5.4,7.3,'metal')
zone='09 Promenade'
def bend(points):
 out=[points[0]]
 for i in range(1,len(points)-1):
  a,b,c=points[i-1:i+2]
  radius=min(18,dist(a,b)*.39,dist(b,c)*.39)
  def toward(q):return [k+(j-k)*radius/dist(q,b) for k,j in zip(b,q)]
  p=toward(a);q=toward(c)
  if dist(p,q)>1.997*radius:out.append(b);continue
  for j in range(5):
   t=j*.25
   out.append(tuple((1-t)**2*x+2*t*(1-t)*y+t*t*z for x,y,z in zip(p,b,q)))
 out.append(points[-1]);return out
roads=[]
def paving(p,w,lanes=0,rail=False):
 p=bend(p)
 offset=0

 # Construct joined plan strips with mitered corners
 edges=[]
 for i,(x,z) in enumerate(p):
  prev=p[max(0,i-1)];nxt=p[min(len(p)-1,i+1)]
  a=atan2(nxt[1]-prev[1],nxt[0]-prev[0]);edges.append((x,z,-sin(a),cos(a)))
 for A,B in zip(edges,edges[1:]):
  def edge(pt,s,h):
   x,z,u,v=pt;return (x+s*u,z+s*v,h)
  def strip(l,r,h,m):put(m,[edge(A,l,h),edge(A,r,h),edge(B,r,h),edge(B,l,h)])
  roads.append((*A[:2],*B[:2],w))
  seg=dist(A[:2],B[:2])
  put('asphalt',[edge(A,-w/2,.118),edge(A,w/2,.118),edge(B,w/2,.118),edge(B,-w/2,.118)],[(0,offset),(w,offset),(w,offset+seg),(0,offset+seg)])
  offset+=seg
  for sign in [-1,1]:
   o=w/2*sign
   strip(o,o+sign*.68,.256,'kerb')
   put('slate',[edge(A,o,.114),edge(B,o,.114),edge(B,o,.256),edge(A,o,.256)])
   outer=o+sign*(3.94 if w>11 else 2.17)
   strip(o+sign*.68,outer,.185,'walk')
   # Chamfer the outside of the kerb and close the vertical sidewalk fascia.
   put('kerb',[edge(A,o+sign*.68,.256),edge(B,o+sign*.68,.256),
               edge(B,o+sign*.76,.185),edge(A,o+sign*.76,.185)])
   put('slate',[edge(A,outer,.185),edge(B,outer,.185),edge(B,outer,0),edge(A,outer,0)])
   if seg>12 and (w>10 or rail):
    for step in range(1,ceil(seg/4.5)):
     section=step/ceil(seg/4.5)
     joint=[f+(g-f)*section for f,g in zip(A,B)]
     stroke([edge(joint,o+sign*.77,0)[:2],edge(joint,outer,0)[:2]],.198,.061,'slate')
   strip(o-sign*.04,o-sign*.42,.16,'slate')
   strip(o-sign*.89,o-sign*1.14,.215,'line')
   if rail:strip(o+sign*.17,o+sign*.49,.293,'guide' if A[0]>1280 else 'ice')
   if lanes>1:strip(.26*sign,.48*sign,.215,'ochre')
  if lanes:
   L=hypot(A[0]-B[0],A[1]-B[1])
   for k in range(max(1,round(L/10))):
    for j in range(1,lanes):
     u=w*(j/lanes-.5)
     if lanes>2 and abs(u)<.01:continue
     e=edge(A,u,0);f=edge(B,u,0)
     stroke([(e[0]+(f[0]-e[0])*s,e[1]+(f[1]-e[1])*s) for s in [(k+.2)/max(1,round(L/10)),(k+.61)/max(1,round(L/10))]],.2,.27,'line')
def road(p,w,rail=False):
 paving(p,w*.91,1 if w<16 else 2,rail)
 for (x,z),(X,Z) in zip(p,p[1:]):
  a=atan2(Z-z,X-x);d=hypot(X-x,Z-z)
  for s in [-1,1]:
   n=max(1,int(d/39))
   for j in range(n):
    u=(j+.35)/n;t=s*(w*.5+1.65)
    f=x+(X-x)*u-sin(a)*t;g=z+(Z-z)*u+cos(a)*t
    box(f,g,.34,.34,0,6,'dark')
    box(f,g,1.3,1.3,5.93,6.42,'warm')
    box(f,g,1.48,1.48,6.42,6.67,'dark')
    box(f,g,.69,.69,.22,1.12,'slate')
    lamps.append((f,g*K,6.34))
lamps=[]
road([(1318,928),(1318,867),(1316,774),(1315,721)],22,True)
road([(405,548),(414,654),(425,780),(434,870),(489,872),(615,864),(789,854),(833,855),(1026,863),(1172,870),(1318,878)],14)
road([(827,855),(824,755),(824,629),(824,549)],11,True)
road([(424,571),(471,562),(550,548),(629,532),(701,526),(765,527),(909,542),(1037,550),(1118,540),(1270,516),(1344,514),(1515,545),(1573,550),(1615,596)],18,True)
road([(1318,879),(1408,878),(1471,875),(1538,864),(1635,848),(1700,832),(1842,790)],15,True)
road([(428,364),(552,351),(688,341),(783,340),(799,399),(779,444),(774,514)],10)
road([(560,355),(566,524)],11);road([(417,374),(407,498),(410,546)],10)
road([(386,362),(248,366),(209,371),(183,399),(165,454),(179,497),(207,543)],12)
road([(1015,553),(1016,708)],10);road([(833,706),(1012,710),(1271,713)],11)
road([(1538,864),(1554,762),(1549,724),(1511,666),(1498,579)],10)
paving([(211,1005),(477,952),(626,928),(765,923),(951,935),(1112,947),(1269,954),(1384,957),(1463,954),(1581,944),(1692,919),(1826,871),(1956,817),(2048,762)],55,6)
paving([(431,870),(352,887),(277,905)],11)
paving([(407,539),(470,532),(524,524),(559,506)],9)
paving([(832,550),(824,519),(839,497),(858,464),(862,432)],10)


paving([(1317,781),(1284,779)],9)
paving([(1320,707),(1380,663),(1445,684),(1512,705),(1555,723)],6)
paving([(1543,855),(1635,849),(1713,832)],8)
paving([(1873,775),(1853,686),(1795,672),(1700,676),(1631,598),(1572,546)],10)


paving([(835,780),(1008,781),(1141,777),(1289,780)],9)
paving([(1009,705),(1009,863)],8)
paving([(1156,704),(1153,863)],8)
paving([(1252,538),(1244,577),(1237,621),(1246,665),(1276,694),(1303,707),(1315,725)],11)
paving([(1358,530),(1353,571),(1374,619),(1383,656),(1363,688),(1334,706),(1316,723)],11)
# Textured landing aprons, intersection masks, arrows and crossings.
for x,z,w,d in [(665,506.5,126,25),(1310,689,61,20),(1310,700,43,9),(1137,690,123,18),(1309,594,30,12)]:
 top(rect(x,z,w,d,0,3),.292,'walk')
for x,z,w,d in [(1317,878,42,19),(1315,718,29,23),(1317,782,24,12),(1318,929,22,6),(827,705,18,15),(1014,707,15,16),(1156,711,16,15),(827,854,18,15),(1011,780,15,14),(1153,779,14,13),(407,543,20,22),(825,538,20,18),(668,529,12,20)]:
 top(rect(x,z,w,d,0,min(w,d)*.19),.302,'asphalt')
for x,z,w in [(1316,741,15),(1318,855,16),(1318,894,15),(825,840,9)]:
 for i in range(9):
  top(rect(x-w/2+i*w/8,z,w*.064,4),.337,'line')
for x,z,k in [(1322,813,1),(1312,754,-1),(1313,841,-1),(1322,902,1),(1321,765,1)]:
 top(rect(x,z,.53,5),.32,'line')
 put('line',[(x-1.37,z-k*1.8,.32),(x+1.37,z-k*1.8,.32),(x,z-k*5.4,.32)])
# Splitter at the central fork and two recessed turn pockets.
for j in (-1,1):
 for step in range(5):
  top(rect(1316+j*(2.1+step*.71),718-step*1.44,2.76,.37,-.42*j),.356,'ochre')
 top(rect(1317+j*10.2,878,3.18,.36),.356,'line')
 for zz in (888,867):top(rect(1317+j*5.1,zz,7.8,.42),.358,'line')
for x,z in ((1308,753),(1326,802),(1318,875),(1318,819)):
 slab(ell(x,z,.68,.65,12),.26,.34,'dark','louver')
for x in (1302,1331):
 for j in range(9):
  z=748+12*j
  box(x,z,.65,11.7,.18,.39,'kerb')
  if j%2==0:
   box(x,z,1.25,1.78,.37,.49,'slate')
   for k in range(5):box(x,z-.64+k*.32,1.07,.119,.48,.56,'metal')
for x in (1298,1335):
 top(rect(x,793,12,141),.134,'grass')
for i in range(9):
 top(rect(659+1.65*i,529,.95,14,-.10),.37,'line')
for x in (620,634,694,708):
 box(x,509,10.5,3,.29,1.19,'stone',0,.7,'grass')
 for sg in (-1,1):
  box(x+sg*3.4,511.66,.54,.84,.27,1.18,'slate')
 for j in range(3):box(x,511.27+j*.43,8.2,.34,1.11,1.34,'bronze')
for i in range(6):
 top(rect(1306+i*4.25,695,3.5,12),.374,'sand')
for x in (1291,1332):
 for z in (687,698):
  box(x,z,5.8,2,.3,1.36,'stone',0,0,'grass')

for j in [-1,1]:
 for i in range(18):
  x=1316+j*13.4;z=757+i*5.7
  if i%4==0:
   box(x,z,1.23,1.9,.2,.29,'louver')
for x in (1230,1401):
 top(rect(x,918,146,12),.23,'walk')
 for j in range(-7,8):
  top(rect(x+j*9.8,918,.15,12),.26,'metal')
for x in (1217,1421):box(x,905,78,11,0,7,'glass',0,0,'roof')
for x,a in [(1281,-.32),(1355,.32)]:box(x,904,30,13,0,8,'stone',a,0,'roof')
for x in (1281,1355):
 for side in [-1,1]:
  q=x+side*8
  box(q,905,4,12,.4,6,'dark')
for x in (1299,1337):box(x,898,2,2,.2,14,'metal')
for x in (1217,1421):
 box(x,904,79,12.7,6.9,7.55,'metal',0,0,'roof')
 for j in range(-3,4):box(x+j*11,911,.9,.75,.12,7.25,'stone')
 box(x,911,77,.53,6.3,6.74,'warm')
box(1276,916,40,3.8,.15,6.75,'dark',0,.56,'metal')
put('signage',[(1295,918,1.14),(1257,918,1.14),(1257,918,6.26),(1295,918,6.26)],[(1,1),(0,1),(0,0),(1,0)])
for x,a in [(1281,-.32),(1355,.32)]:
 for j in range(-4,5):
  u=j*3.1
  box(x+u*cos(a)-6.66*sin(a),904+6.66*cos(a)+u*sin(a),.28,.6,.27,7.92,'bronze',a)
 box(x,904,31,14,7.75,8.45,'rim',a,0,'slate')
 box(x-sin(a)*7,904+cos(a)*7,30,.35,7.36,7.71,'warm',a)
for x in [1304,1331]:
 box(x,904,4,7,.3,4.7,'glass')
 box(x,904,5.2,8,4.7,5.3,'rim')
for x in (1304,1331):
 box(x,904,5.46,8.2,5.3,5.48,'metal')
 for s in (-1,1):box(x+s*1.97,907.5,.22,1,.3,4.69,'rim')
for x in (1299,1337):
 box(x,898,2.32,2.32,13.8,14.43,'warm')
 box(x,898,2.86,2.86,.2,1.32,'dark')
for x in (1299,1337):
 for y in [1,12,13.64]:box(x,898,2.6,2.6,y,y+.24,'bronze')
 for side in (-1,1):box(x+side*.64,899.21,.28,.55,.54,13.72,'slate')
for x in (1304,1331):
 box(x,907.54,3.81,.86,1.16,1.6,'stone')
 box(x,907.54,3.73,.73,3.69,3.89,'rim')
 for j in (-1,0,1):box(x+j*1.22,907.84,.17,.35,1.12,4.37,'metal')
for q in (-1,1):
 box(1276,916+1.86*q,41,.66,.3,.84,'metal')
 box(1276,916+1.86*q,41,.66,6.8,7.02,'metal')
box(1276,916,41,4.26,6.73,6.88,'slate')
for i in range(10):top(rect(1309+i*2,920,1.1,5),.34,'line')
for x in (1306,1330):
 for j in range(4):
  slab(ell(x,914+j*3,.34,.34,8),.23,1.64,'bronze','rim')
  slab(ell(x,914+j*3,.36,.36,8),1.3,1.47,'warm')
for x in (1254,1296):
 box(x,917,1.45,4.7,.25,7.54,'slate')
 box(x,917,1.62,4.94,7.48,7.77,'metal')

for rx,rz,h,m in [(23,20,.55,'walk'),(17,15,1,'stone'),(15,13,1.2,'dark'),(11,9,1.75,'sand')]:
 slab(ell(1307,637,rx,rz,30),.12,h,m)
for i in range(12):
 t=i*pi/6
 stroke([(1307+23*cos(t),637+20*sin(t)),(1307+60*cos(t),637+56*sin(t))],.24,1.2,'walk')
for i in range(3):box(1307,637,6-i,6-i,1.8+i*4,5.8+i*4,'bronze',pi/4*i)
for j in range(3):box(1304+j*2.5,569,1,1,.2,8,'stone')
slab(ell(1307,569,15,13,24),.05,.72,'walk')
# Water tracing follows the original shoreline.
path=[(1351,787),(1350,769),(1364,733),(1393,713),(1408,689),(1446,696),(1496,715),(1528,743),(1525,774),(1505,803),(1477,838),(1437,838),(1406,827),(1381,807)]
for i in range(len(path)):
 x,z=path[i-1];X,Z=path[i];D=hypot(X-x,Z-z);a=atan2(Z-z,X-x)
 box((X+x)/2,(Z+z)/2,D+.6,1.12,.14,.94,'slate',a)
 for k in range(ceil(D/8)):
  f=k/ceil(D/8)
  box(x+(X-x)*f,z+(Z-z)*f,.28,.28,.84,2.15,'bronze')
 box((X+x)/2,(Z+z)/2,D,.22,2,2.24,'metal',a)
for i in range(len(path)):put('lake',[(1432,766,.72),(*path[i],.72),(*path[i-1],.72)])
# Reflective studs along the lakeside safety rail and inset bridge lights.
for x,z in path:
 box(x,z,.47,.47,2.16,2.53,'ice')
for x,z,X,Z,w in roads:
 if (x>1300 and z>=800 and w>10) or (1200<x<1426 and 517<z<721):
  dx,dz=X-x,Z-z
  ln=hypot(dx,dz);count=max(1,round(ln/5.6))
  for i in range(count):
   for sgn in (-1,1):
    f=(i+.5)/count;off=(w/2-1.27)*sgn/ln
    box(x+dx*f-dz*off,z+dz*f+dx*off,1.08,.37,.22,.41,'warm',atan2(dz,dx))
def onroad(x,z):
 for X,Z,E,F,w in roads:
  r=w*.5+1.95
  if not (min(X,E)-r<x<max(X,E)+r and min(Z,F)-r<z<max(Z,F)+r):continue
  dx,dz=E-X,F-Z
  f=min(1,max(0,((x-X)*dx+(z-Z)*dz)/(dx*dx+dz*dz)))
  if hypot(x-X-f*dx,z-Z-f*dz)<r:return True
 return False
# Circular planted curb and segmented stone edging in the garden.
for j in range(32):
 a=tau*j/32;b=tau*(j+1)/32
 member((1307+23.56*cos(a),637+20.35*sin(a),.76),(1307+23.56*cos(b),637+20.35*sin(b),.76),.64,'kerb',.44)
for i in range(10):
 a=i*pi/5
 x=1307+cos(a)*28;z=637+sin(a)*26
 box(x,z,2.3,7,.31,1.12,'bronze',a)
 box(x+cos(a),z+sin(a),.32,7,1,1.91,'bronze',a)
for x in [1302,1331]:
 for z in range(743,888,23):
  box(x,z,2.6,4,.12,.7,'sand',0,0,'grass')
plants=[]
zone='10 Canopy'
with Image.open('map.jpg') as im:
 im.load()
 for z in range(131,958,10):
  for x in range(109,1933,10):
   X=x+U(-4,4);Z=z+U(-4,4)
   rr,g,b=im.getpixel((int(X),int(Z)))
   if g>64 or g<rr or b>g+10 or g<13 or (Z<232 and random.random()<.48):continue
   if any(abs(X-u)<w/2+1 and abs(Z-v)<d/2+1 for u,v,w,d,a,_ in shells):continue
   if 1303<X<1330 and 708<Z<930:continue
   if 1073<X<1206 and 680<Z<705:continue
   if 1240<X<1415 and 895<Z<928:continue
   t=hill(X,Z)-.25;h=U(9,18) if Z>315 and X<1540 else U(13,26)
   j=random.choice([0,0,1,2]);r=h*U(.37,.52);ang=U(0,pi)
   if onroad(X,Z) or (627<X<700 and 486<Z<538):continue
   plants.append((X,Z,h))
   for a in (ang,ang+pi/2):
    s=r*sin(a);c=r*cos(a)
    put('leaf',[(X-c,Z-s,t),(X+c,Z+s,t),(X+c,Z+s,t+h),(X-c,Z-s,t+h)],[(j/3,1),((j+1)/3,1),((j+1)/3,0),(j/3,0)])
print('blocks',len(shells),'lights',len(lamps),'tris',sum(len(v[-1])//3 for v in groups.values()))
Path('layout.json').write_text(json.dumps(dict(lamps=[[round(c,2) for c in a] for a in lamps],pads=shells),separators=(',',':')))
import export_scene
export_scene.write(groups,palette)

from bake import bake
bake(shells,lamps,plants)


