from pathlib import Path
from PIL import Image
import numpy as np
import json,struct
from xml.etree import ElementTree as ET
out=Path('../Posters/03_Focus_Ball_v2')
for n in ('01','04','06'):
 for suffix in ['png','blend']:assert (out/f'Focus_{n}.{suffix}').stat().st_size>50000
 assert len(ET.parse(out/f'Type/Title_{n}.svg').getroot())==4
for f in ['Grip.png','Compare.png','Type/Title_06B.svg','Type/Initial_06_AB.png','index.html']:assert (out/f).exists()
print('All poster links OK')
file=Path('../../../11_RM_42mm_Ball/Poster_v2/ball.glb')
if file.exists():
 data=file.read_bytes()
 magic,ver,size,length,chunk=struct.unpack('<4sIIII',data[:20])
 assert magic==b'glTF' and size==len(data)
 js=json.loads(data[20:20+length])
 print('GLB',len(js['meshes']),len(js['materials']),len(js['images']))
 for mat in js['materials']:print(mat['name'],mat.get('pbrMetallicRoughness',{}).get('baseColorTexture'))
 for prim in js['meshes'][0]['primitives']:
  print(prim['attributes'])
