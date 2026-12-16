"""Render the inspection cameras stored with the saved model."""
from pathlib import Path
import bpy

scene = bpy.context.scene
root = Path(bpy.data.filepath).parent
for camera_name, output, width, height in [
    ('08 | Expression', 'Expression', 1650, 1375),
    ('11 | Three quarter', 'ThreeQuarter', 1200, 1200),
    ('10 | Profile', 'Profile', 1050, 1050),
    ('09 | Facing', 'Facing', 1050, 1050),
    ('01 | Inspection', 'Portrait', 1700, 2040),
    ('02 | Turning', 'Turn', 1150, 1380),
]:
    scene.camera = bpy.data.objects[camera_name]
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.filepath = str(root / 'renders' / (output + '.png'))
    bpy.ops.render.render(write_still=True)
