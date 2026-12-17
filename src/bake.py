"""One shared 2-unit texel lookup. R contact visibility, G lamp irradiance,
B grazing sunlight visibility, A proxy height for reflection lookup."""
import math, gzip
from pathlib import Path
from math import sin,cos,hypot
def bake(pads,lamps,plants):
 w,h=1024,576
 data=bytearray([255,0,255,0])*(w*h)
 def stamp(x,z,r,luminous,canopy=0):
  for j in range(max(0,int((z-r)/2)),min(h,int((z+r)/2)+1)):
   for i in range(max(0,int((x-r)/2)),min(w,int((x+r)/2)+1)):
    dd=((i*2+1-x)**2+(j*2+1-z)**2)/(r*r)
    if dd>=1:continue
    k=4*(j*w+i)
    if luminous:
     data[k+1]=min(255,data[k+1]+int(luminous*(1-dd)**3))
    else:
     data[k]=min(data[k],int(149+106*dd))
     data[k+3]=max(data[k+3],int(canopy*2.55*(1-dd)**.43))
 for x,z,H in plants:stamp(x,z,H*.55,0,H)
 for x,z,y in lamps:stamp(x,z/1.1,14,192)
 for x,z,b,d,a,H in pads:
  C=cos(a);S=sin(a);R=.5*hypot(b,d)+18
  if b>62:stamp(x-S*(d/2+6),z+C*(d/2+6),18,247)
  for j in range(max(0,int((z-R)/2)),min(h,int((z+R+H*.48)/2)+1)):
   for i in range(max(0,int((x-R)/2)),min(w,int((x+R+H*.92)/2)+1)):
    dx=2*i+1-x;dz=2*j+1-z;u=dx*C+dz*S;v=-dx*S+dz*C
    k=(j*w+i)*4;gap=max(abs(u)-b/2,abs(v)-d/2)
    if gap<14:data[k]=min(data[k],int(255-211*max(0,1-max(gap-2,0)/12)**1.65))
    if gap<0:data[k+3]=max(data[k+3],round(H*2.55))
    su=.92*C+.48*S;sv=-.92*S+.48*C
    t=min(H,max(0,(u*su+v*sv)/(su*su+sv*sv)))
    shade=max(abs(u-t*su)-b/2,abs(v-t*sv)-d/2)
    if shade<9:data[k+2]=min(data[k+2],int(122+133*max(0,shade)/9))
 Path('lighting.gz').write_bytes(gzip.compress(data,4,mtime=0))

