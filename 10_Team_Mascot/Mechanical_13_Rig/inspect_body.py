import bpy
from collections import Counter
a = bpy.data.objects["Body rig"]
print("BONES", [(b.name, b.parent.name if b.parent else None) for b in a.data.bones])
print("LEG_BONES", [b.name for b in a.data.bones if any(k in b.name.lower() for k in ("leg", "thigh", "foot", "shin"))])
for bn in ("Hand.R", "Hips", "Spine"):
    print("CNT", bn, Counter(o.name.split(".")[0] for o in bpy.data.objects if o.parent_bone == bn).most_common(12))
print("WRIST", bpy.data.objects["Wrist • pronation"].parent_bone, "glove kids", len(bpy.data.objects["Glove • local space"].children))
print("MATS", len(bpy.data.materials), "STATUS", a["rig_status"])
