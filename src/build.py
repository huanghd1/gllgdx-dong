from pathlib import Path
from base64 import b64encode
import os,json,gzip
os.chdir(Path(__file__).resolve().parent)
def read(p):return Path(p).read_text(encoding='utf-8-sig')
def enc(p):return b64encode(Path(p).read_bytes()).decode('ascii')
orbit=read('orbit.js').replace('import {','const {',1).replace("} from 'three';","}=THREE;",1).replace('export { OrbitControls };','')
s=read('page.html').replace('BAKE64',enc('lighting.gz')).replace('LOGO','data:image/png;base64,'+enc('emblem.png')).replace('LAYOUT',read('layout.json')).replace('/*THREE*/',read('three.min.js')).replace('/*ORBIT*/',orbit).replace('/*VIEW*/',read('view.js'))
front,end=s.split('MODEL64')
with open('index.tmp','w',encoding='utf-8') as f:
 f.write(front);f.write(b64encode(gzip.compress(Path('Konggang-Dusk.glb').read_bytes(),compresslevel=3,mtime=0)).decode('ascii'));f.write(end.replace('SHOT64',enc('shot.jpg')))

Path('index.tmp').replace('../index.html')
