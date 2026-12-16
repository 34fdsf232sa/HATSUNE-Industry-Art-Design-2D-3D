"""BrimFix: re-screen the orange helmet/brim pixels of Halftone/layers/Portrait.png that
art.cjs line 211 (the face-skin hard-threshold rectangle) wrongly turned flat blue.
Writes BrimFix/Portrait.png (+ BrimFix/preview_before_after_4x.png). Nothing else is touched."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.dirname(HERE)
B = os.path.normpath(os.path.join(F, '..', '..', '..', 'Mechanical_12_Posters'))
POSE = os.path.join(B, 'Poses', '03_Focus_Tilt.png')
SCREEN = os.path.join(B, 'Art', '03_Focus_Tilt_Screen.png')
SRC = os.path.join(F, 'Halftone', 'layers', 'Portrait.png')
OUT = os.path.join(HERE, 'Portrait.png')
PREVIEW = os.path.join(HERE, 'preview_before_after_4x.png')

ZOOM, LIFT = 1.10, 0.0                      # tilt mode, HH_LIFT=0 (rule corner lands on 714,661)
mx = lambda v: 720 + ZOOM * (v - 720)
my = lambda v: 900 + ZOOM * (v - 900) - LIFT

pose = np.array(Image.open(POSE).convert('RGBA')).astype(np.float64)
screen = np.array(Image.open(SCREEN).convert('RGBA'))
src = np.array(Image.open(SRC).convert('RGBA'))
assert pose.shape == screen.shape == src.shape == (1800, 1440, 4)
h, w = src.shape[:2]
y, x = np.mgrid[0:h, 0:w].astype(np.float64)
r, g, b, al = (pose[..., i] for i in range(4))

# regular dot screen, art.cjs lines 207-210 / 213
gray = (r * .262 + g * .65 + b * .088) / 255
cx = ((x + y) * .7071 % 11) - 5.5
cy = (((y - x) * .7071 + 2200) % 11) - 5.5
tone = np.clip((.825 - gray) * 1.86, 0, 1)
a = np.where(gray < .405, 1.0, np.where(gray > .817, 0.0,
             np.clip(np.sqrt(tone) * 6.55 - np.hypot(cx, cy) + .4, 0, 1)))
dots = np.rint(np.stack([255 - 218 * a, 254 - 182 * a, 250 - 13 * a], -1)).astype(np.uint8)

# sanity: formula must reproduce Screen.png on helmet just left of the rectangle
s = np.s_[640:760, 600:712]
gy_, gx_ = np.gradient(gray)
flat = ndi.maximum_filter(np.hypot(gx_, gy_), 5)[s] < 0.01
diff = np.abs(dots[s].astype(int) - screen[s][..., :3]).max(-1)
frac = (a[s] > 0) & (a[s] < 1)
print('sanity box x600-711 y640-759: exact match %.2f%% of %d px; flat-colour px %d, mismatches there %d '
      '(of which %d are fractional dot-edge px)' % ((diff == 0).mean() * 100, diff.size, flat.sum(),
                                                    (diff[flat] > 0).sum(), (frac & flat).sum()))
assert (diff[flat] > 1).sum() == 0 and (frac & flat).sum() > 500, 'grid phase not reproduced'

# pixels hit by the skin rule (line 211)
rule = (x > mx(714)) & (y > my(682)) & (y < my(1230)) & (r > b + 13) & (r > 150) & (al > 0)
# allowed zone
zone = (x >= 708) & (x <= 920) & (y >= 655) & (y <= 775)  # whole brim band caught by the skin rule
# helmet orange vs skin: saturation (r-b)/r is bimodal -> skin 0.10-0.30, helmet 0.55-0.73
sat = (r - b) / np.maximum(r, 1)
helmet = sat > 0.45
mask = rule & zone & helmet
print('rule px in zone %d, of which helmet %d, skin-like (kept) %d' % ((rule & zone).sum(), mask.sum(), (rule & zone & ~helmet).sum()))

out = src.copy()
out[..., :3][mask] = dots[mask]
changed = (out != src).any(-1)
assert not (changed & ~zone).any() and (out[..., 3] == src[..., 3]).all()
ys, xs = np.where(changed)
print('changed px %d, bbox x %d..%d y %d..%d' % (changed.sum(), xs.min(), xs.max(), ys.min(), ys.max()))
Image.fromarray(out, 'RGBA').save(OUT)

box = (635, 598, 880, 763)
tiles = [Image.fromarray(arr, 'RGBA').convert('RGB').crop(box) for arr in (src, out)]
tiles = [t.resize((t.width * 4, t.height * 4), Image.NEAREST) for t in tiles]
sheet = Image.new('RGB', (tiles[0].width * 2 + 16, tiles[0].height), (255, 0, 255))
sheet.paste(tiles[0], (0, 0)); sheet.paste(tiles[1], (tiles[0].width + 16, 0))
sheet.save(PREVIEW)
print('wrote', OUT, PREVIEW)
