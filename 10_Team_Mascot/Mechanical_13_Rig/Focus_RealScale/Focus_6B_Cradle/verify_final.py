from pathlib import Path
import bpy
path=Path(__file__).resolve().parent/'Final_6B'
bpy.ops.wm.open_mainfile(filepath=str(path/'Focus_06B.blend'),load_ui=False,use_scripts=False)
ims=[i for i in bpy.data.images if i.source=='FILE' and i.filepath]
print([(i.name,bool(i.packed_file)) for i in ims])
assert len(ims)==8 and all(i.packed_file for i in ims)
for i in ims: assert i.packed_file.data==(path/'layers'/i.name).read_bytes()
print('All 8 image sources match.')
