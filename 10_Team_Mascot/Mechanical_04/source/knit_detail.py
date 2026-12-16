"""Load with exec(compile(...), globals()); call after outfit(), through group()."""


def knit_detail():
    """Restrained wool folds in model.py drawing units; no scene/render actions."""
    from mathutils.bvhtree import BVHTree

    prefix = 'Knit detail | '
    names = ('Wool pullover', 'Left shoulder', 'Gathered elbow',
             'Relaxed sleeve', 'Slouched neckband', 'Raised cuff', 'Lower cuff')
    garments = {name: bpy.data.objects.get(name) for name in names}
    required = names[:5]
    if any(garments[name] is None for name in required):
        raise RuntimeError('knit_detail() requires outfit() to have been built.')
    # Calling twice is harmless, including the subtle mesh adjustment.
    if any(ob.get('_knit_detail_complete', False) for ob in sc.objects
           if ob.name.startswith(prefix)):
        return

    # Work on the original 48-point sleeve rings only. Two rings at either
    # end are pinned, so the shoulder roots and cuff junctions do not move.
    for name, amplitude, phase in (
            ('Left shoulder', 2.0, .3),
            ('Gathered elbow', 2.8, 1.1),
            ('Relaxed sleeve', 2.4, -.5)):
        ob = garments[name]
        if ob.get('_knit_detail_shaped', False):
            continue
        verts = ob.data.vertices
        count = len(verts) // 48
        if count < 5 or len(verts) % 48:
            continue
        centers = [sum((verts[k * 48 + j].co.copy() for j in range(48)),
                       Vector()) / 48 for k in range(count)]
        for k in range(2, count - 2):
            t = (k - 1) / (count - 3)
            envelope = sin(pi * t) ** 2
            for j in range(48):
                v = verts[k * 48 + j]
                radial = v.co - centers[k]
                if radial.length < 1e-8:
                    continue
                a = TAU * j / 48
                # Broad, low amplitude compression; avoid cord-like rings.
                delta = amplitude * envelope * (
                    .72 * sin(3 * a + 1.55 * k + phase)
                    + .28 * sin(2 * a - .85 * k + phase))
                v.co += radial.normalized() * delta
        ob.data.update()
        ob['_knit_detail_shaped'] = True

    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    author_from_world = master.matrix_world.inverted_safe()
    surfaces = {}
    # Use evaluated subdivision, in master-local author coordinates, rather
    # than analytic ellipses: every added stroke follows the actual sweater.
    for name, ob in garments.items():
        if ob is None:
            continue
        evaluated = ob.evaluated_get(depsgraph)
        data = evaluated.to_mesh()
        try:
            transform = author_from_world @ ob.matrix_world
            surfaces[name] = BVHTree.FromPolygons(
                [transform @ v.co for v in data.vertices],
                [tuple(p.vertices) for p in data.polygons])
        finally:
            evaluated.to_mesh_clear()

    crease = flat('knit soft crease', 'A1847E')
    seam = flat('knit seam yarn', 'BD9A80')
    made = []

    def hit(x, z):
        origin = Vector((x, -1500, z))
        nearest = None
        for name, tree in surfaces.items():
            p, normal, face, distance = tree.ray_cast(origin, Vector((0, 1, 0)), 3000)
            if p is not None and (nearest is None or distance < nearest[0]):
                n = normal.normalized()
                if n.y > 0:
                    n = -n
                nearest = (distance, p, n, name)
        return nearest

    def stroke(label, controls, allowed, width=.85, material=None):
        # Dense linear curves deliberately avoid Bezier handles cutting through
        # cloth between control points. Split at occlusion or surface changes.
        samples = []
        for index, (a, b) in enumerate(zip(controls, controls[1:])):
            steps = max(3, int(((b[0]-a[0])**2 + (b[1]-a[1])**2)**.5 / 2.5))
            for j in range(steps):
                t = j / steps
                samples.append((a[0]*(1-t)+b[0]*t, a[1]*(1-t)+b[1]*t))
        samples.append(controls[-1])
        runs, run = [], []
        for i, (x, z) in enumerate(samples):
            h = hit(x, z)
            if h is None or h[3] not in allowed or abs(h[2].y) < .28:
                if len(run) > 3:
                    runs.append(run)
                run = []
                continue
            p = h[1] + h[2] * .12
            if run and (p-run[-1][0]).length > 9:
                if len(run) > 3:
                    runs.append(run)
                run = []
            t = i / max(1, len(samples)-1)
            taper = .10 + .90 * sin(pi*t)**.65
            run.append((p, taper))
        if len(run) > 3:
            runs.append(run)
        for points in runs:
            data = bpy.data.curves.new(prefix + label, 'CURVE')
            data.dimensions = '3D'
            data.resolution_u = 1
            data.bevel_depth = width
            data.bevel_resolution = 1
            spline = data.splines.new('POLY')
            spline.points.add(len(points)-1)
            for j, (point, taper) in enumerate(points):
                edge_taper = min(1., (j+1)/4, (len(points)-j)/4)
                spline.points[j].co = (*point, 1)
                spline.points[j].radius = taper * edge_taper
            data.materials.append(material if material is not None else crease)
            obj = bpy.data.objects.new(prefix + label, data)
            sc.collection.objects.link(obj)
            # group() assigns master after collecting all new objects.
            made.append(obj)

    left = {'Left shoulder'}
    elbow = {'Gathered elbow'}
    right = {'Relaxed sleeve'}
    # Broken, oblique tension lines. Their ends disappear into the cloth,
    # rather than outlining every lobe of the existing sleeve silhouette.
    for label, path, allowed, width in (
        ('raised shoulder tension', [(-268,-476),(-282,-496),(-285,-521)], left, .78),
        ('raised upper sleeve', [(-314,-548),(-331,-577),(-338,-613)], left, .85),
        ('raised underarm tuck', [(-286,-670),(-310,-695),(-329,-730)], left, .88),
        ('raised elbow gather', [(-579,-771),(-560,-764),(-541,-761)], elbow, .95),
        ('raised elbow diagonal', [(-594,-812),(-576,-796),(-561,-777)], elbow, .85),
        ('raised elbow soft return', [(-455,-822),(-445,-800),(-447,-775)], elbow, .78),
        ('raised cuff approach', [(-548,-679),(-535,-667),(-530,-651)], elbow, .72),
        ('relaxed shoulder tension', [(258,-488),(267,-512),(264,-541)], right, .78),
        ('relaxed sleeve long fold', [(286,-551),(303,-577),(310,-609)], right, .88),
        ('relaxed inner elbow', [(227,-645),(240,-665),(264,-681)], right, .90),
        ('relaxed outer elbow', [(376,-692),(360,-702),(340,-704)], right, .95),
        ('relaxed elbow return', [(381,-743),(369,-732),(350,-725)], right, .82),
        ('relaxed forearm drape', [(339,-797),(320,-821),(295,-841)], right, .88),
        ('relaxed cuff approach', [(247,-860),(230,-868),(218,-878)], right, .72),
    ):
        stroke(label, path, allowed, width)

    # Shoulder construction lines stop short of the collar and strap zone.
    stroke('left shoulder seam', [(-188,-420),(-209,-439),(-230,-464),
           (-244,-493),(-250,-520)], left, .72, seam)
    stroke('right shoulder seam', [(185,-430),(205,-449),(221,-474),
           (232,-504),(236,-524)], right, .72, seam)
    # Subtle short needle marks between existing collar ribs. Keep both collar
    # boundaries and every existing collar vertex exactly as authored.
    collar = {'Slouched neckband'}
    for i, x in enumerate((-132,-108,-82,-54,-25,5,35,65)):
        z = -427 - 24 * (1 - min(1, abs(x)/155))
        stroke('collar needle %02d' % i, [(x,z+2),(x+3,z),(x+6,z-1)],
               collar, .48, seam)
    if made:
        made[0]['_knit_detail_complete'] = True
    return tuple(made)
