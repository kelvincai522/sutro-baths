"""Wet locks on the seated slide riders.

Only the existing hair fibres on each separate detail mesh are affected.
Their three-sided sections, tapered tips and head weights are retained. The
body meshes used for the spray measurements stay completely untouched.
Install after forelock.verify(sc). The installed nodes need no drivers,
art files or scripts at playback.
"""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

from finishes import calc, connect, node, vec


# Body, separate detail, shot envelope, bend envelope and water loading.
CAST = {
    79: ('Bather   79', 'Toboggan • hair and beads',
         (652., 677., 758., 771.), (700., 718., 725., 735.), (730., 736.)),
    83: ('Bather   83', 'Warm plunge • hair and beads',
         (1055., 1096., 1188., 1210.), (1101., 1127., 1135., 1144.), (1140., 1147.)),
    449: ('Brass toboggan 3  ·  449', 'Sea bathing • 449',
          (1183., 1225., 1375., 1393.), (1302., 1324., 1333., 1343.), (1338., 1344.)),
}
MOD = 'Wet locks • on the toboggan'
CROWN = 'Toboggan • crown'
DRAG = 'Toboggan • bend at speed'
SLICK = 'Toboggan • water loading'


def _unit(v):
    return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1.e-9)


def _ease(x, a, b):
    t = np.clip((x-a)/(b-a), 0., 1.)
    return t*t*(3.-2.*t)


def _triangles(o, slots):
    m = o.data
    assert len(m.loops) == 3*len(m.polygons)
    face = np.empty(len(m.polygons), np.int32)
    vi = np.empty(len(m.loops), np.int32)
    m.polygons.foreach_get('material_index', face)
    m.loops.foreach_get('vertex_index', vi)
    return vi.reshape(-1, 3)[np.isin(face, slots)]


def _layers(o, k):
    """Isolate the connected fibres in the original combing order."""
    m = o.data
    slots = [i for i, s in enumerate(o.material_slots) if s.material and
             ('wet strands' in s.material.name or ' · locks' in s.material.name)]
    assert len(slots) == 4
    tri = _triangles(o, slots)
    ends = np.arange(len(m.vertices))
    np.maximum.at(ends, tri.min(1), tri.max(1))
    last = np.flatnonzero(np.maximum.accumulate(ends) == np.arange(len(ends)))
    n = np.diff(np.r_[-1, last])
    # The two close grooms share four materials with the brows. Their
    # six-ring brow hairs and every separate bead must remain in place.
    expected = {36: 148, 39: 264, 48: 574} if k == 449 else {
        36: 186, 39: 76 if k == 79 else 99, 42: 980,
        51: 1890 if k == 79 else 1751, 57: 1057,
    }
    assert set(n) == set(expected) | ({1} if k == 449 else {1, 18})
    if k != 449:
        assert (n == 18).sum() == 232
    for size, total in expected.items():
        ix = last[n == size, None]+np.arange(1-size, 1)
        assert len(ix) == total
        yield size, ix


def _bundles(rng, k, n, count):
    """Correlate the height, spread and curl within each original bundle."""
    if n == 51:
        widths = [(96, 11), (77, 7), (59, 5)] if k == 79 else [(89, 11), (71, 7), (55, 5)]
    else:
        width = ({36: 4, 39: 6, 48: 7} if k == 449 else
                 {36: 3, 39: 1, 42: 5, 57: 7})[n]
        widths = [(count//width, width)]
    fields = np.concatenate([np.repeat(rng.uniform(-1., 1., (m, 4)), g, axis=0)
                            for m, g in widths])
    assert len(fields) == count
    return (fields+.17*rng.uniform(-1., 1., fields.shape)).T[:, :, None]


def _combing(k, n, points, eye, rng):
    # All distances are in metres, relative to the line between the eyes.
    # Positive y follows the head from the brow toward the nape.
    count = len(points)
    tubes = points.reshape(count, n//3, 3, 3)
    line = tubes.mean(2)
    radius = tubes-line[:, :, None, :]
    x, y, z = np.moveaxis(line-eye, -1, 0)
    normal = _unit((line-eye-(0., .085, .008))/(.080**2, .106**2, .112**2))
    u = np.linspace(0., 1., n//3)[None, :]
    arc = _ease(u, .008, .235)*_ease(u, 1., .75)
    root = 1.-_ease(u, 0., .15)
    height, spread, curl, lift = _bundles(rng, k, n, count)
    sign = 1. if k == 79 else -1.
    # The first and second riders have different partings. Keep the third
    # one's higher, shorter cut and turn it away from its bright side.
    along = sign*x+.20*(y-.035)+.005*np.sin(42.*y+27.*z)
    split = along+(.024 if k == 79 else .032 if k == 83 else .017)
    top = _ease(z, .009, .109)
    front = _ease(y, .15, .013)
    edge = _ease(abs(x), .039, .071)*_ease(z, .003, .045)
    roll = np.exp(-((along-.013)/.050)**2-((y-.028)/.081)**2)*top
    trough = np.exp(-(split/.0088)**2)*front
    phase = 299.*along+49.*y-37.*z+1.09*np.sin(30.*y+39.*z)
    crest = np.sin(phase)+.49*np.sin(1.81*phase-34.*y)
    # Leave a few loose tips on the brow, with damp fibres drawn into
    # asymmetric groups. These are a separate, very short layer.
    if n == 39 and k != 449:
        side = np.sin(184.*x[:, :1]+.7*sign)
        dx = (.0043*side-.0036*sign)*_ease(u, 0., .86)
        dz = (.003*side+.0017*curl)*_ease(u, .27, 1.)
        outward = (.0009+.0008*height)*arc-.0017*root
        breadth = 1.52+.64*spread+.51*arc
    else:
        # Several adjacent hairs rise together and catch a single broken
        # reflection. Fall back into the old haircut at both ends.
        h = .0007+.0038*top+.0066*roll+.0016*edge-.0058*trough
        h += (.0023*crest+.0019*height+.0008*lift)*(.35+.65*top)
        h *= .87
        if k == 83:
            # Break the hard strip of sun on the black hair into small
            # glints along the tips, keeping the lengths coherent.
            h += top*front*(.00191*np.sin(.69*phase+9.*u+2.7*curl)
                            +.00156*np.sin(206.*x+27.*y+3.6*height))
        elif k == 449:
            h = .73*h+.0017*top*np.sin(153.*x+47.*y+1.93*curl)
        h = np.maximum(h, -.00065)
        dx = sign*arc*(.0076*roll+.0036*np.tanh(split/.012)*top*front)
        dx += arc*(.0016*curl+.0011*np.sin(18.*u+51.*x))
        dz = arc*(.0012*curl+.0013*roll)*top
        # The longer front bundles sit high above the temples. Embed
        # their first two rings as the wet profile comes into view.
        depth = .0054 if n == 51 else .0028
        outward = arc*h-depth*root
        breadth = 1.73+.51*spread+.61*arc+.37*np.sin(phase)
        if k == 449:
            breadth *= 1.18
            dx *= .77
        elif n == 36:
            breadth *= .86
        if n in (48, 51):
            # Uneven, tapered emergence along the forehead and temples.
            hairline = _ease(y, .054, -.006)*(1.-_ease(u, .02, .254))
            breadth *= 1.-.59*hairline
            dz += (.0029+.0038*lift)*hairline*_ease(u, 0., .099)
    shape = normal*outward[..., None]
    shape[..., 0] += dx
    shape[..., 1] += arc*(-.0034*roll+.0018*edge+.0009*curl)
    shape[..., 2] += dz
    shift = shape[..., None, :]+radius*(breadth-1.)[..., None, None]
    # The short, wet lengths have very little independent travel through the bend.
    free = arc*(.12+.88*top)*(.64+.36*np.tanh(height+.27))
    drag = np.stack((.00093*sign*free, .0027*free, .0011*free*curl), axis=-1)
    # The broad sheet catches the high points first, pressing the full
    # haircut back onto the head. Keep the embedded roots in place.
    flat = -normal*(.58*arc*np.maximum(outward, 0.))[..., None]
    flat[..., 0] -= .28*arc*dx
    flat[..., 1] -= .0024*free
    flat[..., 2] -= .0027*free
    return (shift.reshape(points.shape),
            np.repeat(drag[:, :, None, :], 3, axis=2).reshape(points.shape),
            np.repeat(flat[:, :, None, :], 3, axis=2).reshape(points.shape))


def _fitted(k, o):
    m = o.data
    v = np.empty((len(m.vertices), 3), 'f')
    m.vertices.foreach_get('co', v.ravel())
    if k == 449:
        a = np.empty_like(v)
        m.attributes['Pattern 449'].data.foreach_get('vector', a.ravel())
        v += a
    return v


def _temples(k, body, eye, original, shape, drag, flat):
    """Bring the outer row of fibres down above and behind each ear."""
    slot, = [i for i, s in enumerate(body.material_slots)
             if s.material and s.material.name.startswith('Groom •')]
    used, local = np.unique(_triangles(body, [slot]).ravel(), return_inverse=True)
    surface = _fitted(k, body)[used]-eye
    hit = BVHTree.FromPolygons(surface, local.reshape(-1, 3), all_triangles=True).ray_cast
    rng = np.random.default_rng(36541+97*k)
    group = 6 if k == 449 else 5
    knots = original.shape[1]//3
    mean = original.reshape(-1, group, knots*3, 3).mean((1, 2))-eye
    u = np.linspace(0., 1., knots)[None, :]
    arc = np.sin(np.pi*u)
    order_x = np.argsort(mean[:, 0])
    if k == 449:
        courses = [(-1., order_x[:16]), (1., order_x[-9:]), (0., order_x[16:-9])]
    else:
        courses = [(-1., order_x[:61]), (1., order_x[-61:])]
    for sign, order in courses:
        if sign:
            order = order[np.argsort(mean[order, 2])]
            assert np.all(sign*mean[order, 0] > 0.)
        bundles = len(order)
        pick = (order[:, None]*group+np.arange(group)).ravel()
        count = len(pick)

        def tuft(a, b):
            return np.repeat(rng.uniform(a, b, (bundles, 1)), group, axis=0)

        g = (np.arange(count)[:, None]+.5)/count
        g += rng.normal(0., .008, (count, 1))
        y0 = .045+.007*np.sin(13.*g)+tuft(-.011, .009)
        y1 = .145+.019*g+tuft(-.015, .013)
        y = y0*(1.-u)+y1*u
        z0 = -.019+.096*g+.0031*np.sin(17.*g)
        z1 = -.041+.085*g+tuft(-.008, .007)
        z = z0*(1.-u)+z1*u+arc*(.037-.022*g+tuft(-.0027, .0027))
        z += .0016*np.sin(29.*g+9.*u)+.003*np.sin(7.2*g+4.*u)
        if not sign:
            # Reuse the centre sweep of the short cut to cover the nape.
            lat = (1.96*g-1.09)+arc*(.061*np.sin(18.*g+3.*u)+tuft(-.048, .036))
            t = tuft(-.47, -.12)*(1.-u)+tuft(1.93, 2.14)*u
            direction = _unit(np.stack((.072*np.sin(lat),
                                         .084*np.cos(lat)*np.sin(t),
                                         .106*np.cos(lat)*np.cos(t)), axis=-1))
            line = np.empty_like(direction)
            line[:] = (0., .083, .012)
        elif k == 449:
            # Carry the side locks of the shorter cut around the ear
            # until they meet the central row at the back.
            az = (-.47+tuft(-.073, .08))*(1.-u)+(1.67+tuft(-.12, .14))*u
            z += .005+.012*(1.-g)*np.sin(2.*np.pi*u)+.012*g
            direction = _unit(np.stack((sign*.071*np.cos(az),
                                         .087*np.sin(az), np.zeros_like(az)), axis=-1))
            line = np.stack((np.zeros_like(z), np.full_like(z, .083), z), axis=-1)
        else:
            direction = np.broadcast_to((sign, 0., 0.), y.shape+(3,))
            line = np.stack((np.zeros_like(y), y, z), axis=-1)
        starts = line+.16*direction
        lengths = [hit(p, -d, .15)[3] or 0.
                   for p, d in zip(starts.reshape(-1, 3), direction.reshape(-1, 3))]
        r = .16-np.asarray(lengths).reshape(y.shape)
        valid = r < .15
        for i in np.flatnonzero(~valid.all(1)):
            keep = np.flatnonzero(valid[i])
            r[i] = np.interp(np.arange(knots), keep, r[i, keep]) if len(keep) else .069
        r[:, 1:-1] = .22*r[:, :-2]+.56*r[:, 1:-1]+.22*r[:, 2:]
        line += r[..., None]*direction
        outward = _unit((line-(0., .085, .008))/(.080**2, .106**2, .112**2))
        h = -.0035+arc**.62*(.0064+tuft(-.0018, .0013))
        h += .00085*arc*np.sin(41.*g+6.1*u)+.0027*_ease(u, .76, 1.)
        if not sign:
            h += arc*.00173
        line += eye+outward*h[..., None]
        along = _unit(np.gradient(line, axis=1))
        across = _unit(np.cross(along, outward))
        up = _unit(np.cross(along, across))
        theta = np.arange(3)[:, None]*(2.*np.pi/3.)
        theta = theta+rng.uniform(-.55, .55, (count, 1, 1, 1))
        rings = across[..., None, :]*np.cos(theta)+.73*up[..., None, :]*np.sin(theta)
        radius = rng.uniform(.00029, .00064, (count, 1))*(1.-.94*_ease(u, .73, 1.))
        if k == 449:
            radius *= 1.70 if sign else 2.17
        v = line[..., None, :]+rings*radius[..., None, None]
        ok = valid[:, 0] & (valid.mean(1) >= .9)
        shape[pick[ok]] = v[ok].reshape(-1, 3*knots, 3)-original[pick[ok]]
        drag[pick[ok]] = 0.
        flat[pick[ok]] = 0.


def _fields(k, o, body):
    m = o.data
    assert m.users == 1 and all(key not in m.attributes for key in (CROWN, DRAG, SLICK))
    v = _fitted(k, o)
    eye = np.mean([o.parent.data.bones['Eye.'+s].head_local for s in 'LR'], axis=0)
    shape = np.zeros_like(v)
    drag = np.zeros_like(v)
    flat = np.zeros_like(v)
    rng = np.random.default_rng(1900+173*k)
    for n, ix in _layers(o, k):
        rest, speed, slick = _combing(k, n, v[ix], eye, rng)
        if n == (39 if k == 449 else 42):
            _temples(k, body, eye, v[ix], rest, speed, slick)
        shape[ix], drag[ix] = rest, speed
        flat[ix] = slick
    for key, data in ((CROWN, shape), (DRAG, drag), (SLICK, flat)):
        assert np.isfinite(data).all()
        attr = m.attributes.new(name=key, type='FLOAT_VECTOR', domain='POINT')
        attr.data.foreach_set('vector', data.ravel())
    m.update()


def _ramps(k):
    shot, bend, wet = CAST[k][2:]
    return {
        'Enter the shot': shot[:2],
        'Leave the shot': (shot[3], shot[2]),
        'At speed': bend[:2],
        'Leave the bend': (bend[3], bend[2]),
        'Water on the crown': wet,
    }


def _tree(k):
    t = bpy.data.node_groups.new(MOD+' '+str(k), 'GeometryNodeTree')
    t.is_modifier = True
    for io in ('INPUT', 'OUTPUT'):
        t.interface.new_socket(name='Geometry', in_out=io, socket_type='NodeSocketGeometry')
    src = node(t, 'NodeGroupInput', -1111, 704).outputs[0]
    frame = node(t, 'GeometryNodeInputSceneTime', -1364, 300).outputs['Frame']

    # Scene Time includes subframes. Fit the two slopes in each pair
    # independently so the locks can settle before the shot fades out.
    ramps = []
    for (name, bounds), y in zip(_ramps(k).items(), (531, 229, -127, -429, -769)):
        ramp = node(t, 'ShaderNodeMapRange', -1054, y, name=name, label=name,
                    interpolation_type='SMOOTHSTEP', clamp=True)
        for i, value in enumerate((frame, *bounds, 0., 1.)):
            connect(t, ramp, i, value)
        ramps.append(ramp.outputs[0])

    def field(name, y):
        n = node(t, 'GeometryNodeInputNamedAttribute', -555, y, data_type='FLOAT_VECTOR')
        connect(t, n, 'Name', name)
        return n.outputs['Attribute']

    weight = calc(t, 'MULTIPLY', ramps[0], ramps[1], x=-766, y=387)
    bend = calc(t, 'MULTIPLY', ramps[2], ramps[3], x=-766, y=-271)
    gust = vec(t, 'SCALE', field(DRAG, -423), bend, -301, -320)
    impact = vec(t, 'SCALE', field(SLICK, -894), ramps[4], -301, -702)
    dynamic = vec(t, 'ADD', gust, impact, -81, -412)
    rest = vec(t, 'ADD', field(CROWN, 129), dynamic, -86, -32)
    change = vec(t, 'SCALE', rest, weight, 130, 94)
    move = node(t, 'GeometryNodeSetPosition', 398, 241)
    connect(t, move, 'Geometry', src)
    connect(t, move, 'Offset', change)
    on = calc(t, 'GREATER_THAN', weight, 0., x=429, y=695)
    switch = node(t, 'GeometryNodeSwitch', 679, 562, input_type='GEOMETRY')
    for i, value in enumerate((on, src, move.outputs[0])):
        connect(t, switch, i, value)
    connect(t, node(t, 'NodeGroupOutput', 930, 542), 'Geometry', switch.outputs[0])
    return t


def _counts():
    return tuple(map(len, (bpy.data.objects, bpy.data.meshes, bpy.data.actions,
                           bpy.data.materials, bpy.data.images)))


def apply(sc):
    """Install the three combs on the fitted details, before skinning."""
    before = _counts()
    for k, (owner, name, *_) in CAST.items():
        body, trim = sc.objects[owner], sc.objects[name]
        assert body.parent == trim.parent
        if MOD in trim.modifiers:
            continue
        _fields(k, trim, body)
        mods = trim.modifiers
        index = next(i for i, m in enumerate(mods) if m.type == 'ARMATURE')
        mod = mods.new(MOD, 'NODES')
        mod.node_group = _tree(k)
        mods.move(len(mods)-1, index)
    assert before == _counts()
    return verify(sc)


def verify(sc):
    """Check the bindings, shot timing and affected vertices without scrubbing."""
    summary = {}
    for k, (owner, name, *_) in CAST.items():
        body, trim = sc.objects[owner], sc.objects[name]
        assert body.parent == trim.parent and trim.data.users == 1
        assert MOD not in body.modifiers
        assert all(key not in body.data.attributes for key in (CROWN, DRAG, SLICK))
        mods = trim.modifiers
        arm = next(i for i, m in enumerate(mods) if m.type == 'ARMATURE')
        assert mods[arm].object == body.parent and 0 <= mods.find(MOD) < arm
        assert mods[MOD].show_render
        tree = mods[MOD].node_group
        assert not tree.animation_data and all(link.is_valid for link in tree.links)
        for label, times in _ramps(k).items():
            ramp = tree.nodes[label]
            assert ramp.interpolation_type == 'SMOOTHSTEP' and ramp.clamp
            assert tuple(ramp.inputs[i].default_value for i in (1, 2)) == times
        locks = np.zeros(len(trim.data.vertices), bool)
        sides = np.zeros_like(locks)
        total = 0
        for n, ix in _layers(trim, k):
            locks[ix] = True
            if n == (39 if k == 449 else 42):
                sides[ix] = True
            total += len(ix)
        data = np.empty((len(locks), 3), 'f')
        for key, limit in ((CROWN, .159), (DRAG, .004), (SLICK, .015)):
            attr = trim.data.attributes[key]
            assert attr.domain == 'POINT' and attr.data_type == 'FLOAT_VECTOR'
            attr.data.foreach_get('vector', data.ravel())
            assert np.isfinite(data).all() and not data[~locks].any()
            length = np.linalg.norm(data, axis=1)
            assert 0. < length.max() < limit, (k, key, length.max())
            if key == CROWN:
                assert length[~sides].max() < .034
        summary[k] = total
    return summary
