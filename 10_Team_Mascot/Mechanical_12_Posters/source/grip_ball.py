import bpy,sys
from mathutils import Matrix,Vector
from pathlib import Path
base=Path(__file__).resolve().parents[1]
prop=base.parents[1]/'11_RM_42mm_Ball/Poster_v2'
file=next(prop.glob('*.blend'))
bpy.ops.wm.open_mainfile(filepath=str(base/'Poses/03_Focus_Tilt.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
A,B=[bpy.data.objects[x+' • contact'] for x in ('Index','Thumb')]
center=(A.matrix_world.translation+B.matrix_world.translation)/2
for name in ['Held nut']+[f'Rim.{i:03}' for i in range(5,11)]:
 bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
with bpy.data.libraries.load(str(file),link=False) as (src,dst):
 dst.scenes=[src.scenes[0]]
other=dst.scenes[0]
c=other.camera
# Evaluate camera constraints on the appended scene before converting its view to the pose.
window=bpy.context.window
window.scene=other
bpy.context.view_layer.update()
camera_matrix=c.matrix_world.copy()
window.scene=sc
bpy.context.view_layer.update()
objs=[o for o in other.objects if o.type=='MESH' and not o.hide_render]
print('MESHES',[(o.name, tuple(o.dimensions)) for o in objs])
ball=max(objs,key=lambda o:len(o.data.vertices))
size=max(ball.dimensions)
anchor=ball.matrix_world @ (sum((Vector(v) for v in ball.bound_box),Vector())/8)
view=Matrix.LocRotScale(center,(sc.camera.matrix_world.translation-center).to_track_quat('Z','Y'),Vector((1,1,1)))
rot=camera_matrix.to_quaternion().inverted().to_matrix().to_4x4()
T=view @ Matrix.Scale(.0269/size,4) @ rot @ Matrix.Translation(-anchor)
group=bpy.data.objects.new('Held ball | poster',None)
sc.collection.objects.link(group)
group.parent=A.parent
group.matrix_world=Matrix.Translation(center)
bpy.context.view_layer.update()
for o in objs:
 if max(o.dimensions)>size*1.25:continue
 mat=T@o.matrix_world.copy()
 sc.collection.objects.link(o)
 o.parent=group
 o.matrix_world=mat
bpy.data.scenes.remove(other)
bpy.context.view_layer.update()
assert (ball.matrix_world.translation-center).length<.001
assert abs(max(ball.dimensions)-.0269)<.001
bpy.context.view_layer.update()
for im in bpy.data.images:
 if im.source=='FILE' and im.filepath and not im.packed_file and im.users:im.pack()
sc.render.filepath='//03_Focus_Ball_v2.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'Poses/03_Focus_Ball_v2.blend'),compress=True)
