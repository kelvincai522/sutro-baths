"""Follow the springboard diver's reach from the backswing to the water.

The original board, rig action and simulated water are untouched. A local
pose solve retains the elbow hinge, distributes pronation along the radius,
and articulates the original fifteen phalanges of each hand. A membrane
solve over the shoulder and the bound trim keeps the armhole above the skin.

The installer packs these displacements and the water-bead anchors in the
existing mesh. After installation the scene plays using only native Blender
keys and geometry nodes. It requires neither a handler nor an external cache.
"""
from pathlib import Path
import numpy as np
from perch import BONES, _attr, _geo, _keys, _math, _named, _node, _vec, _wire

TABLE = Path(__file__).resolve().parent/'springline'/'poses.npz'
BODY = 'Spring dive'
DETAIL = 'Approach • hair and beads'
SEAM = 'Spring dive • shoulder seam'
TENSION = 'At the board • local surface stretch'
REACH = 'Spring dive • reaching for the water'
DROPS = 'Spring dive • beads on the moving skin'
WINDOW = 'Spring reach • place and release'
REFERENCE = 'Spring reach • shoulder reference'
AERIAL = 'Spring reach • unblended position'
ANCHORS = 'Spring reach • bead anchors'
BANKS = ('Spring reach • I', 'Spring reach • II', 'Spring reach • III')
FIRST, FULL, LAST = 381.5, 383.85, 417.625
FRAMES = np.arange(FIRST, LAST+.01, .125)
ARM_POINTS, MODES = 8103, 39
WET_BEGIN, WET_ROWS, WET_POINTS = 102672, 35530, 23590


def _corners(me, label, data):
    """Use existing indexed storage, keeping every vertex and UV intact."""
    data = np.asarray(data).reshape(-1, 3)
    dst = np.zeros((len(me.loops), 3), 'f')
    assert label not in me.attributes and len(data) <= len(dst)
    dst[:len(data)] = data
    layer = me.attributes.new(label, 'FLOAT_VECTOR', 'CORNER')
    assert layer.name == label
    layer.data.foreach_set('vector', dst.ravel())


def _pack(obj, table):
    me = obj.data
    assert len(me.vertices) == 19455 and len(me.loops) == 109230
    assert me.users == 1 and WINDOW not in me.attributes
    ids, gate = table['ids'], table['gate']
    assert len(ids) == ARM_POINTS and np.all(np.diff(ids) > 0)
    # The sign flags the late shoulder override. Everywhere else a field
    # is simply an offset from the incoming, fully posed vertex.
    window = np.zeros((len(me.vertices), 3), 'f')
    window[ids, 0] = np.arange(1, len(ids)+1)*np.where(gate[:, 0] > .5, 1., -1.)
    window[ids, 1:] = gate[:, 1:]
    _attr(obj, WINDOW, window)
    reference = np.zeros_like(window)
    reference[ids] = table['reference']
    _attr(obj, REFERENCE, reference)
    modes = table['modes']
    assert modes.shape == (MODES, len(ids), 3)
    for name, bank in zip(BANKS, np.split(modes, len(BANKS))):
        _corners(me, name, bank)
    _corners(me, ANCHORS, table['drops'])
    me.update()


def _weight(t, where, panel, values):
    """Ordinary linear action channels sampled at eighth frames."""
    import bpy
    n = _node(t, 'ShaderNodeValue', where, 'Reach %02d' % (panel+1))
    value = n.outputs[0]
    value.default_value = 0.
    value.keyframe_insert(data_path='default_value', frame=FIRST, group='In the air')
    c = t.animation_data.action.fcurves.find(value.path_from_id('default_value'))
    c.extrapolation = 'CONSTANT'
    pts = c.keyframe_points
    pts.add(len(FRAMES)-1)
    pts.foreach_set('co', np.column_stack((FRAMES, values)).astype('f').ravel())
    linear = bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    pts.foreach_set('interpolation', np.full(len(pts), linear, 'i'))
    c.update()
    return value


def _sample(t, where, geometry, field, index, domain, label):
    n = _node(t, 'GeometryNodeSampleIndex', where, label)
    n.data_type = 'FLOAT_VECTOR'
    n.domain = domain
    _wire(t, n, 'Geometry', geometry)
    _wire(t, n, 'Value', field)
    _wire(t, n, 'Index', index)
    return n.outputs['Value']


def _split(t, where, field):
    n = _node(t, 'ShaderNodeSeparateXYZ', where)
    _wire(t, n, 'Vector', field)
    return n.outputs


def _smooth(t, where, value, low, high, label):
    n = _node(t, 'ShaderNodeMapRange', where, label)
    n.interpolation_type = 'SMOOTHSTEP'
    n.clamp = True
    for i, arg in enumerate((value, low, high, 0., 1.)):
        _wire(t, n, i, arg)
    return n.outputs[0]


def _finish(t, x, feed, geometry, target, time, end, duration, select):
    """Blend on in the backswing and settle each surface before first wetting."""
    elapsed = _math(t, (x, -385), 'SUBTRACT', end, time)
    up = _smooth(t, (x+213, -128), time, FIRST, FULL, 'Take up the load')
    down = _smooth(t, (x+213, -474), elapsed, 0., duration, 'Return above the spray')
    gain = _math(t, (x+461, -140), 'MULTIPLY', up, down)
    p = _node(t, 'GeometryNodeInputPosition', (x+5, 375)).outputs[0]
    diff = _vec(t, (x+226, 338), 'SUBTRACT', target, p)
    offset = _vec(t, (x+717, 283), 'SCALE', diff, gain)
    moving = _math(t, (x+493, 534), 'GREATER_THAN', elapsed, 0.)
    if select is not None:
        moving = _math(t, (x+722, 554), 'MULTIPLY', moving, select)
    place = _node(t, 'GeometryNodeSetPosition', (x+974, 620), 'Active surface')
    _wire(t, place, 'Geometry', geometry)
    _wire(t, place, 'Selection', moving)
    _wire(t, place, 'Offset', offset)
    after = _math(t, (x+692, 5), 'GREATER_THAN', time, FIRST)
    before = _math(t, (x+692, -253), 'LESS_THAN', time, LAST)
    both = _math(t, (x+976, -76), 'MULTIPLY', after, before)
    switch = _node(t, 'GeometryNodeSwitch', (x+1226, 884), 'Unchanged outside the dive')
    switch.input_type = 'GEOMETRY'
    _wire(t, switch, 'Switch', both)
    _wire(t, switch, 'False', feed)
    _wire(t, switch, 'True', place.outputs[0])
    _wire(t, _node(t, 'NodeGroupOutput', (x+1476, 884)), 0, switch.outputs[0])
    assert all(link.is_valid for link in t.links)


def _surface(obj, table):
    t = _geo(REACH)
    feed = _node(t, 'NodeGroupInput', (-4060, 795), 'Posed swimmer').outputs[0]
    time = _node(t, 'GeometryNodeInputSceneTime', (-840, 1530)).outputs['Frame']
    slot, end, duration = _split(t, (-3835, 295), _named(t, (-4080, 345), WINDOW))
    row = _math(t, (-3600, 265), 'ABSOLUTE', slot)
    row = _math(t, (-3380, 264), 'SUBTRACT', row, 1.)
    curves = table['curves']
    assert curves.shape == (len(FRAMES), MODES)
    assert np.array_equal(table['frames'], FRAMES)
    entries = MODES//len(BANKS)
    fields = []
    for i in range(MODES):
        bank, panel = divmod(i, entries)
        y = 367*(MODES//2-i)
        if not panel:
            values = _named(t, (-3560, y-2205), BANKS[bank])
        index = _math(t, (-3150, y), 'ADD', row, float(panel*ARM_POINTS))
        data = _sample(t, (-2890, y), feed, values, index, 'CORNER', 'Mode %02d' % (i+1))
        weight = _weight(t, (-2890, y-235), i, curves[:, i])
        fields.append((_vec(t, (-2648, y-65), 'SCALE', data, weight), y))
    # Pairwise addition limits roundoff, including at short exposure times.
    x = -2394
    while len(fields) > 1:
        next_level = []
        for i in range(0, len(fields), 2):
            v, y = fields[i]
            if i+1 < len(fields):
                other, z = fields[i+1]
                y = (y+z)*.5
                v = _vec(t, (x, y), 'ADD', v, other)
            next_level.append((v, y))
        fields = next_level
        x += 227
    # At full extension the armature can choose opposite quaternion
    # hemispheres across the armhole. Use a common shoulder reference
    # through that turn, including the centre-back seam of the jersey.
    p = _node(t, 'GeometryNodeInputPosition', (-799, 775)).outputs[0]
    reference = _named(t, (-803, 580), REFERENCE)
    turn = _smooth(t, (-540, 1446), time, 401., 405.5, 'Full shoulder elevation')
    shoulder = _math(t, (-522, 955), 'GREATER_THAN', slot, 0.)
    amount = _math(t, (-285, 1048), 'MULTIPLY', shoulder, turn)
    follow = _vec(t, (-536, 659), 'SUBTRACT', reference, p)
    delta = _vec(t, (-39, 751), 'SCALE', follow, amount)
    offset = _vec(t, (225, 604), 'ADD', fields[0][0], delta)
    target = _vec(t, (451, 648), 'ADD', p, offset)
    keep = _math(t, (242, 318), 'GREATER_THAN', end, 0.)
    choose = _node(t, 'GeometryNodeSwitch', (676, 672), 'Original torso and legs')
    choose.input_type = 'VECTOR'
    _wire(t, choose, 'Switch', keep)
    _wire(t, choose, 'False', p)
    _wire(t, choose, 'True', target)
    # Beads read this intermediate position, so the release envelope acts
    # once on each bead and once on the underlying arm.
    store = _node(t, 'GeometryNodeStoreNamedAttribute', (907, 997), 'Surface for the beads')
    store.data_type = 'FLOAT_VECTOR'
    store.domain = 'POINT'
    _wire(t, store, 'Geometry', feed)
    _wire(t, store, 'Name', AERIAL)
    _wire(t, store, 'Value', choose.outputs[0])
    _finish(t, 1384, feed, store.outputs[0], _named(t, (1159, 399), AERIAL),
            time, end, duration, None)
    t.animation_data.action.name = REACH
    index = list(obj.modifiers).index(obj.modifiers[TENSION])
    mod = obj.modifiers.new(REACH, 'NODES')
    mod.node_group = t
    obj.modifiers.move(len(obj.modifiers)-1, index)
    obj.update_tag()


def _beads(obj, body):
    """Each whole droplet rides an orthonormal frame on one skin triangle."""
    t = _geo(DROPS)
    feed = _node(t, 'NodeGroupInput', (-2450, 1435), 'Original details').outputs[0]
    src = _node(t, 'GeometryNodeObjectInfo', (-2498, 1118), 'Springboard diver')
    src.transform_space = 'RELATIVE'
    _wire(t, src, 'Object', body)
    _wire(t, src, 'As Instance', False)
    geometry = src.outputs['Geometry']
    index = _node(t, 'GeometryNodeInputIndex', (-2487, 57)).outputs[0]
    row = _math(t, (-2257, 75), 'SUBTRACT', index, float(WET_BEGIN))
    profile = _named(t, (-2509, 544), ANCHORS)

    def read(panel, y, label):
        key = _math(t, (-2029, y), 'ADD', row, float(panel*WET_ROWS))
        data = _sample(t, (-1772, y+31), geometry, profile, key, 'CORNER', label)
        return _split(t, (-1527, y), data)

    tri = read(0, 714, 'Skin triangle')
    a, b, end = read(1, 198, 'Location and time of release')
    rel = read(2, -268, 'Undistorted bead')
    c = _math(t, (-1243, 155), 'SUBTRACT', 1., _math(t, (-1301, -110), 'ADD', a, b))
    positions = _named(t, (-1200, 1320), AERIAL)
    verts, terms = [], []
    for j, weight in enumerate((a, b, c)):
        y = 1069-327*j
        v = _sample(t, (-947, y), geometry, positions, tri[j], 'POINT', 'Skin %d' % (j+1))
        verts.append(v)
        terms.append(_vec(t, (-698, y), 'SCALE', v, weight))
    centre = _vec(t, (-117, 976), 'ADD', _vec(t, (-397, 1029), 'ADD', *terms[:2]), terms[2])

    def normal(x, y, v):
        n = _node(t, 'ShaderNodeVectorMath', (x, y))
        n.operation = 'NORMALIZE'
        _wire(t, n, 0, v)
        return n.outputs[0]

    a, b, c = verts
    x = normal(-389, 223, _vec(t, (-671, 225), 'SUBTRACT', b, a))
    v = _vec(t, (-657, -72), 'SUBTRACT', c, a)
    z = normal(80, -93, _vec(t, (-149, -53), 'CROSS_PRODUCT', x, v))
    y = _vec(t, (355, 71), 'CROSS_PRODUCT', z, x)
    target = centre
    for j, axis in enumerate((x, y, z)):
        term = _vec(t, (615, 444-289*j), 'SCALE', axis, rel[j])
        target = _vec(t, (855+222*j, 926), 'ADD', target, term)
    onset = _math(t, (188, -607), 'SUBTRACT', end, 416.14)
    length = _math(t, (453, -617), 'MULTIPLY', onset, 1.63/1.30)
    duration = _math(t, (692, -608), 'ADD', .57, length)
    time = _node(t, 'GeometryNodeInputSceneTime', (944, -479)).outputs['Frame']
    low = _math(t, (637, 1408), 'GREATER_THAN', row, -.5)
    high = _math(t, (640, 1170), 'LESS_THAN', row, WET_ROWS-.5)
    wet = _math(t, (910, 1298), 'MULTIPLY', low, high)
    _finish(t, 1536, feed, feed, target, time, end, duration, wet)
    obj.modifiers.new(DROPS, 'NODES').node_group = t
    obj.update_tag()


def _read(me, label, domain):
    a = me.attributes[label]
    assert a.domain == domain and a.data_type == 'FLOAT_VECTOR'
    data = np.empty((len(a.data), 3), 'f')
    a.data.foreach_get('vector', data.ravel())
    assert np.isfinite(data).all()
    return data


def _group(obj, label):
    mod = obj.modifiers[label]
    assert mod.show_render and mod.show_viewport and mod.type == 'NODES'
    t = mod.node_group
    assert t and all(link.is_valid for link in t.links)
    controls = {(n.operation, n.inputs[1].default_value) for n in t.nodes
                if n.type == 'MATH' and n.operation in ('GREATER_THAN', 'LESS_THAN')
                and n.inputs[0].is_linked and not n.inputs[1].is_linked}
    assert {('GREATER_THAN', FIRST), ('LESS_THAN', LAST)} <= controls
    switch, = [n for n in t.nodes if n.bl_idname == 'GeometryNodeSwitch'
               and n.input_type == 'GEOMETRY']
    assert switch.inputs['False'].links[0].from_node.type == 'GROUP_INPUT'
    assert switch.inputs['True'].links[0].from_node.bl_idname == 'GeometryNodeSetPosition'
    return t


def verify(sc):
    """Check the embedded data without stepping the scene or reading a cache."""
    body, detail = sc.objects[BODY], sc.objects[DETAIL]
    assert body.parent == detail.parent
    assert len(body.data.vertices) == 19455 and len(detail.data.vertices) == 246307
    for obj, name in ((body, REACH), (detail, DROPS)):
        order = list(obj.modifiers)
        assert order.index(obj.modifiers[SEAM]) < order.index(obj.modifiers[name])
    assert list(body.modifiers).index(body.modifiers[REACH]) < list(body.modifiers).index(body.modifiers[TENSION])
    t = _group(body, REACH)
    g = _group(detail, DROPS)
    donor, = [n for n in g.nodes if n.bl_idname == 'GeometryNodeObjectInfo']
    assert donor.inputs['Object'].default_value == body
    assert sum(n.bl_idname == 'GeometryNodeSampleIndex' for n in t.nodes) == MODES
    assert sum(n.bl_idname == 'GeometryNodeSampleIndex' for n in g.nodes) == 6
    curves = t.animation_data.action.fcurves
    assert len(curves) == MODES
    for curve in curves:
        values = _keys(curve)
        assert np.array_equal(values[:, 0], FRAMES)
        assert np.isfinite(values).all() and abs(values[:, 1]).max() <= 1.00001
        assert all(k.interpolation == 'LINEAR' for k in curve.keyframe_points)
    me = body.data
    slots = _read(me, WINDOW, 'POINT')
    y = slots[slots[:, 1] > 0.]
    assert np.array_equal(abs(y[:, 0]), np.arange(1, ARM_POINTS+1))
    assert 416.13 < y[:, 1].min() < 416.15 and 417.43 < y[:, 1].max() < 417.45
    assert np.isclose(y[:, 2].min(), .57) and np.isclose(y[:, 2].max(), 2.2)
    assert _read(me, REFERENCE, 'POINT')[:, 2].max() > .9
    for bank in BANKS:
        data = _read(me, bank, 'CORNER')
        assert not data[(MODES//len(BANKS))*ARM_POINTS:].any()
    wet = _read(me, ANCHORS, 'CORNER')[:3*WET_ROWS].reshape(3, WET_ROWS, 3)
    select = wet[1, :, 2] > 0.
    assert select.sum() == WET_POINTS
    tri = wet[0, select]
    assert (tri >= 0.).all() and (tri < len(me.vertices)).all() and np.all(tri == tri.astype('i'))
    bary = wet[1, select, :2]
    assert bary.min() >= -.00001 and np.max(bary.sum(1)) <= 1.00001
    return dict(points=ARM_POINTS, beads=len(np.unique(wet[:2, select].transpose(1,0,2).reshape(-1,6), axis=0)),
                wet_points=WET_POINTS, samples=len(FRAMES), modes=MODES,
                first=FIRST, last=LAST)


def apply(sc):
    """Install once on the original springboard performance."""
    body, detail = sc.objects[BODY], sc.objects[DETAIL]
    if REACH in body.modifiers or DROPS in detail.modifiers:
        return verify(sc)
    assert body.parent == detail.parent
    assert tuple(g.name for g in body.vertex_groups) == tuple(BONES)
    assert len(detail.data.vertices) == 246307
    assert SEAM in body.modifiers and SEAM in detail.modifiers and TENSION in body.modifiers
    with np.load(TABLE, allow_pickle=False) as q:
        assert all(np.isfinite(q[k]).all() for k in q.files)
        _pack(body, q)
        _surface(body, q)
        _beads(detail, body)
    return verify(sc)
