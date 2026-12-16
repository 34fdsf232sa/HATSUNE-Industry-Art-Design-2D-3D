from pathlib import Path
import numpy as np
from PIL import Image
out=Path('../Posters/03_Focus_Ball_v2')
for p in out.glob('Output/*/F0001.png'):
 a=np.array(Image.open(p).convert('RGB')).astype(float)
 b=np.array(Image.open(out/(p.parent.name+'.png')).convert('RGB'))
 print(p.parent.name,a.shape,abs(a-b).mean(),abs(a-b).max())
