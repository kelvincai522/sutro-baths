"""Expose broken rock and the turn of the wash beneath the western tramway.

Work only on the toe of this bank. Keep the old profile, the track and the
recorded wave arrivals. The patches use the same survey, scanned stones,
and packed water field as the existing wall. No callbacks at playback.
"""
from hashlib import sha256
from math import cos, sin
from random import Random

import bpy
import numpy as np
from mathutils import Euler
from mathutils.bvhtree import BVHTree

import breccia as pack
import runoff
from outcrop import calc, connect, ease, node, noise, rgb, smooth, split, vec

BANK = 'Point Lobos • the lee of the headland'
FIELD = 'Footings and breakwaters • blocks'
SCANS = 'Specimens • set_rocks'
RIM = 'Capillary fringe • western wall'
DRAIN = 'Wetting and release • western wall'
FALL = 'Runoff between the blocks'
AFTER = 'On the stones • after each wash'
JOINTS = 'Fracture planes • western ledges'
RELIEF = 'Relief of the western stones'
PATCH = 'Western toe'
FIRST = 'Western toe • first added block'
COUNT = 'Western toe • additional stones'
FINGERPRINT = 'Western toe • placement digest'
VERSION = 1


def _ground(scene):
    me = scene.objects[BANK].data
    xyz = pack._read(me.vertices, 'co')
    x, y, z = xyz.T
    near = (x > -29.) & (x < -9.) & (y > -14.) & (y < 51.) & (z < 7.)
    tri = pack._read(me.loops, 'vertex_index', 1).reshape(-1, 3)
    tri = tri[near[tri].all(axis=1)]
    remap = np.cumsum(near, dtype='i') - 1
    tree = BVHTree.FromPolygons(xyz[near].tolist(), remap[tri].tolist(),
                                all_triangles=True)

    # The northern pocket of sand had spread over a few metres of the
    # rubble itself. Reveal the fractured rock below it between the blocks.
    x, y, z = xyz[near].T
    strength = (ease(x, -25.78, -24.16) * ease(x, -12.43, -15.68) *
                ease(y, -9.1, -6.) * ease(y, 46.3, 41.1) *
                ease(z, .32, .79) * ease(z, 3.71, 2.61))
    channel = me.attributes['Along the tide'].data
    shore = pack._read(channel, 'vector')
    shore[near, 0] *= 1. - .986*strength
    shore[near, 2] *= 1. + .074*strength
    channel.foreach_set('vector', shore.ravel())
    me.update()

    def level(x, y):
        hit = tree.ray_cast((x, y, 12.), (0., 0., -1.), 26.)[0]
        return hit.z if hit is not None else -10.

    return level


def _placements(rng):
    # The two broad submerged ridges between the cart and the breaking
    # wave. Large slabs first, with smaller chips lodged in their lee.
    for _ in range(11600):
        x = rng.uniform(-24.34, -18.73)
        y = rng.uniform(18.64, 43.82)
        q = rng.random()
        span = .12 * 17.4**(q**1.42)
        yield x, y, span, True
    # Leave some of the bed visible between the pockets of chips along
    # the nearer part of the face.
    for _ in range(11700):
        x = rng.uniform(-17.67, -12.84)
        y = rng.uniform(-8.73, 18.79)
        scatter = .63 + .29*sin(2.73*x + .81*y) + .13*cos(2.35*y - .73*x)
        if rng.random() < scatter:
            yield x, y, .066 * 10.3**rng.random(), False


def _ledge(x, y, length, rng):
    # Retain broad planes of fracture on the exposed shoulders. Rotate
    # the tapering stones on the local slope and test progressively
    # smaller pieces when an existing buried block occupies the site.
    for i in range(41):
        span = length * (1. - .016*i)
        yield x+rng.gauss(0., .126), y+rng.gauss(0., .137), span, True


def _armour(scene):
    level = _ground(scene)
    me = scene.objects[FIELD].data
    sites = pack._field(me)
    xyz, idx, scales, angles = sites
    objects = sorted(bpy.data.collections[SCANS].objects, key=lambda o: o.name)
    specimens = [pack._read(o.data.vertices, 'co') for o in objects]
    widths = [np.ptp(v, axis=0).max() for v in specimens]
    # Closed, angular specimens. Preserve the profiles of split slabs and
    # blocky fractures when the long dimension runs across the bank.
    preferred = ('boulder_03', 'boulder_06', 'set_01_0', 'set_01_2', 'set_01_3',
                 'set_02_0', 'set_02_3', 'set_02_4', 'set_02_6')
    library = {suffix: [i for i, o in enumerate(objects)
                        if o.name.endswith(suffix) and any(s in o.name for s in preferred)]
               for suffix in ('_1', '_2')}
    x, y, z = xyz.T
    nearby = (x > -28.) & (x < -9.) & (y > -13.) & (y < 48.) & (z < 6.)
    fixed = [pack._body(xyz[i], specimens[idx[i]]*scales[i], angles[i])
             for i in np.flatnonzero(nearby)]
    reserved = pack._Packing(fixed)
    rng = Random(19001017)
    additions = []

    def lay(site, rng):
        x, y, span, lip = site
        z = level(x, y)
        if lip:
            if not .68 < z < 2.61:
                return False
        elif not 1.05 < z < 3.77:
            return False
        k = rng.choice(library['_1' if span > .74 else '_2'])
        scale = span/widths[k]*np.array([rng.uniform(.851, 1.086),
                                        rng.uniform(.856, 1.143),
                                        rng.uniform(.741, 1.195)], 'f')
        cloud = specimens[k]*scale
        angle = pack._angles(x, y, span, level, rng, False)
        # Tuck the seaward edge in deep. Some of the largest slabs are
        # nearly flush with the underlying shoulder where a wave rolls over.
        extent = rng.uniform(.41, .67) if lip else rng.uniform(.54, .78)
        h = pack._settle(cloud, x, y, z, angle, level, extent)
        if h is None:
            return False
        if lip and span > .55:
            h = min(h, z + .074*span)
        p = (x, y, h)
        body = pack._body(p, cloud, angle)
        if h + body[2][:, 2].max() > (2.78 if lip else 3.92):
            return False
        if reserved.reserve(body):
            additions.append((p, k, scale, angle))
            return True
        return False

    slabs = Random(19010402)
    shoulders = [(-21.54, 20.72, 2.16), (-22.73, 21.22, 1.79),
                 (-22.65, 23.31, 1.33), (-22.18, 26.59, 2.04), (-22.88, 27.51, 1.34)]
    for anchor in shoulders:
        for trial in _ledge(*anchor, slabs):
            if lay(trial, slabs):
                break
    for site in sorted(_placements(rng), key=lambda p: -p[2]):
        lay(site, rng)
    new = [np.asarray(v, dtype=old.dtype) for old, v in zip(sites, zip(*additions))]
    pack._write(me, [np.concatenate((a, b)) for a, b in zip(sites, new)])
    ob = scene.objects[FIELD]
    ob[FIRST] = len(xyz)
    ob[COUNT] = len(additions)
    ob[FINGERPRINT] = _digest(new)
    return new


def _digest(parts):
    digest = sha256()
    for part in parts:
        digest.update(np.ascontiguousarray(part).tobytes())
    return digest.hexdigest()


def _times(t, a, b, x, y):
    return calc(t, 'MULTIPLY', a, b, x=x, y=y)


def _plus(t, a, b, x, y):
    return calc(t, 'ADD', a, b, x=x, y=y)


def _mad(t, a, b, c, x, y):
    return calc(t, 'MULTIPLY_ADD', a, b, c, x, y)


def _mix(t, a, b, factor, x, y):
    diff = calc(t, 'SUBTRACT', b, a, x=x-196, y=y)
    return _mad(t, diff, factor, a, x, y)


def _source(socket):
    return socket.links[0].from_socket if socket.is_linked else socket.default_value


def _sector(t, pos, u, v):
    x, y, z = split(t, pos, u, v)
    a = smooth(t, x, -25.78, -24.16, x=u+225, y=v)
    b = smooth(t, x, -11.83, -13.74, x=u+225, y=v-307)
    c = smooth(t, y, -9.41, -7.57, x=u+225, y=v-614)
    d = smooth(t, y, 46.3, 41.11, x=u+225, y=v-921)
    e = smooth(t, z, .32, .79, x=u+225, y=v-1228)
    f = smooth(t, z, 3.948, 3.13, x=u+225, y=v-1535)
    along = _times(t, a, b, u+451, v-116)
    across = _times(t, c, d, u+451, v-721)
    high = _times(t, e, f, u+451, v-1358)
    both = _times(t, along, across, u+663, v-461)
    return _times(t, both, high, u+873, v-731), z


def _fringe():
    # The upper limit of a damp surface depends on absorption into each
    # block and the larger channels in the slope. The freshly wetted zone
    # above and below this margin still comes from the recorded backwash.
    t = runoff._group(RIM, 'ShaderNodeTree', [('Soak', 'Float')],
                      [('Soak', 'Float'), ('Sector', 'Float'), ('Pores', 'Float')])
    old = runoff._input(t, -659, 2082)
    geo = node(t, 'ShaderNodeNewGeometry', -2674, 1130)
    pos = geo.outputs['Position']
    zone, z = _sector(t, pos, -2443, 204)
    piece = node(t, 'ShaderNodeObjectInfo', -2185, 893).outputs['Random']
    coarse = noise(t, pos, .319, 3.31, .617, -2178, 1871)
    fine = noise(t, pos, 1.871, 3.43, .589, -2178, 1412)
    rock = _mad(t, piece, .375, -1.856, -1922, 841)
    wash = _mad(t, coarse, 2.351, rock, -1662, 1794)
    height = _mad(t, fine, .986, wash, -1437, 1446)
    mark = _plus(t, height, z, -1218, 1145)
    rim = smooth(t, mark, 2.772, 1.453, x=-994, y=1288)
    pores = smooth(t, fine, .251, .731, x=-1229, y=694)
    absorb = _mad(t, pores, .288, .579, -985, 715)
    soak = _times(t, absorb, rim, -756, 1193)
    damp = _mix(t, old.outputs[0], soak, zone, -285, 1475)
    out = runoff._output(t, 9, 1329)
    for i, value in enumerate((damp, zone, pores)):
        connect(t, out, i, value)
    return t


def _release():
    # Green and alpha distinguish a falling film from fresh spray. The
    # dark halo lasts longer. Narrow reflections drain downhill over it.
    old = [('Stone', 'Color'), ('Roughness', 'Float'), ('Coat', 'Float'),
           ('Clear surface', 'Float')]
    extras = [(s, 'Float') for s in ('Sector', 'Pores', 'Wet', 'Wash', 'Class', 'Frame')]
    t = runoff._group(DRAIN, 'ShaderNodeTree', old+extras, old)
    inp = runoff._input(t, -3095, 1397)
    s = inp.outputs
    zone, wet = s['Sector'], s['Wet']
    slip = smooth(t, s['Class'], .592, .313, x=-2642, y=666)
    film = smooth(t, s['Wash'], .024, .354, x=-2642, y=347)
    active = _times(t, slip, film, -2408, 510)
    recent = smooth(t, wet, .439, .962, x=-2638, y=1135)
    pulse = _times(t, recent, .048, -2206, 789)
    power = _mad(t, active, .183, pulse, -1997, 592)
    geo = node(t, 'ShaderNodeNewGeometry', -2555, -298)
    dt = _times(t, s['Frame'], 1./24., -2785, -855)
    velocity = vec(t, 'SCALE', (.487, .012, 1.374), dt, -2547, -892)
    advect = vec(t, 'ADD', geo.outputs['Position'], velocity, -2311, -532)
    drain = vec(t, 'MULTIPLY', advect, (.487, 2.91, .32), -2092, -539)
    curl = noise(t, drain, 3.588, 3.212, .611, -1885, -526)
    streak = smooth(t, curl, .495, .659, x=-1656, y=-512)
    tail = _times(t, streak, power, -1448, 257)
    # A water skin smooths only those facets washed on this stroke. Keep
    # the rough reflection of old salt, with variation between stones.
    cushion = _mad(t, s['Pores'], -.128, .371, -1843, 1932)
    fresh = _mad(t, streak, -.088, .19, -1448, 1910)
    clear = _mix(t, cushion, fresh, recent, -987, 1919)
    clear = _mix(t, s['Clear surface'], clear, zone, -503, 1917)
    low = _mad(t, recent, -.119, .284, -1858, 1523)
    rough = calc(t, 'MAXIMUM', s['Roughness'], low, x=-1374, y=1433)
    rough = _mix(t, s['Roughness'], rough, zone, -509, 1413)
    gain = _mad(t, recent, .54, .441, -1791, 1087)
    coat = _mad(t, s['Coat'], gain, tail, -1359, 997)
    coat = _mix(t, s['Coat'], coat, zone, -513, 944)
    halo = smooth(t, wet, .166, .898, x=-1406, y=-205)
    damp = _times(t, halo, zone, -1181, -166)
    stain = rgb(t, 'MULTIPLY', s['Stone'], (.633, .752, .793), damp, -931, 212)
    edge = _times(t, zone, tail, -1149, 358)
    stone = rgb(t, 'MIX', stain, (.372, .486, .519), edge, -517, 479)
    end = runoff._output(t, -171, 1381)
    for i, value in enumerate((stone, rough, coat, clear)):
        connect(t, end, i, value)
    return t


def _runnels(scene):
    fringe = _fringe()
    after = bpy.data.node_groups[AFTER]
    for nm in ('Clear surface', 'Sector', 'Pores'):
        after.interface.new_socket(name=nm, in_out='INPUT', socket_type='NodeSocketFloat')
    after.interface.new_socket(name='Clear surface', in_out='OUTPUT', socket_type='NodeSocketFloat')
    inp = next(n for n in after.nodes if n.type == 'GROUP_INPUT')
    out = next(n for n in after.nodes if n.type == 'GROUP_OUTPUT')
    atlas = next(n for n in after.nodes if n.type == 'TEX_IMAGE' and n.image.name == runoff.IMAGE)
    frame = next(n for n in after.nodes if n.type == 'VALUE').outputs[0]
    channels = next(n for n in after.nodes if n.type == 'SEPXYZ' and
                    _source(n.inputs[0]) == atlas.outputs['Color'])
    old = [_source(out.inputs[i]) for i in range(3)]
    wet = _source(old[0].node.inputs[0])
    release = node(after, 'ShaderNodeGroup', -722, 1308, node_tree=_release())
    release.width = 226
    out.location = (-321, 1327)
    for j, src in enumerate((*old, inp.outputs['Clear surface'], inp.outputs['Sector'],
                             inp.outputs['Pores'], wet, channels.outputs[1], atlas.outputs['Alpha'],
                             frame)):
        connect(after, release, j, src)
    for j in range(4):
        connect(after, out, j, release.outputs[j])
    for material in runoff._rock_materials(scene):
        t = material.node_tree
        main = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
        rain = next(n for n in t.nodes if n.type == 'GROUP' and n.node_tree == after)
        # The existing upper damp line feeds the diffuse, roughness and
        # coat branches. The separate sand and strand masks stay in place.
        damp = next(n for n in t.nodes if n.type == 'MAP_RANGE'
                    and 3.22 < n.inputs[1].default_value < 3.28
                    and 2.67 < n.inputs[2].default_value < 2.71)
        old_line = damp.outputs[0]
        paths = [link.to_socket for link in old_line.links]
        assert len(paths) == 3, material.name
        new_line = node(t, 'ShaderNodeGroup', damp.location.x+179,
                        damp.location.y-227, node_tree=fringe)
        new_line.width = 178
        connect(t, new_line, 0, old_line)
        for socket in paths:
            connect(t, socket.node, socket, new_line.outputs['Soak'])
        for nm in ('Sector', 'Pores'):
            connect(t, rain, nm, new_line.outputs[nm])
        connect(t, rain, 'Clear surface', _source(main.inputs['Coat Roughness']))
        connect(t, main, 'Coat Roughness', rain.outputs['Clear surface'])


def _trails(scene):
    # Let the withdrawing sheet remain visible in the cracks. Use the
    # existing falling texture and the measured mass in each moving cell.
    t = runoff._group(FALL, 'ShaderNodeTree',
                      [(k, 'Float') for k in ('Cover', 'Water', 'Rising', 'Tails')],
                      [('Cover', 'Float')])
    geo = node(t, 'ShaderNodeNewGeometry', -2833, 117)
    zone, _ = _sector(t, geo.outputs['Position'], -2613, 145)
    inp = runoff._input(t, -2223, 1498).outputs
    light = smooth(t, inp['Tails'], .381, .659, .158, .772, -1932, 804)
    film = smooth(t, inp['Water'], .021, .211, x=-1926, y=1381)
    still = calc(t, 'SUBTRACT', 1., inp['Rising'], x=-1639, y=1656)
    pull = _times(t, film, still, -1361, 1352)
    weight = _times(t, pull, zone, -1117, 741)
    lace = _times(t, weight, light, -906, 821)
    gain = _mix(t, inp['Cover'], .944, lace, -469, 1143)
    connect(t, runoff._output(t, -192, 1074), 0, gain)
    tree = scene.objects[runoff.LAYER].data.materials[0].node_tree
    mix = next(n for n in tree.nodes if n.type == 'MIX_SHADER')
    a = next(n for n in tree.nodes if n.type == 'SEPXYZ')
    rise = next(n for n in tree.nodes if n.type == 'MAP_RANGE'
                and _source(n.inputs[0]) == a.outputs[2])
    tails = next(n for n in tree.nodes if n.type == 'TEX_NOISE'
                 and abs(n.inputs['Scale'].default_value - 5.133) < .001)
    track = node(tree, 'ShaderNodeGroup', -682, 1421, node_tree=t)
    track.width = 216
    for i, value in enumerate((_source(mix.inputs[0]), a.outputs[0], rise.outputs[0], tails)):
        connect(tree, track, i, value)
    connect(tree, mix, 0, track)


def _normal(t, a, b, q, x, y):
    delta = vec(t, 'SUBTRACT', b, a, x-391, y)
    scale = vec(t, 'SCALE', delta, q, x-199, y)
    return vec(t, 'ADD', a, scale, x, y)


def _joint_faces(sc):
    # A second mapping of the registered colour and height scans along
    # the short fracture planes visible between the larger slabs.
    tree = sc.objects[BANK].data.materials[0].node_tree
    surface = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    mask = next(n for n in tree.nodes if n.type == 'GROUP' and n.node_tree.name == RIM)
    wet = next(n for n in tree.nodes if n.type == 'GROUP' and n.node_tree.name == AFTER)
    entries = [('Stone', 'Color'), ('Normal', 'Vector'), ('Film', 'Vector')]
    t = runoff._group(JOINTS, 'ShaderNodeTree', entries+[('Area', 'Float')], entries)
    inp = runoff._input(t, -2871, 1334).outputs
    geo = node(t, 'ShaderNodeNewGeometry', -2798, 575)
    pos = geo.outputs['Position']
    scatter = noise(t, pos, .867, 3.719, .588, -2558, 1147)
    skew = vec(t, 'SCALE', scatter.outputs['Color'], .231, -2314, 913)
    points = vec(t, 'ADD', pos, skew, -2117, 720)
    sample = vec(t, 'MULTIPLY', points, (.396, .491, .754), -1905, 709)

    def detail(key, y):
        raster = next(n.image for n in tree.nodes if n.type == 'TEX_IMAGE'
                      and n.image and 'rock_face_04_'+key in n.image.filepath)
        tex = node(t, 'ShaderNodeTexImage', -1646, y, image=raster, projection='BOX',
                   projection_blend=.178, extension='REPEAT')
        connect(t, tex, 0, sample)
        return tex.outputs['Color']

    tint = detail('Diffuse', 1177)
    h = detail('Displacement', 707)
    level = smooth(t, tint, .017, .131, .263, 1.394, -1290, 1214)
    face = smooth(t, h, .421, .765, .583, 1.158, -1293, 782)
    broken = _times(t, level, face, -1057, 1129)
    mineral = rgb(t, 'MULTIPLY', broken, (.851, .969, 1.023), 1., -795, 1115)
    stone = rgb(t, 'MULTIPLY', inp['Stone'], mineral, inp['Area'], -522, 1136)
    q = _times(t, inp['Area'], .447, -2116, 11)
    normal = _normal(t, inp['Normal'], geo.outputs['True Normal'], q, -1447, 49)
    relief = node(t, 'ShaderNodeBump', -1109, 176)
    connect(t, relief, 'Strength', .936)
    connect(t, relief, 'Height', h)
    connect(t, relief, 'Distance', .28)
    connect(t, relief, 'Normal', normal)
    n = _normal(t, inp['Normal'], relief, inp['Area'], -411, 318)
    film = _normal(t, inp['Film'], relief, inp['Area'], -411, -65)
    end = runoff._output(t, -49, 918)
    for j, a in enumerate((stone, n, film)):
        connect(t, end, j, a)
    m = node(tree, 'ShaderNodeGroup', 72, 2385, node_tree=t)
    m.width = 218
    pins = [wet.inputs['Stone'], surface.inputs['Normal'], surface.inputs['Coat Normal']]
    for j, socket in enumerate(pins):
        connect(tree, m, j, _source(socket))
        connect(tree, socket.node, socket, m.outputs[j])
    connect(tree, m, 'Area', mask.outputs['Sector'])


def _support(scene, added):
    # Project the new *triangles* onto the original tilted wash grid. Reuse
    # a local acceleration structure for every instance of the same scan.
    # The dry reference lies 11.4 cm inside the original bank (surge/bake).
    mesh = scene.objects[runoff.LAYER].data
    grid = pack._read(mesh.vertices, 'co').reshape(runoff.HEIGHT, runoff.WIDTH, 3)
    slope = np.array((.8, .0, .6))
    normal = np.array((-.6, .0, .8))
    along = grid[0, :, 1]
    up = grid[:, 0] @ slope
    rise = np.zeros(grid.shape[:2], 'f')
    objects = sorted(bpy.data.collections[SCANS].objects, key=lambda o: o.name)
    scans = {}
    for p, k, size, turn in zip(*added):
        if k not in scans:
            me = objects[k].data
            pts = pack._read(me.vertices, 'co')
            tri = pack._read(me.loops, 'vertex_index', 1).reshape(-1, 3)
            scans[k] = (pack._radius(pts), BVHTree.FromPolygons(
                pts.tolist(), tri.tolist(), all_triangles=True))
        radius, scan = scans[k]
        r = radius * max(size)
        # The smallest chips are narrower than a single wash cell.
        if r < .056:
            continue
        i0, i1 = np.searchsorted(along, (p[1]-r, p[1]+r))
        j0, j1 = np.searchsorted(up, (p@slope-r, p@slope+r))
        inverse = np.asarray(Euler(turn).to_matrix()) / size
        direction = -normal @ inverse
        scale = np.linalg.norm(direction)
        ray = tuple(direction / scale)
        origin = (grid[j0:j1, i0:i1] + 4.*normal - p) @ inverse
        for jj, row in enumerate(origin, j0):
            for ii, here in enumerate(row, i0):
                dist = scan.ray_cast(here, ray)[3]
                if dist is not None:
                    rise[jj, ii] = max(rise[jj, ii], 4. - dist/scale - .114)
    # Limit the displacement to the lower 35 cm of a ledge. Let high
    # faces break the flow without extending it onto adjacent dry ground.
    rise = np.minimum(rise, .353)
    local = .72*rise
    for axis in (0, 1):
        local += .07*(np.roll(rise, -1, axis) + np.roll(rise, 1, axis))
    adjustment = np.minimum(rise, local)
    attr = mesh.attributes.new(RELIEF, 'FLOAT', 'POINT')
    attr.data.foreach_set('value', adjustment.ravel())
    mesh.update()


def _channels(scene, added):
    _support(scene, added)
    t = scene.objects[runoff.LAYER].modifiers[0].node_group
    move = next(n for n in t.nodes if n.bl_idname == 'GeometryNodeSetPosition')
    elevate = _source(move.inputs['Offset']).node
    assert elevate.operation == 'SCALE'
    deep = _source(elevate.inputs[3])
    h = node(t, 'GeometryNodeInputNamedAttribute', -2310, -1331, data_type='FLOAT')
    connect(t, h, 'Name', RELIEF)
    # Maintain the dry reference and airborne tips. Only shallow, falling
    # water needs extra support where it meets the new local rock relief.
    edge = smooth(t, deep, .005, .107, x=-2310, y=-904)
    water = next(n for n in t.nodes if n.bl_idname == 'GeometryNodeStoreNamedAttribute'
                 and n.inputs['Name'].default_value == runoff.FIELD)
    components = _source(water.inputs['Value']).node
    state = _source(components.inputs[2])
    ebb = smooth(t, state, .656, .386, x=-2303, y=-1644)
    active = _times(t, edge, ebb, -2062, -1303)
    stand = _times(t, h.outputs['Attribute'], active, -1812, -1213)
    sheet = calc(t, 'MINIMUM', deep, .164, x=-2054, y=-642)
    base = _plus(t, stand, sheet, -1807, -919)
    lift = calc(t, 'MAXIMUM', deep, base, x=-1578, y=-679)
    lift.node.label = 'Wash over the new ledges'
    connect(t, elevate, 3, lift)


def apply(sc):
    """Fit the western stonework once, after the terrain and runoff passes."""
    ob = sc.objects[FIELD]
    if PATCH in ob:
        verify(sc)
        return ob
    extra = _armour(sc)
    _runnels(sc)
    _trails(sc)
    _joint_faces(sc)
    _channels(sc, extra)
    ob[PATCH] = VERSION
    print('SUTRO  Western tramway •', len(extra[0]), 'stones fitted to the toe', flush=True)
    verify(sc)
    return ob


def verify(sc):
    """Check the fitted stones and the reach of the packed wash after opening."""
    ob = sc.objects[FIELD]
    assert ob[PATCH] == VERSION
    start, count = ob[FIRST], ob[COUNT]
    extra = [q[start:start+count] for q in pack._field(ob.data)]
    xyz, idx, scales, angles = extra
    x, y, z = xyz.T
    assert start > 0 and len(xyz) == count and count > 100
    assert np.all((x > -24.35) & (x < -12.83) & (y > -8.74) & (y < 43.83))
    assert np.all((z > .0) & (z < 4.1))
    assert np.all((scales > .0) & np.isfinite(scales)) and np.all(np.isfinite(angles))
    assert np.all((idx >= 0) & (idx < len(bpy.data.collections[SCANS].objects)))
    assert _digest(extra) == ob[FINGERPRINT]
    for name in (RIM, DRAIN, FALL, AFTER, JOINTS):
        tree = bpy.data.node_groups[name]
        assert tree.users and all(link.is_valid for link in tree.links), name
    for material in runoff._rock_materials(sc):
        t = material.node_tree
        assert all(link.is_valid for link in t.links), material.name
        rain = next(n for n in t.nodes if n.type == 'GROUP' and n.node_tree.name == AFTER)
        assert all(rain.outputs[i].is_linked for i in range(4)), material.name

    water = sc.objects[runoff.LAYER]
    assert all(link.is_valid for link in water.modifiers[0].node_group.links)
    assert all(link.is_valid for link in water.data.materials[0].node_tree.links)
    lift = np.empty(len(water.data.vertices), 'f')
    water.data.attributes[RELIEF].data.foreach_get('value', lift)
    assert 0. <= lift.min() and .149 < lift.max() < .354
    affected = pack._read(water.data.vertices, 'co')[lift > .0]
    assert 100 < len(affected) < 8000
    x, y, _ = affected.T
    assert np.all((x > -27.2) & (x < -11.1) & (y > -9.) & (y < 45.2))
