import bpy
from pathlib import Path
base=Path(__file__).resolve().parents[1]
out=base/'Posters/03_Focus_Ball_v2'
for name in ('01','04','06'):
 p=out/f'Focus_{name}.blend'
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 ims=[i for i in bpy.data.images if i.source=='FILE' and i.filepath]
 print(name,[(i.name, bool(i.packed_file)) for i in ims])
 assert len(ims)>=5 and all(i.packed_file for i in ims)
 assert (out/'Output'/p.stem/'F0001.png').exists()
bpy.ops.wm.open_mainfile(filepath=str(base/'Poses/03_Focus_Ball_v2.blend'),load_ui=False,use_scripts=False)
assert 'Held nut' not in bpy.context.scene.objects
assert 'Held ball | poster' in bpy.context.scene.objects
print('Verified pose',[(o.name,tuple(o.dimensions)) for o in bpy.context.scene.objects['Held ball | poster'].children])
