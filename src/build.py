"""Build an interactive base scene followed by a lossless geometry layer."""
from pathlib import Path
from array import array
from base64 import b64encode
from io import BytesIO
import gzip, hashlib, json, os, struct
from PIL import Image
os.chdir(Path(__file__).resolve().parent)
def read(p):return Path(p).read_text(encoding='utf-8-sig')
def encode(data):return b64encode(data).decode('ascii')
def compressed(data):return encode(gzip.compress(data,6,mtime=0))
def preview(path,size):
 with Image.open(path) as image:
  image.thumbnail((size,size),Image.Resampling.LANCZOS)
  out=BytesIO()
  image.save(out,'WEBP',quality=78,method=3)
  return encode(out.getvalue())
raw=Path('Konggang-Dusk.glb').read_bytes()
length=struct.unpack_from('<I',raw,12)[0]
meta=json.loads(raw[20:20+length])
binary=memoryview(raw)[length+28:]
names=[m['name'] for m in meta['materials']]
primary={'site','asphalt','glass','coolglass','roof','dark','warm','water','lake','track','cell','line','court','ice','guide','signage'}
def attr(index):
 view=meta['bufferViews'][meta['accessors'][index]['bufferView']]
 start=view['byteOffset']
 return binary[start:start+view['byteLength']]
def geometry(base):
 groups=[]
 streams=[bytearray() for _ in range(3)]
 indices=array('I')
 for mesh in meta['meshes']:
  for p in mesh['primitives']:
   mat=p['material']
   if (names[mat] in primary)!=base:continue
   first=len(streams[0])//12
   for stream,key in zip(streams,['POSITION','NORMAL','TEXCOORD_0']):
    stream.extend(attr(p['attributes'][key]))
   color=meta['materials'][mat]['pbrMetallicRoughness']['baseColorFactor'][:3]
   groups.append([mat,len(streams[0])//12-first,[round(k**(1/2.2)*255) for k in color]])
   indices.extend(first+k for k in attr(p['indices']).cast('I'))
 assert max(indices)<len(streams[0])//12
 print('Base' if base else 'Detail',len(indices)//3,'triangles')
 for i in range(len(indices)-1,0,-1):indices[i]=(indices[i]-indices[i-1])&0xffffffff
 streams.append(indices.tobytes())
 sizes=[3,3,2,1]
 description=[[n,len(buf)//(4*n),n==1] for n,buf in zip(sizes,streams)]
 header=json.dumps(dict(names=names,groups=groups,streams=description),separators=(',',':')).encode()
 out=bytearray(struct.pack('<I',len(header))+header)
 for n,buf in zip(sizes,streams):
  for i in range(4*n):out.extend(buf[i::4*n])
 return compressed(out)
def asset(name,text):
 content=text.encode('utf8')
 suffix=hashlib.sha256(content).hexdigest()[:12]
 path=Path('..')/(name+'-'+suffix+'.js')
 path.write_bytes(content)
 print(path.name,len(content))
 return './'+path.name
light=Path('lighting.gz').read_bytes()
pixels=gzip.decompress(light)
small=bytearray()
for y in range(2,576,4):
 for x in range(2,1024,4):
  i=(1024*y+x)*4
  small.extend(pixels[i:i+4])
base=dict(mesh=geometry(True),textures=[preview('map.jpg',768),preview('shot.jpg',768),preview('tree.png',288)],light=compressed(small),logo=encode(Path('emblem.png').read_bytes()))
detail=asset('detail','window.campusDetail='+json.dumps(dict(mesh=geometry(False),light=encode(light)))+';')
orbit=read('orbit.js').replace('import {','const {',1).replace("} from 'three';","}=THREE;",1).replace('export { OrbitControls };','')
scene=asset('scene',orbit+'\nconst layout='+read('layout.json')+';\nconst detailURL='+json.dumps(detail)+';\nlet startup='+json.dumps(base)+';\n'+read('view.js'))
Path('index.tmp').write_text(read('page.html').replace('SCENE_URL',scene),encoding='utf8')
Path('index.tmp').replace('../index.html')

