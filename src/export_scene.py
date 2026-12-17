import json,struct
from pathlib import Path
def write(groups,palette):
 data=bytearray()
 js=dict(asset=dict(version='2.0',generator='Konggang Dusk / parametric model'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],images=[],textures=[])
 def push(buf):
  i=len(js['bufferViews']);js['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(buf)))
  data.extend(buf);data.extend(bytes(-len(data)%4));return i
 for path,mime in [('map.jpg','jpeg'),('tree.png','png'),('emblem.png','png')]:
  js['images'].append(dict(bufferView=push(Path(path).read_bytes()),mimeType='image/'+mime))
  js['textures'].append(dict(source=len(js['textures'])))
 for m,hex in palette.items():
  base=[(c/255)**2.2 for c in bytes.fromhex(hex)]
  rough,metal={'glass':(.24,.21),'coolglass':(.19,.25),'cell':(.27,.38),'lake':(.17,.07),
   'metal':(.34,.78),'bronze':(.39,.74),'rim':(.38,.48),'deck':(.54,.39),'roof':(.48,.32),
   'stone':(.8,.015),'louver':(.49,.68),'hall':(.27,.17),'slate':(.71,.09)}.get(m,(.87,0))
  pbr=dict(baseColorFactor=base+[1],roughnessFactor=rough,metallicFactor=metal)
  a=dict(name=m,doubleSided=True,pbrMetallicRoughness=pbr)
  if m in ('warm','ice','guide'):a['emissiveFactor']=base
  if m in ('site','leaf'):pbr['baseColorTexture']=dict(index=int(m=='leaf'))
  if m=='signage':pbr['baseColorTexture']=dict(index=2);a.update(alphaMode='MASK',alphaCutoff=.3)
  if m=='leaf':a.update(alphaMode='MASK',alphaCutoff=.36)
  js['materials'].append(a)
 def attr(data,n,idx=False,limits=False):
  ac=dict(bufferView=push(data.tobytes()),componentType=5125 if idx else 5126,type=['','SCALAR','VEC2','VEC3'][n],count=len(data)//n)
  if limits:ac.update(min=[min(data[k::3]) for k in range(3)],max=[max(data[k::3]) for k in range(3)])
  js['accessors'].append(ac);return len(js['accessors'])-1
 for zone in dict.fromkeys(k[0] for k in groups):
  sub=[]
  for (z,m),(p,n,t,i) in groups.items():
   if z!=zone:continue
   assert len(p)==len(n)==len(t)*3//2 and max(i)<len(p)//3 and len(i)%3==0
   sub.append(dict(attributes=dict(POSITION=attr(p,3,limits=True),NORMAL=attr(n,3),TEXCOORD_0=attr(t,2)),indices=attr(i,1,True),material=list(palette).index(m)))
  j=len(js['nodes']);js['nodes'].append(dict(mesh=j,name=zone,scale=[.68]*3))
  js['scenes'][0]['nodes'].append(j);js['meshes'].append(dict(name=zone,primitives=sub))
 js['buffers']=[dict(byteLength=len(data))]
 meta=json.dumps(js,separators=(',',':')).encode()
 meta+=b' '*(-len(meta)%4)
 with open('Konggang-Dusk.glb','wb') as out:
  out.write(struct.pack('<4s4I',b'glTF',2,28+len(meta)+len(data),len(meta),0x4e4f534a));out.write(meta)
  out.write(struct.pack('<2I',len(data),0x004e4942));out.write(data)
 print(len(data),'bytes')
