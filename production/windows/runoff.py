"""Compressed wave impacts and gravity drainage below the northbound tracks.

Build this layer after the original sea and spray. It adds no handlers,
drivers, external caches or dependencies on Python at playback. The coast,
ocean vertex array and signed particle radii retain their original data.
"""
from pathlib import Path
import hashlib
import json

import bpy
import numpy as np

from outcrop import (SEA, animate, blend, bsdf, bump, calc, color_shader,
                     connect, fastmesh, finish, imagefile, log, mat, mix,
                     node, noise, rgb, smooth, split, vec)

HERE = Path(__file__).resolve().parent / 'surge'
IMAGE = 'Runback • impacts on the western stones'
LAYER = 'Backwash • water draining off the revetment'
DROPS = 'Spindrift • white water overtopping the sill'
FIELD = 'Water on the stones'
AEROSOL = 'Spray after impact'
VERSION = 1
WIDTH, HEIGHT, PADDING = 880, 106, 2
COLS, ROWS = 10, 29
TILE = HEIGHT + PADDING


def _group(label, kind, inputs, outputs):
    tree = bpy.data.node_groups.new(label, kind)
    for direction, sockets in (('INPUT', inputs), ('OUTPUT', outputs)):
        for name, tp in sockets:
            tree.interface.new_socket(name=name, in_out=direction,
                                      socket_type='NodeSocket' + tp)
    return tree


def _input(tree, x, y):
    return node(tree, 'NodeGroupInput', x, y)


def _output(tree, x, y):
    return node(tree, 'NodeGroupOutput', x, y)


def _linear(t, x, slope, addend, col, row):
    return calc(t, 'MULTIPLY_ADD', x, slope, addend, col, row)


def _product(t, a, b, col, row):
    return calc(t, 'MULTIPLY', a, b, x=col, y=row)


def _sample_coordinate(t, along, col, row):
    # The first 30 metres are closer to the lens and receive more samples.
    # Limit sampling to the tile and fade to zero outside the chart.
    end = calc(t, 'MAXIMUM', along, 17., x=col, y=row-272)
    near = _linear(t, along, 16., 208., col, row)
    beyond = _linear(t, end, 1./.15-16., (16.-1./.15)*17., col+212, row-272)
    u = calc(t, 'ADD', near, beyond, x=col+432, y=row)
    u = calc(t, 'MAXIMUM', u, .0, x=col+642, y=row)
    return calc(t, 'MINIMUM', u, WIDTH-1., x=col+842, y=row)


def _bounds(t, x, y, col, row):
    # No influence on Flag Rock, the cross-wall, pocket beach or outer sea.
    x1 = smooth(t, x, -27.12, -23.61, .0, 1., col, row)
    x2 = smooth(t, x, -9.86, -12.714, .0, 1., col, row-320)
    y1 = smooth(t, y, -12.94, -11.18, .0, 1., col, row-640)
    y2 = smooth(t, y, 76.73, 74.13, .0, 1., col, row-960)
    xg = _product(t, x1, x2, col+212, row-100)
    yg = _product(t, y1, y2, col+212, row-732)
    return _product(t, xg, yg, col+431, row-391)


def _tile(t, image, frame, i, j, col, row, linear=False, material=False):
    tx = calc(t, 'MODULO', frame, float(COLS), x=col, y=row)
    ty = calc(t, 'DIVIDE', frame, float(COLS), x=col, y=row-300)
    ty = calc(t, 'FLOOR', ty, x=col+201, y=row-300)
    u = _linear(t, tx, float(WIDTH), i, col+420, row)
    v = _linear(t, ty, float(TILE), j, col+420, row-300)
    w = float(WIDTH*COLS)
    h = float(TILE*ROWS)
    u = _linear(t, u, 1./w, .5/w, col+624, row)
    v = _linear(t, v, 1./h, (.5 if linear else .5+PADDING)/h, col+624, row-300)
    uv = node(t, 'ShaderNodeCombineXYZ', col+852, row)
    connect(t, uv, 0, u)
    connect(t, uv, 1, v)
    if material:
        tex = node(t, 'ShaderNodeTexImage', col+1062, row+36,
                   image=image, interpolation='Linear', extension='EXTEND')
    else:
        tex = node(t, 'GeometryNodeImageTexture', col+1062, row+36,
                   interpolation='Linear' if linear else 'Closest', extension='EXTEND')
        connect(t, tex, 'Image', image)
    connect(t, tex, 'Vector', uv)
    tex.label = 'Impact envelope' if linear else 'Wash and drainage'
    return tex


def _ticks(tree, x, y):
    clock = node(tree, 'ShaderNodeValue', x, y)
    clock.label = 'Frame at 24 Hz'
    animate(tree, clock.outputs[0].path_from_id('default_value'),
            [-5., 295.], [-5., 295.])
    return clock.outputs[0]


def _interpolated(t, image, i, j, col, row, linear=False):
    time = node(t, 'GeometryNodeInputSceneTime', col, row).outputs['Frame']
    frame = calc(t, 'MAXIMUM', time, .0, x=col+194, y=row)
    frame = calc(t, 'MINIMUM', frame, 288.999, x=col+394, y=row)
    whole = calc(t, 'FLOOR', frame, x=col+604, y=row)
    part = calc(t, 'FRACT', frame, x=col+604, y=row+347)
    nxt = calc(t, 'ADD', whole, 1., x=col+801, y=row-661)
    x = col+1035
    a = _tile(t, image, whole, i, j, x, row, linear=linear)
    b = _tile(t, image, nxt, i, j, x, row-690, linear=linear)
    x += 1350
    diff = vec(t, 'SUBTRACT', b.outputs[0], a.outputs[0], x, row)
    inc = vec(t, 'SCALE', diff, part, x+204, row)
    q = vec(t, 'ADD', a.outputs[0], inc, x+404, row)
    if linear:
        return split(t, q, x+619, row)[0]
    delta = calc(t, 'SUBTRACT', b.outputs['Alpha'], a.outputs['Alpha'],
                 x=x, y=row-415)
    state = _linear(t, delta, part, a.outputs['Alpha'], x+243, row-415)
    return (*split(t, q, x+619, row), state)


def _motion(image):
    geo = [('Geometry', 'Geometry')]
    t = _group('Wave contacts • 24 samples per second', 'GeometryNodeTree', geo, geo)
    entry = _input(t, -1174, 1195)
    idx = node(t, 'GeometryNodeInputIndex', -4584, 863)
    i = calc(t, 'MODULO', idx, float(WIDTH), x=-4349, y=872)
    j = calc(t, 'DIVIDE', idx, float(WIDTH), x=-4349, y=613)
    j = calc(t, 'FLOOR', j, x=-4128, y=613)
    deep, air, wet, state = _interpolated(t, image, i, j, -4768, 155)
    disp = vec(t, 'SCALE', (-.6, .0, .8), deep, -1212, 486)
    move = node(t, 'GeometryNodeSetPosition', -932, 1169)
    connect(t, move, 'Geometry', entry)
    connect(t, move, 'Offset', disp)
    attr = node(t, 'ShaderNodeCombineXYZ', -895, 139)
    for k, a in enumerate((air, wet, state)):
        connect(t, attr, k, a)
    store = node(t, 'GeometryNodeStoreNamedAttribute', -592, 1113,
                 domain='POINT', data_type='FLOAT_VECTOR')
    connect(t, store, 0, move)
    connect(t, store, 'Name', FIELD)
    connect(t, store, 'Value', attr)
    end = _output(t, -267, 1085)
    connect(t, end, 0, store)
    return t


def _cloud(image):
    t = _group('Spindrift • individual impacts and settling', 'GeometryNodeTree',
               [('Sites', 'Geometry'), ('Radius', 'Float'), ('Signed radius', 'Float')],
               [('Sites', 'Geometry'), ('Radius', 'Float')])
    entry = _input(t, -5981, 1417)
    xyz = node(t, 'GeometryNodeInputPosition', -6160, 502)
    x, y, _ = split(t, xyz, -5942, 502)
    i = _sample_coordinate(t, y, -5742, 519)
    intensity = _interpolated(t, image, i, 0., -5482, -173, linear=True)
    gate = _bounds(t, x, y, -5419, -1747)
    near = smooth(t, y, 31.26, 13.7, .0, 1., -2626, 1071)
    signed = entry.outputs['Signed radius']
    mist = calc(t, 'LESS_THAN', signed, 0., x=-2393, y=1431)
    big = smooth(t, signed, .013, .055, 1., .694, -2124, 1635)
    fine = calc(t, 'MAXIMUM', big, mist, x=-1886, y=1427)
    # The fine wind-carried mist keeps its broad footprint. The denser beads
    # are much smaller in the spent plume and brightest on the rising edge.
    def response(base, extra, finebase, fineextra, far, farplus, h):
        drops = _linear(t, intensity, extra, base, -2033, h)
        suspended = _linear(t, intensity, fineextra, finebase, -2033, h-276)
        dif = calc(t, 'SUBTRACT', suspended, drops, x=-1823, y=h-171)
        close = _linear(t, dif, mist, drops, -1612, h)
        distant = _linear(t, intensity, farplus, far, -1612, h-332)
        d = calc(t, 'SUBTRACT', close, distant, x=-1407, y=h-178)
        value = _linear(t, d, near, distant, -1191, h)
        if h > 0:
            taper = calc(t, 'SUBTRACT', fine, 1., x=-1587, y=h+350)
            taper = _linear(t, taper, near, 1., -1360, h+350)
            value = _product(t, taper, value, -982, h)
        reduced = calc(t, 'SUBTRACT', value, 1., x=-751, y=h)
        return _linear(t, reduced, gate, 1., -542, h)
    scale = response(.471, .363, .831, .348, .813, .173, 717)
    fade = response(.218, .487, .367, .754, .679, .294, -348)
    size = _product(t, scale, entry.outputs['Radius'], -269, 780)
    prop = node(t, 'GeometryNodeStoreNamedAttribute', -251, 1439,
                domain='POINT', data_type='FLOAT')
    connect(t, prop, 0, entry)
    connect(t, prop, 'Name', AEROSOL)
    connect(t, prop, 'Value', fade)
    end = _output(t, 44, 1350)
    connect(t, end, 0, prop)
    connect(t, end, 1, size)
    return t


def _adjust_spray(obj, group):
    tree = next(m.node_group for m in obj.modifiers if m.type == 'NODES'
                and any(n.type == 'MESH_TO_POINTS' for n in m.node_group.nodes))
    points = next(n for n in tree.nodes if n.type == 'MESH_TO_POINTS')
    data = next(n for n in tree.nodes if n.bl_idname == 'GeometryNodeInputNamedAttribute'
                and n.inputs['Name'].default_value == 'Volume radius')
    mod = node(tree, 'GeometryNodeGroup', -972, 623, node_tree=group)
    mod.width = 220
    for k, dest in enumerate(('Mesh', 'Radius')):
        src = points.inputs[dest].links[0].from_socket
        connect(tree, mod, k, src)
        connect(tree, points, dest, mod.outputs[k])
    connect(tree, mod, 'Signed radius', data.outputs['Attribute'])
    tree = obj.data.materials[0].node_tree
    mix0 = next(n for n in tree.nodes if n.type == 'MIX_SHADER')
    inp = mix0.inputs[0].links[0].from_socket
    gate = node(tree, 'ShaderNodeAttribute', -869, 791, attribute_name=AEROSOL)
    power = _product(tree, inp, gate.outputs['Fac'], -580, 619)
    connect(tree, mix0, 0, power)


def _wetness(image):
    ports = [('Stone', 'Color'), ('Roughness', 'Float'), ('Coat', 'Float')]
    t = _group('On the stones • after each wash', 'ShaderNodeTree', ports, ports)
    pos = node(t, 'ShaderNodeNewGeometry', -5241, 862).outputs['Position']
    x, y, z = split(t, pos, -5071, 1053)
    i = _sample_coordinate(t, y, -4692, 1202)
    # Normal projection of stone surfaces into the same chart as the water.
    a = _linear(t, x, 8., (17.64*.8-1.39*.6+5.55)*10., -4367, 509)
    s = _linear(t, z, 6., a, -4128, 506)
    clipped = calc(t, 'MAXIMUM', s, .0, x=-3894, y=517)
    j = calc(t, 'MINIMUM', clipped, HEIGHT-1., x=-3651, y=532)
    ticks = _ticks(t, -4731, 41)
    k = calc(t, 'ROUND', ticks, x=-4513, y=41)
    k = calc(t, 'MAXIMUM', k, .0, x=-4301, y=41)
    k = calc(t, 'MINIMUM', k, 289., x=-4082, y=41)
    val = _tile(t, image, k, i, j, -3346, 772, material=True)
    img = split(t, val.outputs['Color'], -1891, 803)[2]
    zone = _bounds(t, x, y, -3871, -454)
    depth = smooth(t, z, 4.119, 3.443, .0, 1., -2561, -219)
    inside = _product(t, zone, depth, -2018, -43)
    wet = _product(t, img, inside, -1643, 366)
    inp = _input(t, -1755, 1331)
    dark = rgb(t, 'MULTIPLY', inp.outputs['Stone'], (.583, .654, .696), wet, -1336, 1227)
    sheen = _linear(t, wet, -.331, 1., -1336, 855)
    rough = _product(t, sheen, inp.outputs['Roughness'], -1124, 889)
    coat = _linear(t, wet, .207, inp.outputs['Coat'], -1251, 536)
    end = _output(t, -827, 1278)
    for k, a in enumerate((dark, rough, coat)):
        connect(t, end, k, a)
    return t


def _rock_materials(scene):
    blocks = bpy.data.collections['Specimens • set_rocks']
    materials = {o.data.materials[0] for o in blocks.objects}
    bank = scene.objects.get('Point Lobos • the lee of the headland')
    if bank is not None:
        materials.add(bank.data.materials[0])
    return sorted(materials, key=lambda m: m.name)


def _dampen(material, group):
    t = material.node_tree
    shader = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    a = node(t, 'ShaderNodeGroup', shader.location.x-74, shader.location.y+365,
             node_tree=group)
    a.width = 234
    for k, name in enumerate(('Base Color', 'Roughness', 'Coat Weight')):
        socket = shader.inputs[name]
        source = socket.links[0].from_socket if socket.is_linked else socket.default_value
        connect(t, a, k, source)
        connect(t, shader, name, a.outputs[k])


def _sheets():
    material, t = mat('Runback • aerated sheets and fine tails', '#afbfc2')
    geo = node(t, 'ShaderNodeNewGeometry', -4666, -169)
    pos = geo.outputs['Position']
    attrib = node(t, 'ShaderNodeAttribute', -4549, 1537, attribute_name=FIELD)
    weight, wet, energy = split(t, attrib.outputs['Vector'], -4212, 1505)
    air = smooth(t, energy, .317, .698, 0., 1., -3872, 1711)
    phase = _product(t, _ticks(t, -4566, 384), 1./24., -4306, 468)
    churn = _product(t, phase, .519, -3942, 466)
    forward = vec(t, 'SCALE', (-.39, -.348, -1.812), phase, -3852, 54)
    falling = vec(t, 'SCALE', (.65, -.09, 1.191), phase, -3852, -563)
    contact = vec(t, 'ADD', pos, forward, -3623, 72)
    drain = vec(t, 'ADD', pos, falling, -3623, -533)
    streak = vec(t, 'MULTIPLY', drain, (.752, 2.217, .334), -3392, -507)
    crest = vec(t, 'MULTIPLY', contact, (.73, 1.54, .563), -3381, 217)
    foam0 = noise(t, crest, 5.621, 4.045, .657, -3088, 434, churn)
    tails = noise(t, streak, 5.133, 4.75, .655, -3088, -335, churn)
    holes = noise(t, contact, 16.13, 3.41, .676, -2760, -645, churn)
    detail = noise(t, drain, 21.29, 3.32, .638, -2760, -1147)
    difference = calc(t, 'SUBTRACT', foam0, tails, x=-2735, y=318)
    body = _linear(t, difference, air, tails, -2528, 518)
    dif = calc(t, 'SUBTRACT', holes, detail, x=-2466, y=-711)
    beads = _linear(t, dif, air, detail, -2222, -622)
    ripples = _linear(t, body, 1.349, -1.032, -2154, 521)
    texture = _linear(t, beads, .715, ripples, -1944, 543)
    line = _linear(t, air, -.25, 1.611, -2193, 1329)
    froth = _linear(t, texture, line, weight, -1665, 1324)
    foam = smooth(t, froth, .036, .847, .0, .979, -1454, 1320)
    edge = smooth(t, weight, .012, .314, 0., 1., -1619, 1816)
    opened = _product(t, foam, edge, -1236, 1448)
    holes = smooth(t, body, .283, .619, .326, .938, -1299, 1073)
    cover = _product(t, opened, holes, -986, 1404)
    # Subsurface scattering inside small aerated ribbons softens their
    # relief. A small sky contribution fills the shadow sides of the jets.
    shade = smooth(t, texture, -.35, .267, .124, .793, -1652, 465)
    pigment = rgb(t, 'MIX', (.183, .293, .32), (.718, .814, .847),
                  shade, -1232, 456)
    rough = _linear(t, air, .274, .357, -1471, -46)
    bump0 = bump(t, texture, .0155, .823, -1471, -427)
    bs = bsdf(t, pigment, rough, normal=bump0, spec=.361,
              emit=(.097, .133, .168), power=air, x=-858, y=392)
    connect(t, bs, 'IOR', 1.333)
    clear = color_shader(t, 'Transparent', (1., 1., 1.), -873, 799)
    result = mix(t, cover, clear, bs, -362, 981)
    finish(t, result, x=-107, y=1031)
    material.cycles.emission_sampling = 'NONE'
    return material


def _surface(image):
    r = np.load(HERE/'foundation.npy')
    assert r.shape == (HEIGHT, WIDTH)
    i = np.arange(WIDTH, dtype='f')
    y = -13. + i*.0625 + np.maximum(.0, i-480.)*.0875
    s = -5.55 + np.arange(HEIGHT, dtype='f')*.1
    yy, ss = np.meshgrid(y, s)
    xyz = np.column_stack(((-17.64+.8*ss-.6*r).ravel(),
                           yy.ravel(), (1.39+.6*ss+.8*r).ravel()))
    a = np.arange(r.size, dtype='i').reshape(r.shape)[:-1, :-1].ravel()
    faces = a[:, None]+np.array([0, WIDTH, WIDTH+1, 1], 'i')
    ob = fastmesh(LAYER, xyz, faces, sms=True, mat=[_sheets()], co=SEA)
    ob.visible_diffuse = False
    ob.visible_transmission = False
    ob.visible_volume_scatter = False
    ob.visible_glossy = False
    ob.visible_shadow = False
    ob.cycles.use_deform_motion = True
    ob.cycles.motion_steps = 1
    ob.modifiers.new('Wash and drainage', 'NODES').node_group = _motion(image)
    ob['Origin'] = 'Incident flux and water rise at the scanned western wall.'
    ob['Drainage'] = 'Water moves down the local incline under gravity and returns to the sea.'
    return ob


def check(sc):
    q = bpy.data.images[IMAGE]
    record = json.loads((HERE/'record.json').read_text())
    assert list(q.size) == [record['width'], record['height']]
    assert q.colorspace_settings.name == 'Non-Color'
    assert q.alpha_mode == 'CHANNEL_PACKED'
    assert q.packed_file and q.packed_file.size == record['size']
    assert hashlib.sha256(q.packed_file.data).hexdigest() == record['sha256']
    assert sc.objects[LAYER].get('Runback') == VERSION


def apply(sc):
    previous = sc.objects.get(LAYER)
    if previous is not None:
        assert previous.get('Runback') == VERSION
        return previous
    record = json.loads((HERE/'record.json').read_text())
    path = HERE/'Runback.exr'
    assert path.stat().st_size == record['size']
    q = imagefile(path, True)
    q.name = IMAGE
    q.alpha_mode = 'CHANNEL_PACKED'
    q.use_half_precision = True
    assert list(q.size) == [WIDTH*COLS, TILE*ROWS]
    q['Channels'] = 'Lift in metres, entrained air, residual wetness and speed class.'
    q['Foot of tile'] = 'Spray arrival and settling along the length of the wall.'
    group = _wetness(q)
    rocks = _rock_materials(sc)
    for material in rocks:
        _dampen(material, group)
    gate = _cloud(q)
    _adjust_spray(sc.objects[DROPS], gate)
    ob = _surface(q)
    for tree in (gate, group, ob.modifiers[0].node_group):
        assert all(k.is_valid for k in tree.links), tree.name
    ob['Runback'] = VERSION
    log('Waves on stone • %d contacts, %d materials, %.1f MB' %
        (record['events'], len(rocks), record['size']/1.e6))
    return ob
