"""Hair in the north pool and along its galleries, frames 652–778.

The swimmers share body meshes with other performers. Keep the body edit
entirely in the selected objects' modifier stacks. The new materials are
assigned only on evaluated geometry while the camera is at the north end.
For close views there are already 986 head-weighted locks per person. Move
some of them down over the temples and nape in the original fitted head
space, retaining their topology, UVs, animation and skin weights.
"""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

from finishes import node, connect, vec, calc, noise, rgb, bump


POOL = (226, 227, 228, 229, 230, 232, 233, 234, 235, 236, 238, 241)
UPPER = tuple(range(570, 585))
DECK = tuple(range(556, 561))
DETAIL = (229, 230, 234, 235, 238, 241, *range(579, 585), *DECK)
KNOTS = (228, 560)
ROLES = {k: 'Treading water' for k in POOL}
ROLES.update(zip(UPPER, ('Lookout • '+s for s in (
    'hip', 'speak', 'rail', 'bow', 'rail', 'hip', 'at_rest', 'fold',
    'rail', 'point', 'rail', 'hip', 'at_rest', 'fold', 'wave'))))
ROLES.update(zip(DECK, ('Deck • '+s for s in ('at_rest', 'bow', 'rail', 'at_rest', 'hip'))))
ROLES.update({241: 'slow', 578: 'Life saver', 558: 'Life saver'})
MOD = 'North pool • hair'
FORM = 'North pool • shape the locks'
KNOT = 'North pool • coil the knot'
SHADE = 'North pool • light on the hair'
COMB = 'Forelock • direction'
SUN = 'Forelock • daylight'
TRACES = 'Forelock • loose ends'
LABEL = ' · north'


def _cast(sc):
    for k, name in ROLES.items():
        actor = sc.objects.get(name+'  ·  '+str(k))
        if actor is None:
            continue
        trim = sc.objects.get('Sea bathing • '+str(k)) if k in DETAIL else None
        yield k, actor, trim


def _slots(o, trim=False):
    return [i for i, s in enumerate(o.material_slots) if s.material and
            (' · locks' in s.material.name if trim else s.material.name.startswith('Groom •'))]


def _fit(o, k):
    m = o.data
    v = np.empty((len(m.vertices), 3), 'f')
    m.vertices.foreach_get('co', v.ravel())
    pattern = m.attributes.get('Pattern '+str(k))
    if pattern:
        a = np.empty_like(v)
        pattern.data.foreach_get('vector', a.ravel())
        v += a
    return v


def _triangles(o, slots):
    m = o.data
    assert len(m.loops) == 3*len(m.polygons)
    f = np.empty(len(m.loops), np.int32)
    s = np.empty(len(m.polygons), np.int32)
    m.loops.foreach_get('vertex_index', f)
    m.polygons.foreach_get('material_index', s)
    return f.reshape(-1, 3)[np.isin(s, slots)]


def _unit(a):
    return a/np.maximum(1e-9, np.linalg.norm(a, axis=-1, keepdims=True))


def _ramp(a, lo, hi):
    r = np.clip((a-lo)/(hi-lo), 0., 1.)
    return r*r*(3.-2.*r)


class _Scalp:
    """Project a comb line onto the outermost layer of the fitted haircut."""

    def __init__(self, actor, k, center):
        self.center = center
        v = _fit(actor, k)
        f = _triangles(actor, _slots(actor))
        used, local = np.unique(f.ravel(), return_inverse=True)
        self.surface = BVHTree.FromPolygons(v[used], local.reshape(-1, 3), all_triangles=True)

    def trace(self, u, t):
        # u moves from ear to ear. t sweeps from the brow over the crown.
        a = np.cos(u)
        q = _unit(np.stack([.081*np.sin(u), -.105*a*np.cos(t), .11*a*np.sin(t)], -1))
        d = q.reshape(-1, 3)
        hit = self.surface.ray_cast
        lengths = np.array([hit(p, -n, .205)[3] or 0.
                            for p, n in zip(self.center+.25*d, d)])
        valid = (lengths > 0.).reshape(u.shape)
        radius = (.25-lengths).reshape(u.shape)
        # Continue a few millimetres over a cutout or the edge of the fringe.
        # Do not let a missing ray carry a loose tip out beyond the haircut.
        for i in np.flatnonzero(~valid.all(1)):
            keep = np.flatnonzero(valid[i])
            radius[i] = (np.interp(np.arange(u.shape[1]), keep, radius[i, keep])
                         if len(keep) else .078)
        for _ in range(2):
            radius[:, 1:-1] = (.25*radius[:, :-2]+.5*radius[:, 1:-1]+.25*radius[:, 2:])
        return self.center+q*radius[..., None], q, valid


def _tube(line, outward, radius):
    # Wind the new three-point rings the same way as the existing triangles.
    tangent = _unit(np.gradient(line, axis=1))
    across = _unit(np.cross(tangent, outward))
    up = _unit(np.cross(tangent, across))
    a = (np.arange(3)*(2.*np.pi/3.))[:, None]
    cross = across[..., None, :]*np.cos(a)+.72*up[..., None, :]*np.sin(a)
    return line[..., None, :]+cross*radius[..., None, None]


def _coils(scalp, rng, samples, count, wet):
    # Paired short curls. A greater share goes to the back where the original
    # groom has very little coverage, especially in the side view of #230.
    def pair(lo, hi):
        return np.repeat(rng.uniform(lo, hi, ((count+1)//2, 1)), 2, axis=0)[:count]
    t = np.linspace(0., 1., samples)[None, :]
    arc = np.sin(np.pi*t)
    u = pair(-1.17, 1.17)+rng.normal(0., .011, (count, 1))
    bend = pair(1.19, 3.6)-.36*u**2
    twist = pair(0., 6.28)+pair(5.5, 11.4)*t
    width = pair(.019, .046)
    v = u+width*np.cos(twist)
    a = bend+pair(.072, .19)*t+width*np.sin(twist)
    line, normal, hits = scalp.trace(v, a)
    lift = (.0039 if wet else .0051)+pair(-.001, .0024)
    height = -.0022+arc*(lift+.0015*np.sin(twist))
    radius = rng.uniform(.00031, .00076, (count, 1))*(1.-.92*_ramp(t, .60, 1.))
    return _tube(line+normal*height[..., None], normal, radius), hits.mean(1) >= .84


def _fringe(scalp, rng, samples, count, sign, wet):
    # Small, uneven groups pulled forward over the roots. Find the actual
    # hairline for each lock so the tip follows its edge above the forehead.
    def tuft(lo, hi):
        return np.repeat(rng.uniform(lo, hi, (count//4, 1)), 4, axis=0)
    t = np.linspace(0., 1., samples)[None, :]
    arc = np.sin(np.pi*t)
    u = np.repeat(np.linspace(-.99, .99, count//4), 4)[:, None]
    u += tuft(-.022, .022)+rng.normal(0., .011, (count, 1))
    scan = np.linspace(.13, .96, 38)
    _, _, hits = scalp.trace(*np.broadcast_arrays(u, scan[None, :]))
    edge = np.maximum(scan[np.argmax(hits, axis=1), None], .324-.17*u**2)
    root = edge+tuft(.24, .53)
    tip = edge+tuft(-.091, .035)+rng.normal(0., .021, (count, 1))
    turn = (.127+.064*np.cos(12.*u+sign))*sign
    q = u-turn*(1.-t)+.062*arc*np.sin(8.*u+.4)
    line, normal, ok = scalp.trace(q, root*(1.-t)+tip*t)
    bunch = tuft(0., 1.)
    lift = (.0032 if wet else .005)+.005*bunch+rng.uniform(-.001, .001, (count, 1))
    h = -.0025+arc*lift+.002*_ramp(t, .6, 1.)
    line += normal*h[..., None]
    line[..., 2] -= (.002+.006*bunch)*_ramp(t, .67, 1.)
    radius = rng.uniform(.00029, .00071, (count, 1))*(1.-.965*_ramp(t, .46, 1.))
    return _tube(line, normal, radius), (ok[:, :4].sum(1) >= 3) & hits.any(1)


def _nape(scalp, rng, samples, count, sign, wet):
    def tuft(lo, hi):
        return np.repeat(rng.uniform(lo, hi, (count//6, 1)), 6, axis=0)
    t = np.linspace(0., 1., samples)[None, :]
    arc = np.sin(np.pi*t)
    u = np.repeat(np.linspace(-1.21, 1.21, count//6), 6)[:, None]
    u += tuft(-.023, .023)+rng.normal(0., .015, (count, 1))
    root = tuft(1.38, 2.51)-.4*u*u
    tip = tuft(3.18, 3.98)-.28*u*u+rng.normal(0., .064, (count, 1))
    q = u*(1.-.31*t**2)+sign*.126*arc+.038*arc*np.sin(10.*t+18.*u)
    line, normal, hits = scalp.trace(q, root*(1.-t)+tip*t)
    bunch = tuft(.0, 1.)
    lift = (.004 if wet else .006)+.0037*bunch+rng.uniform(-.0011, .0011, (count, 1))
    h = -.0027+arc**.72*lift+.0022*_ramp(t, .58, 1.)
    radius = rng.uniform(.00033, .00081, (count, 1))*(1.-.965*_ramp(t, .53, 1.))
    return _tube(line+normal*h[..., None], normal, radius), hits.mean(1) >= .84


def _lengths(actor, trim, k, center, sign, coils):
    v = _fit(trim, k)
    tri = _triangles(trim, _slots(trim, True))
    ends = np.arange(len(v))
    np.maximum.at(ends, tri.min(1), tri.max(1))
    end = np.flatnonzero(np.maximum.accumulate(ends) == np.arange(len(v)))
    sizes = np.diff(np.r_[-1, end])
    assert set(sizes) == {1, 36, 39, 48}
    scalp = _Scalp(actor, k, center)
    rng = np.random.default_rng(1912+317*k)
    wet = k in POOL
    delta = np.zeros_like(v)
    for n, group, expected in ((48, 7, 574), (39, 6, 264), (36, 4, 148)):
        ix = end[sizes == n, None]+np.arange(1-n, 1)
        assert len(ix) == expected
        steps = n//3
        old = v[ix].reshape(len(ix), steps, 3, 3)
        line = old.mean(2)
        normal = _unit(line-center)
        t = np.linspace(0., 1., steps)[None, :]
        arc = np.sin(np.pi*t)
        tuft = np.repeat(rng.uniform(0., 1., (len(ix)//group, 1)), group, axis=0)
        lift = (.0013 if wet else .0021)+tuft*.0035+rng.uniform(-.0011, .0011, tuft.shape)
        width = 1.27+.87*tuft+.18*arc if wet else 1.16+.58*tuft+.17*arc
        offset = normal*(arc*lift)[..., None]
        offset[..., 0] += sign*.0027*arc*np.sin(t*6.+tuft*4.)
        if n == 48:
            # Let the hair emerge gradually from the sideburns. Thickening
            # every root at once would make a row of teeth above the ears.
            side = _ramp(abs(line[:, :1, 0]), .037, .059)
            root = side*(1.-_ramp(t, .014, .285))
            width *= 1.-.77*root
            offset -= normal*(.0023*root)[..., None]
            offset[..., 2] += root*(.003+.007*tuft)
            offset[..., 1] += root*(.002+.004*tuft)
            if coils:
                width *= .84
                offset *= .77
        fresh = (line+offset)[:, :, None, :]+(old-line[:, :, None, :])*width[..., None, None]
        if coils:
            alt, keep = _coils(scalp, rng, steps, len(ix), wet)
            if n == 48:
                keep &= np.arange(len(ix)) % 7 >= 3
            fresh[keep] = alt[keep]
        elif n != 48:
            comb = _fringe if n == 36 else _nape
            alt, keep = comb(scalp, rng, steps, len(ix), sign, wet)
            fresh[keep] = alt[keep]
        # A root over bare skin below the cards would otherwise be lifted
        # by the wave without any scalp beneath it. Tuck in the first rings.
        anchor = _unit(fresh[:, 0].mean(1)-center)
        depth = .005
        if n == 48:
            depth = .0102 if coils else .0098 if wet else .013
        sink = depth*(1.-_ramp(t, 0., .196))
        fresh -= anchor[:, None, None, :]*sink[..., None, None]
        delta[ix] = (fresh-old).reshape(len(ix), n, 3)
    assert np.isfinite(delta).all()
    assert trim.data.users == 1 and TRACES not in trim.data.attributes
    attr = trim.data.attributes.new(name=TRACES, type='FLOAT_VECTOR', domain='POINT')
    attr.data.foreach_set('vector', delta.ravel())
    trim.data.update()


def _group(name, inputs, outputs, x0, x1, shader=False):
    t = bpy.data.node_groups.new(name, 'ShaderNodeTree' if shader else 'GeometryNodeTree')
    for direction, sockets in (('INPUT', inputs), ('OUTPUT', outputs)):
        for key, kind in sockets:
            t.interface.new_socket(name=key, in_out=direction, socket_type='NodeSocket'+kind)
    first = node(t, 'NodeGroupInput', x0, 300)
    end = node(t, 'NodeGroupOutput', x1, 300)
    return t, first.outputs, end


def _ease(t, a, lo, hi, x, y):
    b = node(t, 'ShaderNodeMapRange', x, y, interpolation_type='SMOOTHSTEP', clamp=True)
    for i, v in enumerate((a, lo, hi, 0., 1.)):
        connect(t, b, i, v)
    return b.outputs[0]


def _combine(t, x, y, *amounts):
    a = node(t, 'ShaderNodeCombineXYZ', x, y)
    for i, v in enumerate(amounts):
        connect(t, a, i, v)
    return a.outputs[0]


def _xyz(t, a, x, y):
    v = node(t, 'ShaderNodeSeparateXYZ', x, y)
    connect(t, v, 0, a)
    return v.outputs[:3]


def _shape():
    # This field runs in head space before the armature. The scalp cards and
    # the loose lengths use the same parting, waves and crown displacement.
    t, src, end = _group(FORM, [('Head', 'Vector'), ('Comb', 'Float'),
                                ('Coils', 'Float'), ('Lift', 'Float'), ('Grain', 'Float')],
                         [('Motion', 'Vector'), ('Direction', 'Vector')], -2600, 1900)
    p = src['Head']
    x, y, z = _xyz(t, p, -2380, 300)
    crown = _ease(t, z, .001, .112, -2090, 1160)
    front = _ease(t, y, .079, -.054, -2090, 830)
    edge = _ease(t, z, -.061, .062, -2090, 490)
    slope = vec(t, 'DOT_PRODUCT', p, (0., .207, -.131), -2100, 90)
    comb = calc(t, 'MULTIPLY_ADD', src['Comb'], slope, x, -1880, 60)
    bend = vec(t, 'DOT_PRODUCT', p, (4., 37., 27.), -2090, -190)
    wave = calc(t, 'SINE', bend, x=-1880, y=-190)
    u = calc(t, 'MULTIPLY_ADD', wave, .005, comb, -1650, 70)
    depth = calc(t, 'MULTIPLY_ADD', src['Coils'], .68, .32, -1870, -380)
    side = calc(t, 'ABSOLUTE', x, x=-2120, y=-658)
    side = _ease(t, side, .035, .078, -1870, -673)
    gain = calc(t, 'MULTIPLY_ADD', side, .59, depth, -1645, -677)
    across = calc(t, 'MINIMUM', gain, 1., x=-1447, y=-681)
    scale = _combine(t, -1650, -375, 1., depth, across)
    xyz = _combine(t, -1430, -200, u, y, z)
    sweep = vec(t, 'MULTIPLY', xyz, scale, -1220, -230)
    bias = _combine(t, -1430, -460, src['Grain'], .061, .074)
    streak = vec(t, 'ADD', sweep, bias, -1000, -275)
    connect(t, end, 'Direction', streak)

    # A soft trough next to a higher roll at the part. Close curls use an
    # isotropic texture and a low, irregular clearance all over the crown.
    mid = calc(t, 'MULTIPLY_ADD', src['Comb'], .031, u, -1440, 320)
    dist = calc(t, 'ABSOLUTE', mid, x=-1220, y=315)
    valley = _ease(t, dist, .017, 0., -1000, 365)
    crest = _ease(t, dist, .084, .018, -1000, 715)
    fold = calc(t, 'MULTIPLY_ADD', valley, -.007, .0042, -790, 450)
    bulk = calc(t, 'MULTIPLY', fold, crest, x=-550, y=550)
    quiff = calc(t, 'MULTIPLY_ADD', bulk, front, .0038, -289, 745)
    fullness = calc(t, 'MULTIPLY_ADD', quiff, crown, .0015, -57, 745)
    coarse = noise(t, streak, 33., 1.35, .58, -768, -130).outputs['Fac']
    rough = calc(t, 'SUBTRACT', coarse, .5, x=-510, y=-25)
    strength = calc(t, 'MULTIPLY_ADD', src['Coils'], .01, .013, -535, 220)
    ridges = calc(t, 'MULTIPLY_ADD', strength, rough, fullness, 169, 490)
    length = calc(t, 'MAXIMUM', ridges, .0003, x=384, y=493)
    reach = calc(t, 'MULTIPLY', edge, src['Lift'], x=374, y=765)
    out = calc(t, 'MULTIPLY', reach, length, x=615, y=530)
    n = vec(t, 'MULTIPLY', p, (1.61, 1., .91), -500, -450)
    n = vec(t, 'NORMALIZE', n, None, -300, -450)
    drift = calc(t, 'MULTIPLY', front, src['Comb'], x=145, y=100)
    dx = calc(t, 'MULTIPLY', drift, .52, x=350, y=110)
    dy = calc(t, 'MULTIPLY', front, -.33, x=350, y=-110)
    twist = _combine(t, 589, 147, dx, dy, 0.)
    toward = vec(t, 'ADD', n, twist, 813, 153)
    connect(t, end, 'Motion', vec(t, 'SCALE', toward, out, 1100, 443))
    return t


def _switch(t, choice, off, on, x, y):
    n = node(t, 'GeometryNodeSwitch', x, y, input_type='GEOMETRY')
    for i, v in enumerate((choice, off, on)):
        connect(t, n, i, v)
    return n.outputs[0]


def _store(t, geo, selected, value, name, domain, x, y):
    n = node(t, 'GeometryNodeStoreNamedAttribute', x, y,
             domain=domain, data_type='FLOAT_VECTOR', label=name)
    for key, v in [('Geometry', geo), ('Selection', selected), ('Name', name), ('Value', value)]:
        connect(t, n, key, v)
    return n.outputs[0]


def _knot_tree():
    # The two tied-up cuts have eight wrapped lengths over a small chignon.
    # Turn each length to a different pitch while keeping it against the bun.
    t, src, end = _group(KNOT, [('Geometry', 'Geometry'), ('Center', 'Vector'),
                                ('Start', 'Float'), ('Weight', 'Float')],
                         [('Geometry', 'Geometry')], -1750, 1710)
    p = node(t, 'GeometryNodeInputPosition', -1560, -173).outputs[0]
    local = vec(t, 'SUBTRACT', p, src['Center'], -1350, -122)
    idx = node(t, 'GeometryNodeInputIndex', -1530, 703).outputs[0]
    rel = calc(t, 'SUBTRACT', idx, src['Start'], x=-1321, y=670)
    start = calc(t, 'DIVIDE', rel, 160., x=-1098, y=702)
    band = calc(t, 'FLOOR', start, x=-887, y=712)
    j = calc(t, 'MAXIMUM', band, 0., x=-681, y=686)
    degree = calc(t, 'MULTIPLY_ADD', j, .125, -.236, -456, 711)
    pitch = calc(t, 'MULTIPLY', j, 2.12, x=-691, y=389)
    pitch = calc(t, 'SINE', pitch, x=-454, y=384)
    tip = calc(t, 'MULTIPLY_ADD', pitch, .182, degree, -233, 580)
    curl = vec(t, 'DOT_PRODUCT', local, (33., 48., 27.), -1122, -110)
    curl = calc(t, 'SINE', curl, x=-890, y=-126)
    angle = calc(t, 'MULTIPLY_ADD', curl, .113, tip, -5, 280)
    turn = calc(t, 'MULTIPLY', angle, src['Weight'], x=197, y=319)
    spin = node(t, 'ShaderNodeVectorRotate', 427, 293, rotation_type='X_AXIS')
    connect(t, spin, 'Vector', local)
    connect(t, spin, 'Angle', turn)
    delta = vec(t, 'SUBTRACT', spin.outputs[0], local, 689, 277)
    mat = node(t, 'GeometryNodeInputMaterialIndex', 428, 790).outputs[0]
    sel = calc(t, 'COMPARE', mat, 10., .1, 765, 802)
    move = node(t, 'GeometryNodeSetPosition', 1080, 585)
    for key, value in [('Geometry', src['Geometry']), ('Selection', sel), ('Offset', delta)]:
        connect(t, move, key, value)
    connect(t, end, 'Geometry', move.outputs[0])
    return t


def _modifier_tree():
    parameters = [('Geometry', 'Geometry'), ('Center', 'Vector'), ('Comb', 'Float'),
                  ('Coils', 'Float'), ('Lift', 'Float'), ('Wet', 'Float'), ('Grain', 'Float'),
                  ('Slot', 'Float'), ('Width', 'Float'), ('Lengths', 'Bool'),
                  ('Knot', 'Vector'), ('Band', 'Float'), ('Hair', 'Material')]
    t, src, end = _group(MOD, parameters, [('Geometry', 'Geometry')], -2270, 2380)
    t.is_modifier = True
    frame = node(t, 'GeometryNodeInputSceneTime', -2230, 965).outputs['Frame']
    rise = _ease(t, frame, 652., 669., -1970, 1170)
    fall = _ease(t, frame, 778., 760., -1970, 857)
    weight = calc(t, 'MULTIPLY', rise, fall, x=-1720, y=1031)
    live = calc(t, 'GREATER_THAN', weight, 0., x=690, y=1003)
    mat = node(t, 'GeometryNodeInputMaterialIndex', -2190, -203).outputs[0]
    d = calc(t, 'SUBTRACT', mat, src['Slot'], x=-1993, y=-145)
    dist = calc(t, 'ABSOLUTE', d, x=-1797, y=-145)
    selected = calc(t, 'LESS_THAN', dist, src['Width'], x=-1580, y=-145)
    v = node(t, 'GeometryNodeInputPosition', -2128, -1053).outputs[0]
    lengths = node(t, 'GeometryNodeInputNamedAttribute', -2000, -656, data_type='FLOAT_VECTOR')
    connect(t, lengths, 'Name', TRACES)
    path = lengths.outputs['Attribute']
    # The loose ends change direction under the haircut instead of sweeping
    # across the surface during the two short eases. Fixed locks stay put.
    radius = vec(t, 'SUBTRACT', v, src['Center'], -1872, -1041)
    travel = vec(t, 'LENGTH', path, None, -1815, -1286)
    transfer = _ease(t, travel, .009, .041, -1573, -1307)
    dip = calc(t, 'MULTIPLY_ADD', weight, .203, -.203, -1821, -1625)
    dip = calc(t, 'MULTIPLY', dip, weight, x=-1553, y=-1621)
    inset = calc(t, 'MULTIPLY', dip, transfer, x=-1317, y=-1285)
    sink = vec(t, 'SCALE', radius, inset, -1104, -1094)
    along = vec(t, 'SCALE', path, weight, -1596, -684)
    move = vec(t, 'ADD', along, sink, -1054, -827)
    local = vec(t, 'ADD', radius, move, -945, -571)
    profile = node(t, 'GeometryNodeGroup', -714, -336, node_tree=_shape())
    connect(t, profile, 'Head', local)
    for k in ('Comb', 'Coils', 'Lift', 'Grain'):
        connect(t, profile, k, src[k])
    mood = _combine(t, -470, 630, weight, src['Wet'], src['Coils'])
    first = _store(t, src['Geometry'], selected, mood, SUN, 'FACE', -195, 487)
    card = _store(t, first, selected, profile.outputs['Direction'], COMB, 'POINT', 31, 437)
    geo = _switch(t, src['Lengths'], card, src['Geometry'], 294, 419)
    delta = vec(t, 'SCALE', profile.outputs['Motion'], weight, -153, -163)
    offset = vec(t, 'ADD', move, delta, 103, -172)
    setpos = node(t, 'GeometryNodeSetPosition', 581, 334)
    for key, value in [('Geometry', geo), ('Selection', selected), ('Offset', offset)]:
        connect(t, setpos, key, value)
    tie = node(t, 'GeometryNodeGroup', 828, 253, node_tree=_knot_tree())
    for key, value in [('Geometry', setpos.outputs[0]), ('Center', src['Knot']),
                       ('Start', src['Band']), ('Weight', weight)]:
        connect(t, tie, key, value)
    bun = calc(t, 'GREATER_THAN', src['Band'], 0., x=827, y=622)
    hair = _switch(t, bun, setpos.outputs[0], tie.outputs[0], 1102, 444)
    shade = node(t, 'GeometryNodeSetMaterial', 1326, 307)
    for key, value in [('Geometry', hair), ('Selection', selected), ('Material', src['Hair'])]:
        connect(t, shade, key, value)
    done = _switch(t, src['Lengths'], shade.outputs[0], hair, 1577, 418)
    out = _switch(t, live, src['Geometry'], done, 1958, 401)
    connect(t, end, 'Geometry', out)
    return t


def _shader_tree():
    # Two scales of reflection. The narrow grooves follow the lifted locks,
    # while the larger groups vary in value, roughness and catchlight.
    channels = [('Base Color', 'Color'), ('Roughness', 'Float'), ('Specular IOR Level', 'Float')]
    t, src, end = _group(SHADE, channels+[('Diffuse', 'Float')],
                         channels+[('Normal', 'Vector'), ('Coat Weight', 'Float')], -2440, 1590, True)
    sky = node(t, 'ShaderNodeAttribute', -2340, 993, attribute_name=SUN)
    weight, wet, coils = _xyz(t, sky.outputs['Vector'], -2071, 975)
    comb = node(t, 'ShaderNodeAttribute', -2400, -106, attribute_name=COMB).outputs['Vector']
    bands = noise(t, comb, 74., 2., .56, -2100, 185)
    fibre = noise(t, comb, 281., 1.4, .6, -2100, -257)
    bands.inputs['Distortion'].default_value = .43
    fibre.inputs['Distortion'].default_value = .27
    ridge = calc(t, 'SUBTRACT', bands.outputs['Fac'], .5, x=-1791, y=256)
    fine = calc(t, 'SUBTRACT', fibre.outputs['Fac'], .5, x=-1791, y=-120)
    delta = calc(t, 'MULTIPLY_ADD', fine, .66, ridge, -1538, 117)
    level = calc(t, 'MULTIPLY_ADD', wet, -.109, 1.015, -1321, 1014)
    albedo = calc(t, 'MULTIPLY_ADD', delta, 1.68, level, -1010, 1039)
    shadow = calc(t, 'MAXIMUM', albedo, .41, x=-795, y=1039)
    color = rgb(t, 'MULTIPLY', src['Base Color'], shadow, weight, 800, 948)
    connect(t, end, 'Base Color', color)
    for j, (key, start, soak, curl, strength, broad) in enumerate((
            ('Roughness', .558, -.116, .035, -.31, .138),
            ('Specular IOR Level', .279, .11, -.05, .196, -.182))):
        y = 597-376*j
        base = calc(t, 'MULTIPLY_ADD', wet, soak, start, -1022, y)
        lift = calc(t, 'MULTIPLY_ADD', coils, curl, base, -792, y)
        texture = calc(t, 'MULTIPLY_ADD', delta, strength, lift, -518, y)
        spread = calc(t, 'MULTIPLY_ADD', src['Diffuse'], broad, texture, -295, y)
        change = calc(t, 'SUBTRACT', spread, src[key], x=-78, y=y)
        amount = calc(t, 'MULTIPLY_ADD', change, weight, src[key], 246, y)
        connect(t, end, key, amount)
    h = calc(t, 'MULTIPLY_ADD', fine, .54, ridge, -918, -277)
    relief = calc(t, 'MULTIPLY_ADD', src['Diffuse'], .0013, .0031, -847, -516)
    depth = calc(t, 'MULTIPLY_ADD', coils, .0014, relief, -651, -467)
    strength = calc(t, 'MULTIPLY', weight, .77, x=-445, y=-280)
    normal = bump(t, h, depth, strength, 124, -274)
    connect(t, end, 'Normal', normal)
    # A thin film on the high points of damp bundles catches the sun.
    patches = _ease(t, delta, -.045, .251, 164, -604)
    film = calc(t, 'MULTIPLY', patches, wet, x=403, y=-574)
    shine = calc(t, 'MULTIPLY', film, .144, x=625, y=-511)
    connect(t, end, 'Coat Weight', calc(t, 'MULTIPLY', weight, shine, x=923, y=-231))
    return t


def _shade(material, shader):
    copy = material.copy()
    copy.name = material.name+LABEL
    t = copy.node_tree
    bsdf = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    for n in t.nodes:
        if n.type in ('BSDF_PRINCIPLED', 'MIX_SHADER', 'BSDF_TRANSPARENT', 'OUTPUT_MATERIAL'):
            n.location.x += 414
    group = node(t, 'ShaderNodeGroup', bsdf.location.x-303, bsdf.location.y,
                 node_tree=shader, width=223)
    # The swept, overlapping cards on these two cuts face the west glass
    # almost squarely when a swimmer looks across the tank.
    connect(t, group, 'Diffuse', .85 if 'short01 / 1' in material.name else
            .32 if 'short01' in material.name else .15 if 'short04' in material.name else 0.)
    for key in ('Base Color', 'Roughness', 'Specular IOR Level'):
        inp = bsdf.inputs[key]
        value = inp.links[0].from_socket if inp.is_linked else inp.default_value
        connect(t, group, key, value)
        connect(t, bsdf, key, group.outputs[key])
    assert not bsdf.inputs['Normal'].is_linked
    connect(t, bsdf, 'Normal', group.outputs['Normal'])
    connect(t, bsdf, 'Coat Weight', group.outputs['Coat Weight'])
    connect(t, bsdf, 'Coat Roughness', .297)
    connect(t, bsdf, 'Coat IOR', 1.334)
    return copy


def _dress(o, tree, slots, params, lengths=False):
    mod = o.modifiers.new(MOD, 'NODES')
    mod.node_group = tree
    parameters = dict(params, Slot=float(np.mean(slots)), Width=.5*len(slots), Lengths=lengths)
    for key, v in parameters.items():
        socket = tree.interface.items_tree[key]
        mod[socket.identifier] = v
    index = next(j for j, m in enumerate(o.modifiers) if m.type == 'ARMATURE')
    o.modifiers.move(len(o.modifiers)-1, index)


def _counts():
    return tuple(map(len, (bpy.data.objects, bpy.data.actions, bpy.data.images, bpy.data.meshes)))


def apply(sc):
    people = list(_cast(sc))
    assert len(people) == len(ROLES)
    if all(a.modifiers.get(MOD) for _, a, _ in people):
        return verify(sc)
    assert all(MOD not in a.modifiers for _, a, _ in people)
    counts = _counts()
    groom = _modifier_tree()
    shader = _shader_tree()
    materials = {}
    for k, actor, trim in people:
        i, = _slots(actor)
        source = actor.material_slots[i]
        assert source.link == 'OBJECT'
        m = source.material
        if m not in materials:
            materials[m] = _shade(m, shader)
        coils = 'afro01' in m.name
        sign = 1 if k in (226, 228, 229, 235, 238, 557, 558, 560,
                           572, 573, 575, 578, 581, 584) else -1
        eye = np.mean([actor.parent.data.bones['Eye.'+s].head_local for s in 'LR'], 0)
        center = eye+np.array((0., .087, .008))
        lift = (.87 if k in POOL else 1.12 if 'short02' in m.name else 1.22)*(.916+.033*(k % 6))
        params = dict(Center=tuple(map(float, center)), Comb=0. if coils else float(sign), Coils=float(coils),
                      Lift=lift, Wet=float(k in POOL), Grain=(k*1.4187) % .97)
        body = dict(params, Hair=materials[m])
        if k in KNOTS:
            knot = np.unique(_triangles(actor, [10]))
            assert len(knot) == 220+8*160 and np.all(np.diff(knot) == 1)
            center_bun = _fit(actor, k)[knot[:220]].mean(0)
            body.update(Band=float(knot[220]), Knot=tuple(map(float, center_bun)))
        _dress(actor, groom, [i], body)
        if k in DETAIL:
            assert trim and trim.parent == actor.parent
            _lengths(actor, trim, k, center, sign, coils)
            _dress(trim, groom, _slots(trim, True), params, True)
    assert counts == _counts()
    return verify(sc)


def verify(sc):
    """Structural checks at any frame, without scrubbing the production shot."""
    people = list(_cast(sc))
    assert len(people) == len(ROLES)
    for label in (FORM, KNOT, MOD, SHADE):
        tree = bpy.data.node_groups[label]
        assert not tree.animation_data
        assert all(link.is_valid for link in tree.links)
    hairs = 0
    for k, actor, trim in people:
        i, = _slots(actor)
        slot = actor.material_slots[i]
        assert slot.link == 'OBJECT' and not slot.material.name.endswith(LABEL)
        mod = actor.modifiers[MOD]
        m = mod[mod.node_group.interface.items_tree['Hair'].identifier]
        assert m.name == slot.material.name+LABEL
        assert any(n.type == 'GROUP' and n.node_tree.name == SHADE for n in m.node_tree.nodes)
        for o in ((actor, trim) if k in DETAIL else (actor,)):
            mods = list(o.modifiers)
            arm = next(j for j, m in enumerate(mods) if m.type == 'ARMATURE')
            assert any(m.name == MOD and m.node_group.name == MOD for m in mods[:arm])
            assert mods[arm].object == actor.parent
        if trim:
            v = np.empty((len(trim.data.vertices), 3), 'f')
            trim.data.attributes[TRACES].data.foreach_get('vector', v.ravel())
            assert np.isfinite(v).all() and np.linalg.norm(v, axis=1).max() < .32
            ids = np.unique(_triangles(trim, _slots(trim, True)))
            assert len(ids) == 48*574+39*264+36*148
            v[ids] = 0.
            assert not v.any()
            hairs += 986
    rider = sc.objects.get('Bather   79')
    if rider:
        assert MOD not in rider.modifiers and TRACES not in rider.data.attributes
        assert not any(s.material and s.material.name.endswith(LABEL) for s in rider.material_slots)
    return dict(performers=len(people), locks=hairs)
