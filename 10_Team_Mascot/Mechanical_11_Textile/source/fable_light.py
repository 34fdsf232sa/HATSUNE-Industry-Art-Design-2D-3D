"""Workshop lighting and fabric palette for the Mechanical_11 textile pass.

Call setup(scene) once the scene is loaded. It re-aims and re-balances the
existing 'Window | key' sun, adds a shadowless cool fill and a cool rim sun to
the existing cel lighting collection, and regrades the cel nodes of the
non-clothing materials. The world, cameras and geometry stay as they are.

Every light is a sun whose energy is derived from a target response. The
response is the luminance a white Diffuse BSDF returns through Shader to RGB
when it faces that light. RESPONSE lists those peaks and the suggested ramp
ranges for each fabric.

FABRIC colours are sRGB hex. Use linear(hex) for node default values.
"""
from math import pi, radians

import bpy
from mathutils import Vector

FABRIC = {
    'wool': {'base': 'D8BE9A', 'shadow': '9D8878', 'light': 'EAD7B8', 'roughness': 0.95},
    'canvas': {'base': 'C2503E', 'shadow': '7E3336', 'light': 'D96B52', 'roughness': 0.85},
    'webbing': {'base': '963A30', 'shadow': '5A262B', 'light': 'B4553F', 'roughness': 0.70},
}

RESPONSE = {
    'key_peak': 1.00,
    'fill_peak': 0.05,
    'rim_peak': 0.20,
    'wool': {'shadow': (0.07, 0.36), 'light': (0.60, 0.88)},
    'canvas': {'shadow': (0.08, 0.30), 'light': (0.64, 0.84)},
    'webbing': {'shadow': (0.10, 0.24), 'light': (0.68, 0.82)},
}

LIGHT_COLLECTION = '11 \u2022 Cel lighting'
KEY_NAME = 'Window | key'

LIGHTS = {
    KEY_NAME: {
        'travel': (0.46, 0.80, -0.42),
        'color': (1.00, 0.93, 0.82),
        'response': RESPONSE['key_peak'],
        'angle_degrees': 3.4,
        'shadow': True,
    },
    'Bench | fill': {
        'travel': (-0.45, 0.86, 0.10),
        'color': (0.80, 0.86, 1.00),
        'response': RESPONSE['fill_peak'],
        'angle_degrees': 30.0,
        'shadow': False,
    },
    'Skylight | rim': {
        'travel': (-0.62, -0.70, -0.35),
        'color': (0.62, 0.74, 1.00),
        'response': RESPONSE['rim_peak'],
        'angle_degrees': 3.0,
        'shadow': True,
    },
}

TWO_TONE_SKIN = [(0.07, 1.0), (0.19, 0.0)]
TWO_TONE_EYES = [(0.05, 1.0), (0.16, 0.0)]
CORE_AND_HALFTONE = [(0.07, 1.0), (0.15, 0.52), (0.23, 0.52), (0.33, 0.0)]

GRADES = {
    'skin': {
        'shade': (0.90, 0.745, 0.75),
        'light': (1.01, 1.005, 0.99),
        'occlusion': TWO_TONE_SKIN,
        'sun': [(0.66, 0.0), (0.80, 1.0)],
    },
    'eyes': {
        'shade': (0.86, 0.84, 0.92),
        'light': (1.0, 1.0, 1.0),
        'occlusion': TWO_TONE_EYES,
        'sun': [(0.66, 0.0), (0.80, 1.0)],
    },
    'hair': {
        'shade': (0.47, 0.49, 0.61),
        'light': (1.07, 1.04, 0.99),
        'occlusion': CORE_AND_HALFTONE,
        'sun': [(0.64, 0.0), (0.80, 1.0)],
    },
    'metal': {
        'shade': (0.60, 0.49, 0.53),
        'light': (1.10, 1.055, 0.975),
        'occlusion': CORE_AND_HALFTONE,
        'sun': [(0.60, 0.0), (0.70, 1.0)],
    },
    'default': {
        'shade': (0.52, 0.52, 0.62),
        'light': (1.08, 1.045, 0.98),
        'occlusion': CORE_AND_HALFTONE,
        'sun': [(0.64, 0.0), (0.80, 1.0)],
    },
}

RIM_TINT = (0.30, 0.38, 0.52)
RIM_STRENGTH = 0.24
RIM_BAND = (0.030, 0.075)

OCCLUSION_RAMP = 'Cel \u2022 occlusion'
SUN_RAMP = 'Cel \u2022 sun'
SHADE_MIX = 'Blue violet shade'
SUNLIT_MIX = 'Sunlit edge'
LIGHT_SAMPLE = 'Cast shadows'
RIM_SPLIT = 'Fable \u2022 light split'
RIM_DIFFERENCE = 'Fable \u2022 cool minus warm'
RIM_RANGE = 'Fable \u2022 rim band'
RIM_MIX = 'Fable \u2022 cool rim'

CLOTH_KEYWORDS = (
    'washed red', 'wool', 'knit', 'sweater', 'canvas', 'webbing', 'strap',
    'apron', 'textile', 'fabric',
)
METAL_KEYWORDS = ('enamel', 'orange', 'copper', 'glass', 'ivory', 'brushed', 'bakelite', 'rim')
HAIR_KEYWORDS = ('slate', 'Undercut', 'hair', 'locks')
LUMINANCE_WEIGHTS = (0.2126, 0.7152, 0.0722)


def linear(hex_color):
    """Convert an sRGB hex string such as 'D8BE9A' to a linear RGBA tuple."""
    channels = []
    for offset in (0, 2, 4):
        value = int(hex_color[offset:offset + 2], 16) / 255
        if value <= 0.04045:
            channels.append(value / 12.92)
        else:
            channels.append(((value + 0.055) / 1.055) ** 2.4)
    return (*channels, 1.0)


def _luminance(color):
    return sum(weight * channel for weight, channel in zip(LUMINANCE_WEIGHTS, color))


def _light_collection():
    collection = bpy.data.collections.get(LIGHT_COLLECTION)
    if collection is None:
        raise RuntimeError(f"Collection '{LIGHT_COLLECTION}' is missing")
    return collection


def _sun(name, spec, collection):
    lamp = bpy.data.objects.get(name)
    if lamp is None:
        lamp = bpy.data.objects.new(name, bpy.data.lights.new(name, 'SUN'))
        lamp.location = -2.5 * Vector(spec['travel']).normalized()
    if lamp.name not in collection.objects:
        collection.objects.link(lamp)
    lamp.rotation_mode = 'XYZ'
    lamp.rotation_euler = Vector(spec['travel']).to_track_quat('-Z', 'Y').to_euler()

    light = lamp.data
    if hasattr(light, 'use_temperature'):
        light.use_temperature = False
    if hasattr(light, 'exposure'):
        light.exposure = 0.0
    light.color = spec['color']
    light.energy = spec['response'] * pi / _luminance(spec['color'])
    light.angle = radians(spec['angle_degrees'])
    light.use_shadow = spec['shadow']
    if hasattr(light, 'use_shadow_jitter'):
        light.use_shadow_jitter = spec['shadow']
    return lamp


def _set_ramp(node, stops):
    ramp = node.color_ramp
    ramp.interpolation = 'EASE'
    elements = ramp.elements
    while len(elements) > 1:
        elements.remove(elements[-1])
    first_position, first_value = stops[0]
    elements[0].position = first_position
    elements[0].color = (first_value, first_value, first_value, 1.0)
    for position, value in stops[1:]:
        element = elements.new(position)
        element.color = (value, value, value, 1.0)


def _tint_socket(node):
    if node.bl_idname == 'ShaderNodeMix':
        return next(s for s in node.inputs if s.identifier == 'B_Color')
    return node.inputs[2]


def _is_cloth(material, cloth_names):
    name = material.name
    if name in cloth_names or material.get('fabric'):
        return True
    lowered = name.lower()
    return any(keyword in lowered for keyword in CLOTH_KEYWORDS)


def _grade_for(name):
    if 'eyes' in name:
        return GRADES['eyes']
    if name.startswith(('Lapwing', 'apricot','Mouth')):
        return GRADES['skin']
    if any(keyword in name for keyword in METAL_KEYWORDS):
        return GRADES['metal']
    if any(keyword in name for keyword in HAIR_KEYWORDS):
        return GRADES['hair']
    return GRADES['default']


def _node(tree, kind, name, location):
    node = tree.nodes.get(name)
    if node is None:
        node = tree.nodes.new(kind)
        node.name = node.label = name
        node.location = location
    return node


def _add_cool_rim(tree, shader_to_rgb, emission):
    """Screen a blue-grey edge where the cool rim sun outweighs the warm key."""
    x, y = emission.location
    is_new = tree.nodes.get(RIM_MIX) is None
    split = _node(tree, 'ShaderNodeSeparateColor', RIM_SPLIT, (x - 900, y - 520))
    cool = _node(tree, 'ShaderNodeMath', RIM_DIFFERENCE, (x - 700, y - 520))
    band = _node(tree, 'ShaderNodeMapRange', RIM_RANGE, (x - 500, y - 520))
    rim = _node(tree, 'ShaderNodeMix', RIM_MIX, (x - 260, y - 260))

    cool.operation = 'SUBTRACT'
    band.clamp = True
    band.interpolation_type = 'SMOOTHSTEP'
    band.inputs[1].default_value = RIM_BAND[0]
    band.inputs[2].default_value = RIM_BAND[1]
    band.inputs[3].default_value = 0.0
    band.inputs[4].default_value = RIM_STRENGTH
    rim.data_type = 'RGBA'
    rim.blend_type = 'SCREEN'
    rim.clamp_factor = True

    factor = next(s for s in rim.inputs if s.identifier == 'Factor_Float')
    under = next(s for s in rim.inputs if s.identifier == 'A_Color')
    tint = next(s for s in rim.inputs if s.identifier == 'B_Color')
    result = next(s for s in rim.outputs if s.identifier == 'Result_Color')
    tint.default_value = (*RIM_TINT, 1.0)

    if is_new:
        link = tree.links.new
        graded_color = emission.inputs[0].links[0].from_socket
        link(shader_to_rgb.outputs[0], split.inputs[0])
        link(split.outputs[2], cool.inputs[0])
        link(split.outputs[0], cool.inputs[1])
        link(cool.outputs[0], band.inputs[0])
        link(band.outputs[0], factor)
        link(graded_color, under)
        link(result, emission.inputs[0])


def _grade(material):
    tree = material.node_tree
    occlusion = tree.nodes.get(OCCLUSION_RAMP)
    sun_ramp = tree.nodes.get(SUN_RAMP)
    shade = tree.nodes.get(SHADE_MIX)
    sunlit = tree.nodes.get(SUNLIT_MIX)
    shader_to_rgb = tree.nodes.get(LIGHT_SAMPLE)
    emission = next((n for n in tree.nodes if n.type == 'EMISSION'), None)
    if None in (occlusion, sun_ramp, shade, sunlit, shader_to_rgb, emission):
        return False
    if not emission.inputs[0].is_linked:
        return False

    grade = _grade_for(material.name)
    _set_ramp(occlusion, grade['occlusion'])
    _set_ramp(sun_ramp, grade['sun'])
    _tint_socket(shade).default_value = (*grade['shade'], 1.0)
    _tint_socket(sunlit).default_value = (*grade['light'], 1.0)
    _add_cool_rim(tree, shader_to_rgb, emission)
    return True


def setup(scene, cloth_materials=()):
    """Apply the workshop lighting. Safe to call more than once.

    cloth_materials takes extra material names, or materials, to leave alone.
    Materials with a truthy 'fabric' custom property are also left alone.
    Returns a report with the graded and skipped material names.
    """
    collection = _light_collection()
    if bpy.data.objects.get(KEY_NAME) is None:
        raise RuntimeError(f"Light '{KEY_NAME}' is missing")
    lamps = [_sun(name, spec, collection) for name, spec in LIGHTS.items()]

    cloth_names = {getattr(entry, 'name', entry) for entry in cloth_materials}
    graded = []
    skipped = []
    for material in bpy.data.materials:
        if material.node_tree is None or material.name.startswith('Ink '):
            continue
        if _is_cloth(material, cloth_names) or not _grade(material):
            skipped.append(material.name)
        else:
            graded.append(material.name)

    world_strength = None
    world = scene.world
    if world is not None and world.node_tree is not None:
        background = world.node_tree.nodes.get('Background')
        if background is not None:
            world_strength = background.inputs[1].default_value

    return {
        'lights': [lamp.name for lamp in lamps],
        'graded': graded,
        'skipped': skipped,
        'world_strength': world_strength,
        'response': RESPONSE,
    }
