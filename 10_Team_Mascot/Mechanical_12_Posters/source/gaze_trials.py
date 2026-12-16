"""Draft renders of the eye region at full scale for a list of gaze offsets.

Usage: blender -b ... -P gaze_trials.py -- A B C
Each variant is (shot, gaze, crop window in poster pixels: left, top, right, bottom).
"""
from pathlib import Path
import sys

s = Path(__file__).with_name('pose.py').read_text(encoding='utf8')
s = s.split('args=sys.argv')[0]
s = s.replace('100 if final else 39', '100')
s = s.replace('    bpy.ops.render.render(write_still=True)',
              '    WINDOW(sc)\n    bpy.ops.render.render(write_still=True)')
window = [0, 0, 1, 1]


def WINDOW(sc):
    l, t, r, b = window
    w, h = sc.render.resolution_x, sc.render.resolution_y
    sc.render.use_border = True
    sc.render.use_crop_to_border = True
    sc.render.border_min_x, sc.render.border_max_x = l / w, r / w
    sc.render.border_min_y, sc.render.border_max_y = 1 - b / h, 1 - t / h


exec(compile(s, 'pose.py', 'exec'))

F = (300, 640, 1340, 1250)
L = (330, 760, 900, 1160)
variants = {
    'A': ('03_Focus_Tilt', (.145, .208), F),
    'B': ('03_Focus_Tilt', (.185, .208), F),
    'C': ('03_Focus_Tilt', (.105, .208), F),
    'D': ('03_Focus_Tilt', (.145, .248), F),
    'E': ('03_Focus_Tilt', (.145, .168), F),
    'F': ('03_Focus_Tilt', (.165, .188), F),
    'G': ('03_Focus_Tilt', (.185, .168), F),
    'H': ('03_Focus_Tilt', (.175, .148), F),
    'P': ('04_LastShift_Tilt', (.089, .123), L),
}
for name in sys.argv[sys.argv.index('--') + 1:]:
    shot, gaze, crop = variants[name]
    charge()
    bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
    key = shot[:2] + '_Gaze' + name
    base = shots[shot]
    shots[key] = (*base[:8], gaze, base[9])
    window[:] = crop
    frame(key, False)
