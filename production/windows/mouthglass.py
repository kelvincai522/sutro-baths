"""West lights in the exterior study, in metres.

The glass in these sashes is a single surface, with air on either side.
A ray crossing the surface enters and then leaves the glass. Account for
both interfaces before weighting the reflection and through views. The
parallel outgoing ray is a good approximation at the scale of this shot.
All the light comes from the existing sky, ocean and actual rooms.
"""
import bpy
import bmesh
import numpy as np

WEST = 'West elevation • lights'
SASH = 'West elevation • sash and ties'
SOUTH = 'Southern promenade • doors and veranda'
BACK = '03 · Bottle green shutters'
END_FINISHES = {'03 · Warm limewash', '03 · Buttercream siding', '03 · Sage wall boards'}
SHEET = 'Window glass • two interfaces'
SALT = 'Salt glass • '
ROOF = 'Roof glass • '
INDEX = 1.525
COUNT = 1650


def _optics():
    """Unpolarized Fresnel reflection summed over both faces of one plate.

    For each polarization, a single face reflects r = ((a-b)/(a+b))².
    The internal reflections sum to 2r/(1+r). Average s and p *after*
    this sum. With u = abs(cos incidence), m = n² and b² = m-1+u²,
    a is u for s and m·u for p. The expression r/(1+r) reduces to
    1/2 - ab/(a²+b²), including at grazing incidence.
    """
    tree = bpy.data.node_groups.new(SHEET, 'ShaderNodeTree')
    tree.interface.new_socket(name='Normal', in_out='INPUT', socket_type='NodeSocketVector')
    tree.interface.new_socket(name='Reflectance', in_out='OUTPUT', socket_type='NodeSocketFloat')
    tree.description = 'Uncoated plane-parallel glass in air. Both polarizations, both faces.'
    tree['Index of refraction'] = INDEX

    def node(kind, x, y, label=''):
        out = tree.nodes.new(kind)
        out.location = (x, y)
        if label:
            out.label = label
            out.width = 183
        return out

    def calc(op, x, y, label, *sources):
        n = node('ShaderNodeMath', x, y, label)
        n.operation = op
        for pin, source in zip(n.inputs, sources):
            if isinstance(source, (int, float)):
                pin.default_value = source
            else:
                tree.links.new(source, pin)
        return n.outputs[0]

    start = node('NodeGroupInput', -1640, 510)
    geo = node('ShaderNodeNewGeometry', -1640, 305)
    dot = node('ShaderNodeVectorMath', -1390, 430, 'Direction at the pane')
    dot.operation = 'DOT_PRODUCT'
    tree.links.new(start.outputs['Normal'], dot.inputs[0])
    tree.links.new(geo.outputs['Incoming'], dot.inputs[1])
    u = calc('ABSOLUTE', -1145, 423, 'Either side of the sheet', dot.outputs['Value'])
    u.node.use_clamp = True
    usq = calc('MULTIPLY', -881, 290, 'Cosine squared', u, u)
    m = INDEX ** 2
    ds = calc('MULTIPLY_ADD', -614, 328, 's • denominator', usq, 2., m-1.)
    dp = calc('MULTIPLY_ADD', -614, 55, 'p • denominator', usq, 1.+m*m, m-1.)
    bsq = calc('ADD', -614, 623, 'Snell • b²', usq, m-1.)
    b = calc('SQRT', -351, 623, 'Refracted cosine × n', bsq)
    s = calc('DIVIDE', -351, 328, 'Perpendicular', 1., ds)
    p = calc('DIVIDE', -351, 55, 'Parallel', m, dp)
    ub = calc('MULTIPLY', -101, 623, 'Common factor', u, b)
    sp = calc('ADD', -101, 244, 'Combine s and p', s, p)
    tr = calc('MULTIPLY', 148, 410, 'Before absorption', ub, sp)
    r = calc('SUBTRACT', 399, 410, 'Two-face reflectance', 1., tr)
    r.node.use_clamp = True
    end = node('NodeGroupOutput', 662, 410)
    tree.links.new(r, end.inputs['Reflectance'])
    return tree


def _source(node, which):
    return node.inputs[which].links[0].from_node


def _weather(layer, gloss, index):
    """Retune the existing coverage, in the UV frame of each light."""
    coverage = _source(layer, 0)
    combined = _source(coverage, 1)
    rims = _source(_source(combined, 0), 0)
    putty = _source(rims, 0)
    side, sill = _source(putty, 0), _source(putty, 1)
    bloom = _source(rims, 2)
    spray = _source(_source(combined, 2), 1)
    rain = _source(_source(spray, 0), 2)
    streaks = _source(rain, 'Vector')
    haze = _source(_source(gloss, 'Roughness'), 0)
    assert all(n.type == 'MAP_RANGE' for n in (side, sill, bloom, spray))
    assert streaks.operation == 'MULTIPLY' and _source(haze, 0) == coverage
    # Most of the clouding follows the wind and rain across adjacent
    # lights. A few clearer replacements and older, more pitted panes
    # interrupt the runs. Keep the sill deposit close to the putty.
    side.inputs['From Min'].default_value = .368
    sill.inputs['From Max'].default_value = .177
    bloom.inputs['From Min'].default_value = .336
    bloom.inputs['From Max'].default_value = .666
    bloom.inputs['To Max'].default_value = (.189,.237,.181,.296,.130,.193,.346,.221,.164)[index]
    streaks.inputs[1].default_value = (.69,7.31,.379)
    haze.inputs[1].default_value = .241
    spray.inputs['From Min'].default_value = .809
    spray.inputs['From Max'].default_value = 1.073
    spray.inputs['To Max'].default_value = .494
    for n, label in [(side,'Edges'), (sill,'At the sill'), (bloom,'Salt film'),
                     (spray,'Spray'), (streaks,'Rain streaks'), (haze,'Haze')]:
        n.label = label


def _material(m, optics):
    t = m.node_tree
    dest = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
    top = _source(dest, 'Surface')
    clamp = _source(top, 0)
    factor = _source(clamp, 0)
    single = _source(factor, 0)
    assert (clamp.operation, factor.operation, single.type) == ('MINIMUM', 'MULTIPLY', 'FRESNEL')
    assert abs(single.inputs['IOR'].default_value - INDEX) < 1.e-5
    normal = single.inputs['Normal'].links[0].from_socket
    # Reuse the surface normal of the old glass, including
    # the finer ripples. Keep the existing salt runs and chipped putty.
    for n in (single, factor, clamp):
        t.nodes.remove(n)
    pane = t.nodes.new('ShaderNodeGroup')
    pane.node_tree = optics
    pane.label = 'Glass in air • both surfaces'
    pane.name = SHEET
    pane.width = 225
    pane.location = (-610., 885.)
    t.links.new(normal, pane.inputs['Normal'])
    t.links.new(pane.outputs['Reflectance'], top.inputs[0])
    if m.name.startswith(SALT):
        # The warm key through the spray lights the inside of the sash.
        # Leave colour in those shadows. The sunlit salt itself scatters
        # more neutrally than the yellow paint on the adjacent woodwork.
        layer = _source(top, 1)
        clear, film = _source(layer, 1), _source(layer, 2)
        assert (clear.type, film.type) == ('BSDF_TRANSPARENT', 'BSDF_DIFFUSE')
        _weather(layer, _source(top, 2), int(m.name[len(SALT):]))
        w = film.inputs['Color'].default_value[1] / .479
        film.inputs['Color'].default_value = (.376*w, .449*w, .486*w, 1.)
        clear.inputs['Color'].default_value = tuple(k*min(1.014, w) for k in (.808, .936, .947)) + (1.,)
    t.update_tag()


def _lights(mesh):
    return [p for p in mesh.polygons if mesh.materials[p.material_index].name.startswith(SALT)]


def _seat(mesh, faces):
    """Seat each pane flat in its own rebate. Leave the opened lights ajar."""
    for p in faces:
        assert len(p.vertices) == 4 and p.normal.x > .92
        v = [mesh.vertices[i].co for i in p.vertices]
        # The old corners had two different slopes along the glazing
        # bars. A flat-shaded quad of that shape had a hard diagonal
        # seam. Reuse the two independent errors as pitch and yaw.
        a, b, c, d = [pt.x for pt in v]
        lift = .5 * (d + c - a - b)
        opening = lift > .1
        center = .25 * (a+b+c+d) - (.017 if opening else 0.)
        across = .25 * (a-b-c+d) * (.45 if opening else .69)
        pitch = .5 * lift if opening else .25 * (a-b+c-d) * .51
        v[0].x, v[1].x = center + across - pitch, center - across - pitch
        v[2].x, v[3].x = center - across + pitch, center + across + pitch
        # +X is indoors. Flip just the glass, keeping the original UV
        # corners attached to the vertices and the boarded bays intact.
        p.flip()
    mesh.update()


def _end_faces(mesh):
    # Only the west cut ends of the room and bleacher blocks behind
    # the first two bays. The ends meet in a plane 302 mm behind the
    # glass. The interior sides, door fronts and trim keep their colours.
    return [p for p in mesh.polygons if p.normal.x < -.999 and abs(p.center.x-.109) < .0005
            and mesh.materials[p.material_index].name in END_FINISHES]


def _bar_data(mesh):
    # The original sash is a series of separate rectangular timbers.
    v = np.empty((len(mesh.vertices), 3), dtype='f')
    mesh.vertices.foreach_get('co', v.ravel())
    boxes = v.reshape(-1, 8, 3)
    center = (boxes.max(axis=1)+boxes.min(axis=1))*.5
    size = np.ptp(boxes, axis=1)
    return boxes, center, size


def _muntins(mesh):
    """Keep the established grid. Reduce the apparent depth at a raking view."""
    # In the beach photograph the glass is still visible between slim
    # vertical bars, even seen at a grazing angle. Keep the deeper bars
    # between groups and along the major horizontal rails.
    boxes, center, size = _bar_data(mesh)

    def section(old, new, x, count):
        mask = np.max(np.abs(size-old), axis=1) < .00002
        assert np.count_nonzero(mask) == count
        diff = boxes[mask] - center[mask, None, :]
        diff *= (np.array(new) / size[mask])[:, None, :]
        center[mask, 0] = x
        boxes[mask] = diff + center[mask, None, :]

    section((.139,.055,10.592), (.058,.043,10.592), -6.302, 84)
    section((.139,.082,10.592), (.086,.077,10.592), -6.310, 48)
    section((.103,.5964,.047), (.065,.5964,.041), -6.304, 1100)
    mesh.vertices.foreach_set('co', boxes.ravel())
    mesh.update()
    # The final pane in each bay ended short of the next post. Copy
    # the matching first stile to close that 17 mm slit. Duplicate its
    # faces so the wood grain, finish and edge treatment go with it.
    leading = [np.flatnonzero((np.abs(center[:,1]-(-30.309+7*j)) < .00002)
                              & (np.abs(size[:,2]-10.592) < .00002)).item()
               for j in range(14)]
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        bm.verts.ensure_lookup_table()
        verts = [bm.verts[i*8+k] for i in leading for k in range(8)]
        edges = {e for v in verts for e in v.link_edges}
        faces = {f for v in verts for f in v.link_faces}
        assert len(edges) == 14*12 and len(faces) == 14*6
        source = verts + sorted(edges, key=lambda e:e.index) + sorted(faces, key=lambda f:f.index)
        copies = bmesh.ops.duplicate(bm, geom=source)['geom']
        for v in copies:
            if isinstance(v, bmesh.types.BMVert):
                v.co.y += 11.*.5962
        bm.to_mesh(mesh)
    finally:
        bm.free()
    mesh.update()


def _check_bars(mesh):
    boxes, center, size = _bar_data(mesh)
    assert len(boxes) == 2056
    for dim, count in [((.058,.043,10.592),84), ((.086,.077,10.592),60),
                       ((.065,.5964,.041),1100), ((.126,.077,10.592),24)]:
        mask = np.max(np.abs(size-dim), axis=1) < .00002
        assert np.count_nonzero(mask) == count
    upright = np.abs(size[:,2]-10.592) < .00002
    expected = [-30.309+7.*j+i*.5962 for j in range(14) for i in range(12)]
    assert np.max(np.abs(np.sort(center[upright,1])-expected)) < .00002
    return True


def _materials(sc):
    objs = [sc.objects[WEST]] + [sc.objects[f'Glazed roof • span {i}'] for i in range(1,4)]
    return {m.name:m for ob in objs for m in ob.data.materials if m.name.startswith((SALT, ROOF))}


def apply(sc):
    """Run once after the house and the interior have been linked."""
    mesh = sc.objects[WEST].data
    backing = sc.objects[SOUTH].data
    if SHEET in mesh:
        return verify(sc)
    faces = _lights(mesh)
    ends = _end_faces(backing)
    materials = _materials(sc)
    assert mesh.users == backing.users == sc.objects[SASH].data.users == 1
    assert len(faces) == COUNT and len(ends) == 19 and len(materials) == 14
    assert SHEET not in bpy.data.node_groups
    _seat(mesh, faces)
    _muntins(sc.objects[SASH].data)
    # Use the existing door colour for the unfinished, window-facing
    # returns. An adjacent white wall would otherwise be nearly as
    # bright as the putty in direct sun through the pane.
    i = backing.materials.find(BACK)
    assert i >= 0
    for p in ends:
        p.material_index = i
    backing.update()
    group = _optics()
    for m in materials.values():
        _material(m, group)
    mesh[SHEET] = 'One plane per light, glazed towards the Pacific. Raised casements retain their hinge angles.'
    mesh['West return faces'] = [p.index for p in ends]
    return verify(sc)


def verify(sc):
    """Audit the stored mesh and every connection to the optical group."""
    mesh = sc.objects[WEST].data
    faces = _lights(mesh)
    assert len(faces) == COUNT and SHEET in mesh
    _check_bars(sc.objects[SASH].data)
    uv = mesh.uv_layers['UVMap'].data
    lifted = 0
    for p in faces:
        assert len(p.vertices) == 4 and p.normal.x < -.92
        a, b, c, d = [mesh.vertices[i].co for i in p.vertices]
        assert (a+c-b-d).length < 1.e-5
        assert abs(d.y-a.y-.5962) < 1.e-5 and abs(b.z-a.z-.88) < 1.e-5
        assert [tuple(uv[i].uv) for i in p.loop_indices] == [(0.,0.), (0.,1.), (1.,1.), (1.,0.)]
        if b.x-a.x > .1:
            # The bottom of an open light sits between its two cheeks.
            assert .16 < b.x-a.x < .35 and abs((b.x+c.x)*.5+6.308) < 1.e-5
            lifted += 1
        else:
            # Even the shallowest glazing bar encloses the sheet.
            assert all(-6.331 < v.x < -6.273 for v in (a,b,c,d))
    assert lifted == 21
    backing = sc.objects[SOUTH].data
    assert len(mesh['West return faces']) == 19
    for i in mesh['West return faces']:
        p = backing.polygons[i]
        assert p.normal.x < -.999 and abs(p.center.x-.109) < .0005
        assert backing.materials[p.material_index].name == BACK
    group = bpy.data.node_groups[SHEET]
    assert abs(group['Index of refraction'] - INDEX) < 1.e-6
    assert all(l.is_valid for l in group.links)
    mats = _materials(sc)
    assert len(mats) == 14
    for m in mats.values():
        t = m.node_tree
        dest = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
        top = _source(dest, 'Surface')
        pane = _source(top, 0)
        assert pane.node_tree == group and all(l.is_valid for l in t.links)
        assert _source(pane, 'Normal') == _source(_source(top, 2), 'Normal')
        assert not any(n.type == 'FRESNEL' for n in t.nodes)
    print(f'West glazing • {len(faces)} lights, {lifted} open, {len(mats)} sheet materials', flush=True)
    return len(faces), lifted, len(mats)
