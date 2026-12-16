"""Additive helmet detailing in model.py drawing units.

Load with exec(compile(...), globals()), then call
    group('Optics details', mount, optics_detail)
after dome() and bridge(). No imports, assembly calls, or rendering.
"""


def optics_detail():
    """Add 64 lightweight objects; preserve every existing object and optic."""
    before = set(sc.objects)

    def line(name, paths, radius, material, closed=False):
        # Independent POLY splines keep machining marks light and prevent
        # automatic Bezier handles from lifting strokes off their substrates.
        data = bpy.data.curves.new('OD | ' + name, 'CURVE')
        data.dimensions = '3D'
        data.resolution_u = 1
        data.bevel_depth = radius
        data.bevel_resolution = 1
        data.resolution_u = 1
        for points in paths:
            spline = data.splines.new('POLY')
            spline.points.add(len(points) - 1)
            for p, co in zip(spline.points, points):
                p.co = (*co[:3], 1)
            spline.use_cyclic_u = closed
        data.materials.append(material)
        ob = bpy.data.objects.new('OD | ' + name, data)
        sc.collection.objects.link(ob)
        return ob

    def bolt(name, p, axis, radius=3.6):
        # Single shallow hex head and a separate engraved slot. No hidden
        # three-object screw stacks on the small secondary fasteners.
        n = Vector(axis).normalized()
        ob = disc('OD | ' + name, p, radius, 2.6, steel, n,
                  bevel=.55, count=6)
        tangent = n.cross(Vector((0, 0, 1))).normalized()
        q = Vector(p) + n * 1.35
        line(name + ' slot', [[q - tangent * radius * .55,
                              q + tangent * radius * .55]], .38, ink)
        return ob

    for s in (-1, 1):
        tag = 'L' if s < 0 else 'R'
        axis = (s, 0, 0)
        # Saddle bottom is z=135; this compressed pad meets it directly.
        box('OD | ' + tag + ' saddle isolator', (s * 69, -263, 134.2),
            (62, 66, 2.6), soot, .7)

        # Triangular web lies on the outer side of the existing rail
        # (x=+/-93), with its rear edge seated in the copper saddle.
        verts = [(s * x, y, z) for x in (91.5, 97)
                 for y, z in [(-291, 148), (-314, 148), (-291, 181)]]
        web = mesh('OD | ' + tag + ' rail gusset', verts,
                   [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3),
                    (1, 2, 5, 4), (2, 0, 3, 5)], brass, False)
        bevel = web.modifiers.new('Small cast fillet', 'BEVEL')
        bevel.width = 1.2
        bevel.segments = 2
        web.modifiers.new('Web normals', 'WEIGHTED_NORMAL')
        bolt(tag + ' gusset pin', (s * 97.5, -297, 156), axis)

        # Inboard hinge end was bare. These parts contact the original
        # 55-unit axle without replacing its existing outboard hardware.
        disc('OD | ' + tag + ' hinge thrust washer',
             (s * 42.5, -303, 134), 13.8, 3, soot, axis, .65, 32)
        disc('OD | ' + tag + ' hinge keeper',
             (s * 40.8, -303, 134), 10.4, 2.5, steel, axis, .6, 24)
        line(tag + ' hinge witness', [[(s * 39.45, -309, 134),
                                      (s * 39.45, -297, 134)]], .65, ink)
        # Thin front lip is attached to the lower front of the rail.
        box('OD | ' + tag + ' rail stop', (s * 69, -325, 147),
            (38, 4, 7), brass, 1)
        line(tag + ' saddle paint', [[(s * 101.8, -281, 167),
                                      (s * 101.8, -255, 167),
                                      (s * 101.8, -249, 161)]], .8, edge)

        x = s * 65
        # Two-start-looking turned detail is a single shallow helix on the
        # exposed 51-radius ivory barrel wall, away from both bevels.
        turns = 2.4
        helix = []
        for i in range(145):
            t = i / 144
            a = TAU * turns * t
            helix.append((x + 51.08 * cos(a), -373.3 - 9.4 * t,
                          196 + 51.08 * sin(a)))
        line(tag + ' barrel fine turning', [helix], .62, brass)
        # Small dark end collar seam, seated on the same cylindrical wall.
        line(tag + ' barrel seal', [[(x + 51.05 * cos(TAU * i / 72),
                                      -372.1,
                                      196 + 51.05 * sin(TAU * i / 72))
                                     for i in range(72)]], .55, ink, True)
        # Restrained paint marks on the outer plate, outside the recess.
        line(tag + ' frame pinstripe',
             [[(s * u, -365, 248) for u in (27, 55, 83, 99)],
              [(s * u, -365, 144) for u in (29, 54, 82, 98)]], .8, ivory)
        # Grip cuts on the thumbwheel circumference, not across the lenses.
        paths = []
        for j in range(16):
            a = TAU * j / 16
            paths.append([(s * xx, -333 + 32.05 * cos(a),
                           196 + 32.05 * sin(a)) for xx in (139, 145)])
        line(tag + ' thumbwheel milling', paths, .7, ink)
        line(tag + ' focus index', [[(s * 148.6, -334, 218),
                                    (s * 148.6, -334, 225)]], .85, ivory)

        # Ear-cup ivory face ends at x=310.5. Two contact straps join
        # the existing lower fork pins to that face, clear of acoustic ports.
        for j in (-1, 1):
            y = 6 + j * 50
            beam((s * 313, j * 58, -49), (s * 313, y, -106),
                 11, 5, brass, 'OD | ' + tag + ' ear retaining strap', 1.8)
            disc('OD | ' + tag + ' ear strap washer',
                 (s * 315.5, y, -106), 7, 3, soot, axis, .6, 24)
            bolt(tag + ' strap bolt', (s * 317.5, y, -106), axis, 4.2)
        # Back-facing outer ear seam: no extra ring over the vent field.
        line(tag + ' ear gasket seam',
             [[(s * 310.1, 6 + 76 * cos(a), -74 + 76 * sin(a))
               for a in [(-.85 + 1.7 * i / 32) for i in range(33)]]],
             .85, brass)
        # Rear cable gland grips the original fabric cable near its root.
        disc('OD | ' + tag + ' rear cable gland', (s * 259, 101, -101),
             9, 12, brass, (0, 1, 0), 1.2, 24)
        ring((s * 259, 106, -101), 6.2, .9, soot, (0, 1, 0),
             'OD | ' + tag + ' cable gland seal')

    # Rear battery: body y=264..308, label y=308..314.
    # Reinforcing corner lugs anchor to the exposed metal border.
    for s in (-1, 1):
        box('OD | rear battery lug', (s * 64, 307, 115),
            (14, 5, 48), soot, 2)
        for z in (98, 132):
            bolt('rear cover bolt', (s * 64, 310, z), (0, 1, 0), 3.2)
    # Label's visible lower strip remains clear of the five existing fins.
    line('rear label rules', [[(-44, 314.2, 101), (-11, 314.2, 101)],
                              [(13, 314.2, 101), (41, 314.2, 101)]],
         .65, brass)
    box('OD | rear latch foot', (0, 290, 154), (26, 20, 5), soot, 1.5)
    box('OD | rear latch tongue', (0, 305, 150), (15, 17, 7), steel, 1.5)
    line('rear latch split', [[(-4, 305, 153.6), (4, 305, 153.6)]], .55, ink)

    created = set(sc.objects) - before
    assert len(created) <= 75, 'Optics detail object budget exceeded'
    for ob in created:
        # Coordinates are local drawing units; never copy the posed world
        # matrix or apply the master assembly scale a second time.
        ob.parent = mount
        ob['detail_layer'] = 'optics_detail'
    return tuple(sorted(created, key=lambda ob: ob.name))
