from pathlib import Path
import bpy
root=Path(__file__).resolve().parents[1]
for base in [root,root.parent/'Mechanical_12_Stella']:
    for doc in sorted((base/'Posters').glob('*/*.blend')):
        bpy.ops.wm.open_mainfile(filepath=str(doc),load_ui=False,use_scripts=False)
        files=[i for i in bpy.data.images if i.source=='FILE' and i.type=='IMAGE']
        missing=[i.name for i in files if not i.packed_file]
        assert not missing, missing
        scene=bpy.context.scene
        layers=[o.name for o in scene.objects if o.type=='MESH']
        print(doc.stem,'layers',layers,'packed',len(files),flush=True)
        assert len(layers)>=3
