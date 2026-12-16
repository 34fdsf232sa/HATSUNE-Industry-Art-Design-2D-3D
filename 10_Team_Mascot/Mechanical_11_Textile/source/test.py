from pathlib import Path
import bpy
root=Path(bpy.data.filepath).parent
scene=bpy.context.scene
scene.render.resolution_percentage=47
scene.eevee.taa_render_samples=8
for cam,name in [('01 | Inspection','Main'),('05_Left45','Angle'),('03_Left','Left')]:
    scene.camera=bpy.data.objects[cam]
    scene.render.filepath=str(root/'Views'/(name+'.png'))
    bpy.ops.render.render(write_still=True)
