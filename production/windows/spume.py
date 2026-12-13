"""Break up the breaking crests and the return flow at the foot of the wall.

Call apply(scene) on SHINGLE after the original water pipeline.
The packed fields drive the base waves, impacts and spray trajectories.
The added foam uses native Blender nodes, including at shutter subframes.
No handlers, external maps or scripts are needed after saving the scene.
"""
import bpy
import numpy as np


SEA = 'Pacific • from sea cave to horizon'
STRAND = 'The last wave • pocket strand'
SOUTH = 'Water coming through the stones'
CLOUD = 'Spindrift • white water overtopping the sill'
JET = 'Short sprays • at Flag Rock'
SHEET = 'Backwash • water draining off the revetment'
PACKETS = 'Spindrift • fragments in flight'
FILM = 'Breaking foam • wind and undertow'
RILLS = 'Wash • ribbons draining between stones'
DELTA = 'One frame of flight'
SIGNED = 'Volume radius'
CURL = 'Windward froth • over the broken crests'
CELL = 'Source water cell'
MARGIN = 'Fringe of the shoal'
ACTIVE = 'White crest'
ADVECT = 'Foam drift'
TAG = 'Breaking foam'
REVISION = 1


def _node(t, kind, x, y, **settings):
    n = t.nodes.new(kind)
    n.location = (x, y)
    for k, value in settings.items():
        setattr(n, k, value)
    return n


def _feed(t, dest, socket, value):
    port = socket if isinstance(socket, bpy.types.NodeSocket) else dest.inputs[socket]
    if isinstance(value, bpy.types.NodeSocket):
        t.links.new(value, port)
    else:
        port.default_value = value


def _source(socket):
    assert len(socket.links) == 1, (socket.node.name, socket.name)
    return socket.links[0].from_socket


def _one(t, kind, condition=lambda n: True):
    found = [n for n in t.nodes if n.bl_idname == kind and condition(n)]
    assert len(found) == 1, (t.name, kind, len(found))
    return found[0]


def _math(t, op, a, b, x, y, c=None):
    n = _node(t, 'ShaderNodeMath', x, y, operation=op)
    for i, k in enumerate((a, b, c)):
        if k is not None:
            _feed(t, n, i, k)
    return n.outputs[0]


def _mul(t, a, b, x, y):
    return _math(t, 'MULTIPLY', a, b, x, y)


def _mad(t, a, b, c, x, y):
    return _math(t, 'MULTIPLY_ADD', a, b, x, y, c)


def _mix(t, a, b, f, x, y):
    delta = _math(t, 'SUBTRACT', b, a, x-208, y-180)
    return _mad(t, delta, f, a, x, y)


def _vec(t, op, a, b, x, y):
    n = _node(t, 'ShaderNodeVectorMath', x, y, operation=op)
    _feed(t, n, 0, a)
    if b is not None:
        _feed(t, n, 3 if op == 'SCALE' else 1, b)
    return n.outputs[1 if op == 'LENGTH' else 0]


def _smooth(t, value, lo, hi, a, b, x, y):
    n = _node(t, 'ShaderNodeMapRange', x, y, interpolation_type='SMOOTHSTEP')
    for i, k in enumerate((value, lo, hi, a, b)):
        _feed(t, n, i, k)
    return n.outputs[0]


def _group(name, ins, outs, geometry=False):
    assert name not in bpy.data.node_groups, name
    t = bpy.data.node_groups.new(name, 'GeometryNodeTree' if geometry else 'ShaderNodeTree')
    kind = 'NodeSocketGeometry' if geometry else 'NodeSocketFloat'
    for direction, fields in (('INPUT', ins), ('OUTPUT', outs)):
        for label in fields:
            t.interface.new_socket(name=label, in_out=direction, socket_type=kind)
    return t


def _random(t, idx, seed, x, y, vector=False):
    random = _node(t, 'FunctionNodeRandomValue', x, y,
                   data_type='FLOAT_VECTOR' if vector else 'FLOAT')
    if vector:
        _feed(t, random, 0, (-1., -1., -1.))
        _feed(t, random, 1, (1., 1., 1.))
    _feed(t, random, 'ID', idx)
    _feed(t, random, 'Seed', seed)
    return random.outputs[0 if vector else 1]


def _transfer(t):
    # Each positive radius describes a multi-drop packet and each negative
    # radius a more diffuse aerosol. Keep *exactly* two point slots for every
    # source slot, including its empty frames. This gives Cycles matching
    # positions and radii at both ends of the shutter when a packet expires.
    start = _node(t, 'NodeGroupInput', -4250, 2236)
    pair = _node(t, 'GeometryNodeDuplicateElements', -3930, 2254, domain='POINT')
    _feed(t, pair, 'Geometry', start.outputs[0])
    _feed(t, pair, 'Amount', 2)
    small = pair.outputs['Duplicate Index']
    idx = _node(t, 'GeometryNodeInputIndex', -4232, 1420).outputs[0]
    signed = _node(t, 'GeometryNodeInputNamedAttribute', -3963, 1677, data_type='FLOAT')
    _feed(t, signed, 'Name', SIGNED)
    mist = _math(t, 'LESS_THAN', signed.outputs['Attribute'], 0., -3549, 1748)
    width = _node(t, 'GeometryNodeInputRadius', -3918, 986).outputs['Radius']
    # Retain the small end of the spectrum. Compress the occasional 8 cm
    # spheres into an irregular pair of visible cores with distinct sizes.
    rnd = _random(t, idx, 4871, -3831, 1384)
    cap = _mad(t, rnd, .0066, .0102, -3594, 1282)
    q = _math(t, 'DIVIDE', width, cap, -3333, 1119)
    norm = _mad(t, q, q, 1., -3082, 1113)
    shrink = _math(t, 'INVERSE_SQRT', norm, None, -2861, 1169)
    variation = _random(t, idx, 151, -3303, 610)
    large = _mad(t, variation, .238, .897, -2885, 820)
    edge = _smooth(t, width, .0016, .0099, .16, 1., -3015, 334)
    seed = _mad(t, variation, .469, .473, -2853, 559)
    little = _mul(t, edge, seed, -2594, 393)
    gain = _mix(t, large, little, small, -2326, 781)
    core = _mul(t, shrink, gain, -1981, 1064)
    broad = _mad(t, variation, .181, .901, -2527, 1770)
    soft = _mad(t, variation, .319, .367, -2516, 1483)
    veil = _mix(t, broad, soft, small, -2073, 1696)
    amount = _mix(t, core, veil, mist, -1482, 1534)
    size = _mul(t, amount, width, -887, 1442)
    size.node.label = 'Fragment radius in metres'

    # A fine fragment lags behind its packet. Resolve the direction along
    # the two positions already bracketing the shutter. Scale the distance
    # by the packet width so a new point appears right at its birth site.
    tangent = _node(t, 'GeometryNodeInputNamedAttribute', -3811, -243,
                    data_type='FLOAT_VECTOR')
    _feed(t, tangent, 'Name', DELTA)
    flight = tangent.outputs['Attribute']
    length = _vec(t, 'LENGTH', flight, None, -3546, -501)
    # Near the top of a vertical throw its velocity can cross zero.
    safe = _math(t, 'MAXIMUM', length, .127, -3303, -537)
    cross = _random(t, idx, 8167, -3381, -1088, True)
    phase = _random(t, idx, 1403, -3535, -42)
    drag = _mad(t, phase, -1.839, .383, -3211, -137)
    scale = _math(t, 'DIVIDE', drag, safe, -2904, -304)
    along = _vec(t, 'SCALE', flight, scale, -2636, -166)
    irregular = _vec(t, 'SCALE', cross, 1.586, -2898, -880)
    scatter = _vec(t, 'ADD', along, irregular, -2373, -268)
    spread = _mad(t, mist, -.479, 1.131, -2127, 29)
    arm = _mul(t, width, spread, -1837, -23)
    drift = _vec(t, 'SCALE', scatter, arm, -1546, -281)
    move = _node(t, 'GeometryNodeSetPosition', -1133, 2262)
    _feed(t, move, 'Geometry', pair.outputs['Geometry'])
    _feed(t, move, 'Selection', small)
    _feed(t, move, 'Offset', drift)
    radius = _node(t, 'GeometryNodeSetPointRadius', -568, 2223)
    _feed(t, radius, 'Points', move.outputs[0])
    _feed(t, radius, 'Radius', size)
    clean = _node(t, 'GeometryNodeRemoveAttribute', -291, 2214)
    _feed(t, clean, 'Geometry', radius.outputs[0])
    _feed(t, clean, 'Name', DELTA)
    _feed(t, _node(t, 'NodeGroupOutput', -19, 2240), 0, clean.outputs[0])


def _spray(obj, group):
    # The existing transport group computes p(t) = p0 + u*(p1-p0). Reuse
    # that displacement and the impact gate without another image lookup.
    samples = obj.modifiers[0].node_group
    place = _one(samples, 'GeometryNodeSetPosition')
    end = _one(samples, 'NodeGroupOutput')
    add = _source(place.inputs['Position']).node
    weight = _source(add.inputs[1]).node
    delta = _source(weight.inputs[0])
    assert (add.operation, weight.operation, delta.node.operation) == ('ADD', 'SCALE', 'SUBTRACT')
    holder = _node(samples, 'GeometryNodeStoreNamedAttribute', 1301, 1196,
                   data_type='FLOAT_VECTOR', domain='POINT')
    _feed(samples, holder, 'Geometry', _source(end.inputs[0]))
    # For a falling parcel, move the tangent from the middle of the
    # sample interval to the actual shutter phase. This compensates for
    # gravity and the average drag of the two particle families.
    sign = _source(_source(end.inputs[0]).node.inputs['Value'])
    kind = _math(samples, 'LESS_THAN', sign, 0., -83, -211)
    drag = _mad(samples, kind, (1.957-.376)/24., .376/24., 127, -269)
    wind = _vec(samples, 'SUBTRACT', (1.768/24.,-.687/24.,.0), delta, -181, -592)
    air = _vec(samples, 'SCALE', wind, drag, 339, -336)
    force = _vec(samples, 'ADD', air, (.0,.0,-9.80665/576.), 548, -287)
    dt = _math(samples, 'SUBTRACT', _source(weight.inputs[3]), .5, 532, 71)
    adjust = _vec(samples, 'SCALE', force, dt, 765, -94)
    flight = _vec(samples, 'ADD', delta, adjust, 988, 197)
    _feed(samples, holder, 'Value', flight)
    _feed(samples, holder, 'Name', DELTA)
    _feed(samples, end, 0, holder.outputs[0])

    t = obj.modifiers[1].node_group
    assign = _one(t, 'GeometryNodeSetMaterial')
    moved = _node(t, 'GeometryNodeGroup', -417, 700, node_tree=group)
    moved.width = 217
    _feed(t, moved, 0, _source(assign.inputs[0]))
    _feed(t, assign, 0, moved.outputs[0])
    assign.location.x = -119
    _one(t, 'NodeGroupOutput').location.x = 196

    # The air that was in the large bright globs remains as a low-density
    # halo. Vary the light path of individual beads at a fixed slot ID.
    t = obj.data.materials[0].node_tree
    mix = _one(t, 'ShaderNodeMixShader')
    signed = _one(t, 'ShaderNodeAttribute', lambda n: n.attribute_name == SIGNED)
    mist = _math(t, 'LESS_THAN', signed.outputs['Fac'], 0., -1397, 1242)
    gain = _mad(t, mist, .193, 1.035, -1127, 1302)
    idx = _node(t, 'ShaderNodePointInfo', -823, 1053)
    vary = _mad(t, idx.outputs['Random'], .346, .827, -599, 1132)
    relative = _mul(t, gain, vary, -328, 1183)
    amount = _mul(t, _source(mix.inputs[0]), relative, -312, 602)
    amount.node.label = 'Scattering at each fragment'
    _feed(t, mix, 0, amount)


def _lacing():
    # Reuse the advected fields, including the two scales of coherent motion
    # in the stored Spume map. An untracked overlay would slide over the
    # water when a breaker reverses direction at the rocks.
    t = _group(FILM, ['Foam', 'Whiteness', 'Fresh air', 'Shallows', 'Trail',
                      'Eddies', 'Swirls', 'Channels', 'Threads', 'Pores'],
               ['Foam', 'Whiteness'])
    inp = _node(t, 'NodeGroupInput', -3414, 1536).outputs
    # Low values of this composite field open up first as the film drains.
    # Wider spaces survive in the lee of a rock than under a rising crest.
    large = _mad(t, inp['Eddies'], .481, -1.497, -3168, 932)
    coarse = _mad(t, inp['Swirls'], .496, large, -2957, 978)
    holes = _mad(t, inp['Channels'], 1.14, coarse, -2721, 930)
    threads = _mad(t, inp['Threads'], .499, holes, -2517, 924)
    q = _mad(t, inp['Pores'], .378, threads, -2314, 915)
    q.node.label = 'Draining film'
    broken = _smooth(t, q, -.013, -.204, .0, .772, -2011, 1003)
    ebb = _smooth(t, inp['Fresh air'], .076, .744, 1., .479, -2782, 1832)
    near = _mad(t, inp['Shallows'], .372, .799, -2511, 1541)
    weight = _mul(t, near, ebb, -2248, 1791)
    open_water = _mad(t, weight, -1., .0, -1951, 1627)
    remaining = _mad(t, broken, open_water, 1., -1672, 1521)
    base = _mul(t, inp['Foam'], remaining, -1405, 1578)
    # Carry narrow, pale threads out between the withdrawing patches.
    # A submerged trace cannot form a white cap on its own.
    drag = _smooth(t, inp['Trail'], .028, .271, .0, .336, -2461, 336)
    chord = _mad(t, inp['Threads'], .537, inp['Channels'], -2129, -241)
    ribbon = _smooth(t, chord, .763, .924, 0., 1., -1861, 14)
    recent = _mul(t, drag, ebb, -1724, 415)
    film = _smooth(t, inp['Foam'], .032, .193, .0, 1., -1451, 3)
    torn = _mul(t, recent, ribbon, -1351, 415)
    tail = _mul(t, torn, film, -1089, 421)
    coverage = _mix(t, base, 1., tail, -722, 1392)
    # Small folds turn to the light at the borders of the little channels.
    lift = _mad(t, q, .539, .033, -1119, 942)
    brightness = _math(t, 'ADD', inp['Whiteness'], lift, -751, 862)
    brightness.node.use_clamp = True
    end = _node(t, 'NodeGroupOutput', -367, 1351)
    _feed(t, end, 'Foam', coverage)
    _feed(t, end, 'Whiteness', brightness)
    return t


def _noise(t, scale):
    return _one(t, 'ShaderNodeTexNoise',
                lambda n: abs(n.inputs['Scale'].default_value-scale) < .0001).outputs['Fac']


def _surface(material, group):
    t = material.node_tree
    main = _one(t, 'ShaderNodeBsdfPrincipled')
    light = _source(main.inputs['Base Color']).node
    color = _source(light.inputs[1]).node
    shade = _source(color.inputs[2]).node
    assert all(n.bl_idname == 'ShaderNodeMixRGB' for n in (light, color, shade))
    density = _source(color.inputs[0])
    whiteness = _source(shade.inputs[0])
    uses = [link.to_socket for link in density.links]
    assert len(uses) >= 4
    field = _one(t, 'ShaderNodeAttribute', lambda n: n.attribute_name == 'White water')
    levels = _one(t, 'ShaderNodeSeparateXYZ', lambda n:
                  any(k.from_node == field for k in n.inputs[0].links))
    packet = _one(t, 'ShaderNodeTexImage', lambda n: n.label == 'Spume')
    sample = _one(t, 'ShaderNodeSeparateXYZ', lambda n:
                  any(k.from_node == packet for k in n.inputs[0].links))
    trace = next(l.to_node for l in sample.outputs[0].links
                 if l.to_node.bl_idname == 'ShaderNodeMath' and l.to_node.operation == 'MULTIPLY')
    layer = _node(t, 'ShaderNodeGroup', 1459, 2378, node_tree=group)
    layer.width = 223
    values = (density, whiteness, levels.outputs[1], levels.outputs[2],
              trace.outputs[0], *(_noise(t, k) for k in (.541, 1.737, 2.432, 7.515, 6.914)))
    for i, value in enumerate(values):
        _feed(t, layer, i, value)
    # The very same holes control pigment, refraction, roughness, small
    # ripples and their shadows. Avoid painting dark marks onto dry foam.
    for link in uses:
        _feed(t, link.node, link, layer.outputs['Foam'])
    _feed(t, shade, 0, layer.outputs['Whiteness'])


def _falling(material):
    # Keep the relationship between the measured impact, the standing jet
    # and the wet tail. Only the thinner part catches on small asperities.
    t = _group(RILLS, ['Cover', 'Mass', 'Rising', 'Jets', 'Fine jets',
                       'Runoff', 'Droplets', 'Wind eddies', 'Bends'], ['Cover'])
    inp = _node(t, 'NodeGroupInput', -2739, 1259).outputs
    spread = _mix(t, inp['Runoff'], inp['Jets'], inp['Rising'], -2010, 641)
    flecks = _mix(t, inp['Droplets'], inp['Fine jets'], inp['Rising'], -2010, 94)
    breakup = _mad(t, flecks, .463, spread, -1745, 523)
    pools = _mix(t, inp['Bends'], inp['Wind eddies'], inp['Rising'], -2007, -456)
    ground = _mad(t, pools, .868, breakup, -1442, 281)
    channels = _smooth(t, ground, 1.257, 1.017, .0, 1., -1211, 564)
    thin = _smooth(t, inp['Mass'], .221, .941, .938, .683, -2074, 1421)
    pull = _mad(t, inp['Rising'], .183, -1., -1946, 1076)
    amount = _mul(t, thin, pull, -1611, 1377)
    surviving = _mad(t, channels, amount, 1., -961, 1042)
    broken = _mul(t, inp['Cover'], surviving, -693, 1025)
    light = _smooth(t, ground, 1.023, 1.394, .731, 1.083, -819, 531)
    opacity = _mul(t, broken, light, -414, 1022)
    opacity.node.use_clamp = True
    _feed(t, _node(t, 'NodeGroupOutput', -112, 1068), 0, opacity)
    tree = material.node_tree
    shader = _one(tree, 'ShaderNodeMixShader')
    previous = _source(shader.inputs[0])
    assert previous.node.node_tree.name == 'Runoff between the blocks'
    source = previous.node.inputs
    # Bend the falling filaments with the existing downhill flow rather
    # than drawing a set of parallel tracks over each rounded stone.
    def eddies(scale, freq, amount, x, y):
        streak = _noise(tree, scale).node
        stretch = _source(streak.inputs['Vector'])
        current = _source(stretch.node.inputs[0])
        swirl = _node(tree, 'ShaderNodeTexNoise', x, y, noise_dimensions='3D')
        _feed(tree, swirl, 'Vector', current)
        _feed(tree, swirl, 'Scale', freq)
        _feed(tree, swirl, 'Detail', 2.63)
        _feed(tree, swirl, 'Roughness', .593)
        axis = _vec(tree, 'SUBTRACT', swirl.outputs['Color'], (.5,.5,.5), x+252, y+37)
        skew = _vec(tree, 'MULTIPLY', axis, amount, x+493, y+65)
        turned = _vec(tree, 'ADD', stretch, skew, x+764, y+152)
        _feed(tree, streak, 'Vector', turned)
        return swirl.outputs['Fac']

    blows = eddies(5.621, 1.778, (.367, .797, .581), -4397, 2346)
    curls = eddies(5.133, 1.037, (.561, 1.919, .527), -4354, -1359)
    block = _node(tree, 'ShaderNodeGroup', -392, 1796, node_tree=t)
    block.width = 219
    data = (previous, _source(source['Water']), _source(source['Rising']),
            *(_noise(tree, k) for k in (5.621, 16.13, 5.133, 21.29)), blows, curls)
    for i, port in enumerate(data):
        _feed(tree, block, i, port)
    _feed(tree, shader, 0, block.outputs[0])


def _shallow_grid(sc):
    # A compact patch of the two near-camera surf zones. Every vertex is
    # paired with a single original solver vertex. The feather is fixed in
    # metres, and contains no moving or camera-space coverage information.
    data = sc.objects[SEA].data
    xyz = np.empty((len(data.vertices), 3), 'f')
    data.vertices.foreach_get('co', xyz.ravel())
    width = int(np.argmax(xyz[:, 1] > xyz[0, 1]))
    assert width == 752 and len(xyz) % width == 0
    xy = xyz.reshape(-1, width, 3)
    assert np.all(xy[:,:,0] == xy[0,:,0]) and np.all(xy[:,:,1] == xy[:,0:1,1])
    # Restrict working arrays to a coastal rectangle. The complete grid
    # reaches many miles beyond even the farthest visible breaking water.
    left, right = np.searchsorted(xy[0,:,0], (-89., -11.))
    low, high = np.searchsorted(xy[:,0,1], (-14., 53.))
    x = xy[0:1,left:right,0]
    y = xy[low:high,0:1,1]

    def ease(a, low, high):
        q = np.clip((a-low)/(high-low), 0., 1.)
        return q*q*(3.-2.*q)

    # Between the first projections of the rubble wall and the north turn.
    toe = -22. - 4.*ease(y, 9., 23.)
    coast = (ease(x, toe, toe + 1.84) * ease(x, -12., -13.96) *
             ease(y, -13., -11.) * ease(y, 52., 43.))
    # A low shelf exposed to incoming swell west of the tramway.
    cross = x + 55.31 - .763*(y-30.)
    r = (cross/13.9)**2 + ((y-29.)/22.8)**2
    mask = np.maximum(coast, ease(r, 1., .564))
    wet = mask > 0.
    j, i = np.nonzero(wet[:-1,:-1] | wet[1:,:-1] | wet[1:,1:] | wet[:-1,1:])
    # Do not bridge the openings occupied by the two pocket-beach sheets.
    excluded = np.empty(len(data.polygons), bool)
    data.attributes['Original facet inside the patch'].data.foreach_get('value', excluded)
    assert not np.any(excluded[(j+low)*(width-1)+i+left])
    stride = mask.shape[1]
    corners = (j*stride+i)[:,None] + np.array((0,1,stride+1,stride), 'i')
    used = np.zeros(mask.size, bool)
    used[corners] = True
    remap = np.cumsum(used, dtype='i') - 1
    faces = remap[corners]
    row, col = np.nonzero(used.reshape(mask.shape))
    ids = ((row+low)*width + col+left).astype('i')
    assert 25000 < len(ids) < 55000
    mesh = bpy.data.meshes.new(CURL)
    mesh.vertices.add(len(ids))
    mesh.vertices.foreach_set('co', xyz[ids].ravel())
    mesh.loops.add(4*len(faces))
    mesh.loops.foreach_set('vertex_index', faces.ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set('loop_start', np.arange(len(faces), dtype='i')*4)
    mesh.polygons.foreach_set('use_smooth', np.ones(len(faces), bool))
    mesh.attributes.new(CELL, 'INT', 'POINT').data.foreach_set('value', ids)
    mesh.attributes.new(MARGIN, 'FLOAT', 'POINT').data.foreach_set('value', mask[row,col])
    mesh.update()
    return mesh


def _moving_edge(sc):
    t = _group(CURL, ['Bore'], ['Froth'], geometry=True)
    inp = _node(t, 'NodeGroupInput', -5791, 2046)
    ocean = _node(t, 'GeometryNodeObjectInfo', -6227, 1606, transform_space='RELATIVE')
    _feed(t, ocean, 'Object', sc.objects[SEA])
    number = _node(t, 'GeometryNodeInputNamedAttribute', -6206, 785, data_type='INT')
    _feed(t, number, 'Name', CELL)
    position = _node(t, 'GeometryNodeInputPosition', -6152, 1051).outputs[0]
    foam = _node(t, 'GeometryNodeInputNamedAttribute', -6193, 486, data_type='FLOAT_VECTOR')
    _feed(t, foam, 'Name', 'White water')

    def sample(value, y):
        m = _node(t, 'GeometryNodeSampleIndex', -5696, y,
                  domain='POINT', data_type='FLOAT_VECTOR', clamp=False)
        _feed(t, m, 'Geometry', ocean.outputs['Geometry'])
        _feed(t, m, 'Index', number.outputs['Attribute'])
        _feed(t, m, 'Value', value)
        return m.outputs['Value']

    anchor = _node(t, 'GeometryNodeSetPosition', -5304, 2073)
    _feed(t, anchor, 'Geometry', inp.outputs[0])
    _feed(t, anchor, 'Position', sample(position, 1601))
    measured = _node(t, 'ShaderNodeSeparateXYZ', -5345, 942)
    _feed(t, measured, 0, sample(foam.outputs['Attribute'], 876))
    # Low, active white crests or water backing up against the stones.
    film = _smooth(t, measured.outputs[0], .393, .824, 0., 1., -5033, 1339)
    live = _smooth(t, measured.outputs[1], .076, .528, 0., 1., -5026, 915)
    touch = _smooth(t, measured.outputs[2], .69, .984, 0., .779, -5017, 517)
    washed = _math(t, 'MAXIMUM', live, touch, -4781, 879)
    density = _mul(t, film, washed, -4519, 1237)
    margin = _node(t, 'GeometryNodeInputNamedAttribute', -4728, 1622, data_type='FLOAT')
    _feed(t, margin, 'Name', MARGIN)
    local = _mul(t, density, margin.outputs['Attribute'], -4231, 1318)
    a = _node(t, 'GeometryNodeStoreNamedAttribute', -3926, 2035,
              data_type='FLOAT', domain='POINT')
    _feed(t, a, 'Geometry', anchor.outputs[0])
    _feed(t, a, 'Name', ACTIVE)
    _feed(t, a, 'Value', local)
    sub = _node(t, 'GeometryNodeSubdivideMesh', -3599, 2047)
    _feed(t, sub, 'Mesh', a.outputs[0])
    _feed(t, sub, 'Level', 1)

    # Carry the short crests downwind. Their boundaries stay entrained
    # in the measured front as it accelerates, thins and recedes.
    energy = _node(t, 'GeometryNodeInputNamedAttribute', -2417, 1624, data_type='FLOAT')
    _feed(t, energy, 'Name', ACTIVE)
    second = _node(t, 'GeometryNodeInputSceneTime', -3901, 886).outputs['Seconds']
    velocity = _vec(t, 'SCALE', (.763, -.176, .0), second, -3653, 949)
    pos = _node(t, 'GeometryNodeInputPosition', -3625, 1193).outputs[0]
    carry = _vec(t, 'SUBTRACT', pos, velocity, -3385, 1163)
    carrier = _vec(t, 'MULTIPLY', carry, (.83, 1.23, .634), -3145, 1172)
    wave = _node(t, 'ShaderNodeTexNoise', -2830, 1138, noise_dimensions='3D')
    for k, value in (('Vector', carrier), ('Scale', 2.85), ('Detail', 1.72), ('Roughness', .61)):
        _feed(t, wave, k, value)
    irregular = _smooth(t, wave.outputs['Fac'], .319, .678, .028, .174, -2472, 933)
    # Start below the film so the edge fails by degrees between impacts.
    lift = _mad(t, energy.outputs['Attribute'], irregular, -.047, -2129, 1312)
    waviness = _vec(t, 'SUBTRACT', wave.outputs['Color'], (.5,.5,.5), -2298, 531)
    bend = _vec(t, 'MULTIPLY', waviness, (.156,.091,.0), -2031, 549)
    crown = _vec(t, 'SCALE', (0.,0.,1.), lift, -1815, 1332)
    offset = _vec(t, 'ADD', crown, bend, -1541, 1348)
    drift = _node(t, 'GeometryNodeStoreNamedAttribute', -1927, 2022,
                  data_type='FLOAT_VECTOR', domain='POINT')
    _feed(t, drift, 'Geometry', sub.outputs[0])
    _feed(t, drift, 'Name', ADVECT)
    _feed(t, drift, 'Value', carry)
    move = _node(t, 'GeometryNodeSetPosition', -1144, 2042)
    _feed(t, move, 'Geometry', drift.outputs[0])
    _feed(t, move, 'Offset', offset)
    _feed(t, _node(t, 'NodeGroupOutput', -828, 2041), 0, move.outputs[0])
    return t


def _froth():
    m = bpy.data.materials.new(CURL)
    m.use_nodes = True
    m.diffuse_color = (.56,.68,.695,1.)
    m.cycles.emission_sampling = 'NONE'
    t = m.node_tree
    t.nodes.clear()
    energy = _node(t, 'ShaderNodeAttribute', -3055, 1309, attribute_name=ACTIVE)
    # The shader and geometry use a shared moving coordinate field.
    motion = _node(t, 'ShaderNodeAttribute', -3156, 558, attribute_name=ADVECT)
    location = motion.outputs['Vector']
    coords = _vec(t, 'MULTIPLY', location, (.829,1.391,.53), -2612, 538)

    def pattern(scale, x, y):
        n = _node(t, 'ShaderNodeTexNoise', x, y, noise_dimensions='3D')
        for key, v in [('Vector', coords), ('Scale', scale), ('Roughness', .622), ('Detail', 3.04)]:
            _feed(t, n, key, v)
        return n.outputs['Fac']

    foam = pattern(5.29, -2329, 531)
    specks = pattern(16.23, -2329, -122)
    q = _mad(t, specks, .583, foam, -2026, 599)
    coverage = _smooth(t, q, .621, .843, .014, .939, -1816, 715)
    phase = _smooth(t, energy.outputs['Fac'], .194, .811, .0, 1., -2186, 1292)
    alpha = _mul(t, coverage, phase, -1337, 1126)
    value = _smooth(t, q, .641, .968, .029, .913, -1821, 113)
    color = _node(t, 'ShaderNodeMixRGB', -1527, 94)
    _feed(t, color, 0, value)
    _feed(t, color, 1, (.254, .369, .412, 1.))
    _feed(t, color, 2, (.861, .923, .944, 1.))
    relief = _node(t, 'ShaderNodeBump', -1422, -311)
    _feed(t, relief, 'Strength', .831)
    _feed(t, relief, 'Height', q)
    _feed(t, relief, 'Distance', .0133)
    body = _node(t, 'ShaderNodeBsdfPrincipled', -1014, 317)
    _feed(t, body, 'Base Color', color.outputs[0])
    _feed(t, body, 'Normal', relief.outputs[0])
    _feed(t, body, 'Roughness', .627)
    _feed(t, body, 'IOR', 1.333)
    _feed(t, body, 'Emission Color', (.067,.082,.11,1.))
    _feed(t, body, 'Emission Strength', .779)
    clear = _node(t, 'ShaderNodeBsdfTransparent', -918, 815)
    mask = _node(t, 'ShaderNodeMixShader', -483, 985)
    _feed(t, mask, 0, alpha)
    _feed(t, mask, 1, clear.outputs[0])
    _feed(t, mask, 2, body.outputs[0])
    _feed(t, _node(t, 'ShaderNodeOutputMaterial', -175, 981), 'Surface', mask.outputs[0])
    return m


def _install_edge(sc):
    grid = _shallow_grid(sc)
    grid.materials.append(_froth())
    item = bpy.data.objects.new(CURL, grid)
    sc.objects[SEA].users_collection[0].objects.link(item)
    item.modifiers.new('Air entrained at the lip', 'NODES').node_group = _moving_edge(sc)
    item.visible_diffuse = False
    item.visible_shadow = False
    item.visible_volume_scatter = False
    item.visible_glossy = False
    item.visible_transmission = False
    item.cycles.use_deform_motion = True
    item.cycles.motion_steps = 1
    item['Source'] = 'Interpolated vertices and foam, from the original ocean solver at each shutter sample.'
    item['Interval'] = 'The active lips use a 9.49 cm grid before the wind and swell are applied.'


def _waters(sc):
    a = sc.objects[SEA].data.materials[0]
    b = sc.objects[STRAND].data.materials[0]
    assert a != b and b == sc.objects[SOUTH].data.materials[0]
    return (a, b)


def apply(sc):
    """Install once, retaining all packed fields and the original water grids."""
    if TAG not in sc.objects[CLOUD]:
        packets = _group(PACKETS, ['Plume'], ['Plume'], geometry=True)
        _transfer(packets)
        for name in (CLOUD, JET):
            _spray(sc.objects[name], packets)
        advected = _lacing()
        for material in _waters(sc):
            _surface(material, advected)
        _falling(sc.objects[SHEET].data.materials[0])
        _install_edge(sc)
        sc.objects[CLOUD][TAG] = REVISION
    return verify(sc)


def verify(sc):
    """Audit the wet geometry and shader connections, including after reload."""
    assert sc.objects[CLOUD][TAG] == REVISION
    assert sc.render.fps == 24 and sc.render.fps_base == 1. and sc.render.use_motion_blur
    for name in (SEA, STRAND, SOUTH, SHEET, CLOUD, JET, CURL):
        obj = sc.objects[name]
        assert obj.cycles.use_deform_motion and obj.cycles.motion_steps == 1
        assert all(k.is_valid for k in obj.data.materials[0].node_tree.links)
        for m in obj.modifiers:
            if m.type == 'NODES':
                assert m.node_group and all(k.is_valid for k in m.node_group.links)
    for label in (PACKETS, FILM, RILLS, CURL):
        tree = bpy.data.node_groups[label]
        assert tree.users and not tree.library and not tree.animation_data
        assert all(k.is_valid for k in tree.links)
    pair = _one(bpy.data.node_groups[PACKETS], 'GeometryNodeDuplicateElements')
    assert pair.domain == 'POINT' and pair.inputs['Amount'].default_value == 2
    sites = 0
    for name in (CLOUD, JET):
        obj = sc.objects[name]
        sites += len(obj.data.vertices)
        assert SIGNED in obj.data.attributes
        samples, project = (m.node_group for m in obj.modifiers[:2])
        end = _one(samples, 'NodeGroupOutput')
        assert _source(end.inputs[0]).node.inputs['Name'].default_value == DELTA
        assign = _one(project, 'GeometryNodeSetMaterial')
        assert _source(assign.inputs[0]).node.node_tree == bpy.data.node_groups[PACKETS]
        shader = _one(obj.data.materials[0].node_tree, 'ShaderNodeMixShader')
        assert _source(shader.inputs[0]).node.label == 'Scattering at each fragment'
    for mat in _waters(sc):
        n = _one(mat.node_tree, 'ShaderNodeGroup',
                 lambda item: item.node_tree == bpy.data.node_groups[FILM])
        assert len(n.outputs[0].links) >= 4 and n.outputs[1].is_linked
    sheet = _one(sc.objects[SHEET].data.materials[0].node_tree, 'ShaderNodeMixShader')
    assert _source(sheet.inputs[0]).node.node_tree == bpy.data.node_groups[RILLS]
    layer = sc.objects[CURL]
    assert layer.modifiers[0].node_group == bpy.data.node_groups[CURL]
    source = _one(layer.modifiers[0].node_group, 'GeometryNodeObjectInfo')
    assert source.inputs['Object'].default_value == sc.objects[SEA]
    assert all(any(n.bl_idname == 'ShaderNodeAttribute' and n.attribute_name == key
                   for n in layer.data.materials[0].node_tree.nodes) for key in (ADVECT, ACTIVE))
    mesh = layer.data
    cells = np.empty(len(mesh.vertices), 'i')
    mesh.attributes[CELL].data.foreach_get('value', cells)
    assert 25000 < len(cells) < 55000 and np.all(np.diff(cells) > 0)
    assert 0 <= cells[0] and cells[-1] < len(sc.objects[SEA].data.vertices)
    margin = np.empty(len(cells), 'f')
    mesh.attributes[MARGIN].data.foreach_get('value', margin)
    assert np.isfinite(margin).all() and (margin.min(), margin.max()) == (0., 1.)
    return {
        'spray_sites': sites,
        'point_slots': 2*sites,
        'water_grids': 3,
        'crest_anchors': len(cells),
        'drainage_cells': len(sc.objects[SHEET].data.vertices),
    }
