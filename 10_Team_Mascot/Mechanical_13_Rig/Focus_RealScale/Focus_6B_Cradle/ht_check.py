from pathlib import Path
import bpy
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root/'Focus_6B.blend'),load_ui=False,use_scripts=False)
o=next(i for i in bpy.context.scene.objects if i.name.startswith('RoboMaster'))
print(o.name,o.dimensions[:],o.matrix_world.to_scale()[:],len(o.data.vertices),o.data.uv_layers.keys())
for m in o.data.materials:
 print(m.name)
 for n in m.node_tree.nodes: print(n.name,n.type,[(s.name,[(w.to_node.name,w.to_socket.name) for w in s.links]) for s in n.outputs if s.is_linked])
