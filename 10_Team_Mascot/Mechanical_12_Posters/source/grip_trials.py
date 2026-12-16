from pathlib import Path
import sys
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pose import charge, frame, shots, src

options = {
    'K': ((18, -4, 6), (-1, 21, 3)),
    'L': ((22, -6, 3), (-4, 25, -6)),
    'M': ((18, 4, -4), (-2, 16, -9)),
    'G': ((19, 3, -5), (-4, 19, -8)),
    'H': ((12, 1, -6), (-8, 20, -16)),
    'I': ((19, 4, -4), (-2, 16, -9)),
    'J': ((26, 1, 7), (-1, 19, 1)),
    'D': ((16, 0, -2), (-5, 21, -20)),
    'E': ((8, 2, -10), (-5, 22, -26)),
    'F': ((20, 3, -5), (-4, 17, -6)),
    'A': ((13, 23, -2), (-3, -35, 14)),
    'B': ((14, 2, -4), (-8, 16, -18)),
    'C': ((16, 1, 3), (4, 21, -5)),
}
choice = sys.argv[-1]
arm, wrist = options[choice]
base = shots['03_Focus']
if choice in 'GHIM':
    base = (base[0], base[1], (-262 if choice == "M" else -245,-100,-149), 1070, *base[4:])
if choice in 'JKL':
    base = shots['04_LastShift']
key = ('04_Grip' if choice in 'JKL' else '03_Grip') + choice
shots[key] = (*base[:6], arm, wrist, *base[8:])
charge()
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
frame(key, False)

