from pathlib import Path
import bpy,sys,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from blender2dkits import core
scene=bpy.context.scene
root=Path(bpy.data.filepath).parent
assert len([im for im in bpy.data.images if im.packed_file])==7
for frame in [1,40,100,144]:
    scene.frame_set(frame)
    scene.render.filepath = str(Path(__file__).parent/f'reopen_{frame}.png')
    bpy.ops.render.render(write_still=True)
    original=core.pixels(str(root/f'source/motion/frames/F{frame:04}.png'))
    reopened=core.pixels(scene.render.filepath)
    delta=np.abs(original-reopened)
    print('REOPEN',frame,delta.max(),delta.mean())
    assert delta.max()<=1
