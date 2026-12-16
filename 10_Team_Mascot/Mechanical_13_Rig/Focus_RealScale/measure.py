import bpy
from mathutils import Vector
s=bpy.context.scene
print('units',s.unit_settings.system,s.unit_settings.scale_length,s.unit_settings.length_unit,s.camera.name)
for n in ['Workshop assembly','Glove • local space','Index • contact','Thumb • contact','Palm core','HH | Finger controls','Lapwing | Face']:
 o=bpy.data.objects[n];print(n,tuple(o.matrix_world.to_scale()),tuple(o.dimensions),tuple(o.matrix_world.translation))
for b in bpy.data.objects['HH | Finger controls'].pose.bones:
 if b.name.startswith(('Index','Thumb')):print(b.name,tuple(b.head),tuple(b.tail),tuple(b.z_axis))
