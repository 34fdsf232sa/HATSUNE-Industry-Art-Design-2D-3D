import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
a = np.asarray(Image.open(sys.argv[1]).convert("RGBA"))[..., 3].astype(float) / 255
m = a > 0.5
filled = ndi.binary_fill_holes(m)
closed = ndi.binary_closing(m, structure=np.ones((5, 5)), border_value=0)
print("size", a.shape, "opaque>0.5:", m.sum(), "fill_holes adds:", (filled & ~m).sum(), "closing(5x5) adds:", (closed & ~m).sum())
# interior low-alpha pixels: low alpha but inside closing of mask with large kernel
big = ndi.binary_closing(m, structure=np.ones((9, 9)), border_value=0)
seam = big & (a < 0.9)
lab, k = ndi.label(seam)
print("low-alpha pixels inside 9x9 closing:", seam.sum(), "components:", k)
sizes = ndi.sum(seam, lab, range(1, k + 1))
print("largest components:", sorted(sizes, reverse=True)[:10])
vals = a[seam]
print("alpha histogram of those:", np.histogram(vals, bins=[0, .05, .2, .5, .8, .9])[0])
