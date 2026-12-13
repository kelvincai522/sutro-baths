"""Split stock and a working heap in the south yard, in survey metres.

The Cliff House view shows short pale lengths in disarray and, in front,
a much darker heap. Its contents are uncertain. The lump sizes here are
guided by the load in the barrow. Neither pile needs a playback simulation.
"""
from math import atan2, cos, exp, floor, hypot, pi, sin, sqrt
from random import Random

import numpy as np


TIMBER = 'Short lengths of split timber'
HEAP = 'Yard stores • dark stock and fines'
DECK = 6.012
RAIL = 6.213
GRAIN = 'Split faces • fresh wood and weathered bark'
CLEFT = 'Cut, bark and exposure'
FUEL = 'Lumps and fines • beside the barrow'
FLECK = 'Fracture and dust'


def _minimum(lines, limit):
    """Minimise max(h - slope * x) by intersecting its supporting lines."""
    left = max(lines, key=lambda p: p[1] + limit*p[0])
    right = max(lines, key=lambda p: p[1] - limit*p[0])
    if left[0] <= 0.:
        return -limit
    if right[0] >= 0.:
        return limit
    while True:
        a = (left[1]-right[1])/(left[0]-right[0])
        x, h = max(lines, key=lambda p: p[1] - a*p[0])
        if h-a*x < left[1]-a*left[0]+1.e-9 or abs(x) < 1.e-10:
            return a
        if x > 0.:
            left = x, h
        else:
            right = x, h


def _rest(points, pitch=.764, roll=.714):
    """Tightest supporting plane over a set of vertical clearance tests.

    Pair any two constraints straddling the centre to bound the height
    on the transverse axis. Minimise first on that axis and then along
    the billet. A minimum at an angle stop would require a prop.
    """
    line = [(y, h-pitch*abs(x)) for x, y, h in points]
    left = [(x, y, h) for x, y, h in points if x < 0.]
    for x, y, h in points:
        if x > 0.:
            for j, k, w in left:
                f = x/(x-j)
                line.append((y+f*(k-y), h+f*(w-h)))
    t = _minimum(line, roll)
    axis = [(x, h-t*y) for x, y, h in points]
    s = _minimum(axis, pitch)
    if abs(s) >= pitch-.0001 or abs(t) >= roll-.0001:
        return
    return max(h-s*x for x, h in axis), s, t


def _ribs(points):
    # Each adjacent pair of vertices runs the length of a split log.
    edges = []
    for i, (x, y, z) in enumerate(points):
        for j in ([i-1] if i % 2 else []) + ([i-2] if i >= 2 else []):
            xx, yy, zz = points[j]
            edges.append((x, y, z, xx-x, yy-y, zz-z))
    return edges


class _Split:
    """A succession of long facets running from one uneven saw cut to the other."""
    def __init__(self, rng, x, y, angle, length, width, height, base=False):
        u = rng.uniform
        self.x, self.y = x, y
        self.c, self.s = cos(angle), sin(angle)
        self.length, self.width, self.height = length, width, height
        # The two chains have a common plan. The cut ends can be oblique
        # and chipped while each long facet still has a planar bearing face.
        rough = .009 if base else min(length*.121, u(.013, .045))
        wave = [u(-rough, rough) for i in range(2)]
        shape = [-.5, u(-.39, -.19), u(-.10, .10), u(.19, .39), .5]
        low = [u(.065, .355), .0, .0, .0, u(.071, .398)]
        top = [u(.51, .91), u(.794, 1.), u(.937, 1.09), u(.794, 1.), u(.51, .91)]
        if not base and rng.random() < .664:
            # A wedge split off towards the sapwood.
            top = [u(.261, .465), u(.416, .718), u(.697, .962), u(.911, 1.126), u(.626, 1.034)]
            if rng.random() < .5:
                top.reverse()
        self.rows = []
        self.foot = []
        self.local = []
        for v, b, h in zip(shape, low, top):
            start = -.5*length + 2.*v*wave[0] + u(-rough, rough)
            end = .5*length + 2.*v*wave[1] + u(-rough, rough)
            v *= width
            b *= height
            h = max(b+min(.018, .116*height), h*height)
            self.rows.append((v, start, end, b, h))
            for a in (start, end):
                self.local.append((a, v, b, h))
                self.foot.append((x+self.c*a-self.s*v, y+self.s*a+self.c*v, b))
        xx, yy, _ = zip(*self.foot)
        self.bounds = min(xx), min(yy), max(xx), max(yy)
        # First moments of area times thickness. The integrands over
        # each strip are cubic, so two Gaussian samples suffice.
        mass = mx = my = 0.
        for row, nxt in zip(self.rows, self.rows[1:]):
            for fraction in (.211324865405, .788675134595):
                y, a, b, low, high = (j+(k-j)*fraction for j, k in zip(row, nxt))
                weight = (nxt[0]-row[0])*(b-a)*(high-low)
                mass += weight
                mx += weight*(a+b)*.5
                my += weight*y
        self.cx, self.cy = mx/mass, my/mass
        self.lower = _ribs(self.foot)
        self.z = self.pitch = self.roll = 0.

    def place(self, z, pitch, roll):
        self.z, self.pitch, self.roll = z, pitch, roll
        self.cap = [(x, y, z+a*pitch+v*roll+h)
                    for (x, y, _), (a, v, b, h) in zip(self.foot, self.local)]
        self.upper = _ribs(self.cap)
        self.high = max(p[2] for p in self.cap)

    def axes(self, x, y):
        x -= self.x
        y -= self.y
        return self.c*x+self.s*y, self.c*y-self.s*x

    def profile(self, a, v, side):
        # Interpolate a long facet, including its two end limits.
        if v < self.rows[0][0] or v > self.rows[-1][0]:
            return
        q = self.rows[0]
        for r in self.rows[1:]:
            if v <= r[0]:
                t = (v-q[0])/(r[0]-q[0])
                if q[1]+t*(r[1]-q[1]) <= a <= q[2]+t*(r[2]-q[2]):
                    return q[side]+t*(r[side]-q[side])
                return
            q = r

    def clearance(self, under, points):
        # For two projected planar facets the worst separation occurs
        # at a vertex or at an intersection of two edges.
        for (x, y, b), (a, v, _, _) in zip(self.foot, self.local):
            j, k = under.axes(x, y)
            top = under.profile(j, k, 4)
            if top is not None:
                points.append((a, v, under.z+j*under.pitch+k*under.roll+top-b))
        for x, y, z in under.cap:
            a, v = self.axes(x, y)
            b = self.profile(a, v, 3)
            if b is not None:
                points.append((a, v, z-b))
        for x, y, z, dx, dy, dz in self.lower:
            for i, j, k, di, dj, dk in under.upper:
                det = dx*dj-dy*di
                if abs(det) < 1.e-11:
                    continue
                t = ((i-x)*dj-(j-y)*di)/det
                if 0. < t < 1.:
                    f = ((i-x)*dy-(j-y)*dx)/det
                    if 0. < f < 1.:
                        a, v = self.axes(x+t*dx, y+t*dy)
                        points.append((a, v, k+f*dk-z-t*dz))


def _bays(piece):
    x0, y0, x1, y1 = piece.bounds
    for i in range(floor(x0*2.), floor(x1*2.)+1):
        for j in range(floor(y0*2.), floor(y1*2.)+1):
            yield i, j


def _seat(piece, bins, ceiling):
    # Sweep down from the exposed lengths. Once the highest remaining
    # billet is below the support envelope it can have no effect.
    near = set()
    for key in _bays(piece):
        near.update(bins.get(key, ()))
    x0, y0, x1, y1 = piece.bounds
    contacts = [(a, v, DECK-b) for a, v, b, _ in piece.local]
    cx, cy = piece.cx, piece.cy
    rise = max(.764*abs(a-cx)+.714*abs(v-cy) for a, v, h in contacts)
    ceiling += .764*abs(cx)+.714*abs(cy)
    bound = DECK-rise
    for q in sorted(near, key=lambda q: (-q.high, q.index)):
        if q.high+rise < bound:
            break
        a, b, c, d = q.bounds
        if x1 <= a or x0 >= c or y1 <= b or y0 >= d:
            continue
        n = len(contacts)
        piece.clearance(q, contacts)
        for a, v, h in contacts[n:]:
            bound = max(bound, h-.764*abs(a-cx)-.714*abs(v-cy))
        if bound > ceiling:
            return
    # A lower test cannot win anywhere within the allowed angular
    # range if a neighbouring point stands above both limiting slopes.
    active = []
    for a, v, h in sorted(contacts, key=lambda p: -p[2]):
        a -= cx
        v -= cy
        if h+.764*abs(a)+.714*abs(v) >= bound and not any(
                k-h > .764*abs(i-a)+.714*abs(j-v) for i, j, k in active):
            active.append((a, v, h))
    pose = _rest(active)
    if pose is None:
        return
    z, p, r = pose
    angles = sorted(atan2(v, a) for a, v, h in active if z+p*a+r*v-h < 1.e-7)
    if not angles or max(b-a for a, b in zip(angles, angles[1:]+[angles[0]+2.*pi])) > pi-.009:
        return
    return z-cx*p-cy*r, p, r


def _ridge(x, y):
    # The highest shoulder is well back from the shovelling lane.
    dx = max(.0, abs(x+2.71+.24*(y+34.76))-.641)
    dy = y+34.76
    dy = max(.0, abs(dy)-.264)*(1.472 if dy > 0. else 1.041)
    return (9.496 - sqrt((.892*dx)**2 + dy*dy + .036)
            + .128*sin(2.47*x-1.271*y) + .104*sin(1.593*y+3.633*x))


def _wood():
    rng = Random(152291)
    u = rng.uniform
    billets, bins = [], {}

    def put(piece, pose):
        piece.place(*pose)
        piece.index = len(billets)
        billets.append(piece)
        for key in _bays(piece):
            bins.setdefault(key, []).append(piece)

    # The first lengths bear directly on the six original sleepers.
    sleepers = []
    for i in range(3):
        x = -4.716+2.09*i
        y = -34.92-.316*i
        sleepers.extend((x+j, y-.674) for j in (-.92, .92))
        edge = y-2.959
        while edge < y+1.48:
            w = min(u(.156, .245), y+1.61-edge)
            part = _Split(rng, x+u(-.021, .021), edge+.5*w, 0., u(1.884, 1.987),
                          w-.005, u(.117, .181), True)
            put(part, (RAIL, 0., 0.))
            edge += w

    def crosses_sleeper(part, pose):
        x0, y0, x1, y1 = part.bounds
        z, p, r = pose
        return (min(z+v*p+w*r+b for v, w, b, h in part.local) < RAIL and
                any(x0 < a+.099 and x1 > a-.099 and y0 < b+2.305 and y1 > b-2.305
                    for a, b in sleepers))

    # Random deliveries settle on the existing stack. Short pieces nest
    # between the longer billets. Only keep positions stable under gravity.
    for level in np.arange(6.50, 9.80, .185):
        for i in range(736):
            x = u(-5.78, .412)
            y = u(-37.81, -33.06)-.132*(x+4.716)
            goal = _ridge(x, y)
            if goal < level-.242:
                continue
            ang = u(-.36, pi-.36) if rng.random() < .632 else u(.79, 1.468)
            length = u(.318, .781) if rng.random() < .926 else u(.783, 1.151)
            part = _Split(rng, x, y, ang, length, u(.138, .242), u(.117, .203))
            x0, y0, x1, y1 = part.bounds
            if (x0 < -5.846 or x1 > .523 or y0 < -37.97-.126*(x+4.716)
                    or y1 > -33.021-.123*(x+4.716)):
                continue
            pose = _seat(part, bins, min(level+.151, goal+.173)-part.height)
            if not pose:
                continue
            z, p, r = pose
            if z+part.height > min(level+.151, goal+.173):
                continue
            if any(z+v*p+w*r+h > _ridge(xx, yy)+.396
                   for (xx, yy, _), (v, w, b, h) in zip(part.foot, part.local)):
                continue
            if not crosses_sleeper(part, pose):
                put(part, pose)

    # A few slipped billets and axe chips below the front sleepers.
    for i in range(88):
        x = u(-5.64, -1.378)
        y = u(-38.61, -37.76)-.108*(x+4.716)
        if i < 27:
            size = u(.353, .769), u(.114, .197), u(.092, .173)
        else:
            size = u(.067, .342), u(.019, .074), u(.008, .053)
        part = _Split(rng, x, y, u(-pi, pi), *size)
        x0, y0, x1, y1 = part.bounds
        if x0 < -5.819 or x1 > -1.346 or y0 < -38.957:
            continue
        pose = _seat(part, bins, DECK+.485)
        if pose and pose[0] < DECK+.485 and not crosses_sleeper(part, pose):
            put(part, pose)
    return billets


def _mesh(me, xyz, faces, indices=None):
    # Preserve the timber object and mesh IDs. The new facets already
    # include the bevels and the waney edges of each piece.
    import itertools
    me.clear_geometry()
    me.vertices.add(len(xyz))
    me.vertices.foreach_set('co', np.ascontiguousarray(xyz, 'f').ravel())
    sizes = np.fromiter(map(len, faces), 'i', len(faces))
    start = np.cumsum(sizes, dtype='i')-sizes
    index = np.fromiter(itertools.chain.from_iterable(faces), 'i', int(sizes.sum()))
    me.loops.add(len(index))
    me.loops.foreach_set('vertex_index', index)
    me.polygons.add(len(faces))
    me.polygons.foreach_set('loop_start', start)
    me.polygons.foreach_set('use_smooth', np.zeros(len(faces), bool))
    if indices is not None:
        me.polygons.foreach_set('material_index', np.asarray(indices, 'i'))
    me.update()


def _vector(me, field, domain, values):
    attr = me.attributes.new(field, 'FLOAT_VECTOR', domain)
    attr.data.foreach_set('vector', np.ascontiguousarray(values, 'f').ravel())


def _stack(ob, billets):
    me = ob.data
    rng = Random(610087)
    u = rng.uniform
    xyz, faces, uv, section, mask, slots = [], [], [], [], [], []
    for part in billets:
        i = len(xyz)
        material = rng.randrange(len(me.materials))
        bark = rng.choice((0, 0, 1, 1, 1, 1, -1, -1, -1, -1))
        exposure = u(.838, 1.193) if rng.random() < .925 else u(.446, .695)
        # Each cut takes its own part of the existing redwood scan.
        # The V direction of that photograph follows the fibres.
        off_u, off_v = u(0., 1.), u(0., 1.)
        across, along = u(.382, .667), u(.424, .746)
        core_y, core_z = u(-.223, .224), u(-.104, .212)
        for (x, y, _), (a, v, b, h) in zip(part.foot, part.local):
            for z in (b, h):
                xyz.append((x, y, part.z+a*part.pitch+v*part.roll+z))
                section.append((a, v+core_y, z-core_z))

        def facet(ids, cut=0., rind=0., side=False):
            faces.append(tuple(i+j for j in ids))
            slots.append(material)
            mask.append((cut, rind, exposure*u(.934, 1.079)))
            for j in ids:
                a, v, z = section[i+j]
                uv.append((off_u+across*(z if side else v), off_v+along*(z if cut else a)))

        n = len(part.rows)-1
        for k in range(n):
            a = 4*k
            rim = (k == 0 and bark < 0) or (k == n-1 and bark > 0)
            facet((a, a+4, a+6, a+2), rind=u(.546, .982) if rim else 0.)
            facet((a+1, a+3, a+7, a+5), rind=u(.439, .838) if rim else 0.)
            facet((a, a+1, a+5, a+4), cut=1.)
            facet((a+2, a+6, a+7, a+3), cut=1.)
        facet((0, 2, 3, 1), rind=1. if bark < 0 else 0., side=True)
        a = 4*n
        facet((a, a+1, a+3, a+2), rind=1. if bark > 0 else 0., side=True)

    for mod in list(ob.modifiers):
        if mod.type in ('BEVEL', 'WEIGHTED_NORMAL'):
            ob.modifiers.remove(mod)
    _mesh(me, xyz, faces, slots)
    layer = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap', do_init=False)
    layer.data.foreach_set('uv', np.asarray(uv, 'f').ravel())
    _vector(me, CLEFT, 'FACE', mask)
    _vector(me, 'Growth rings', 'POINT', section)
    me.update()


def _grain(me):
    import bpy
    from outcrop import (node, connect, calc, rgb, bsdf, smooth, split, bump)
    t = bpy.data.node_groups.new(GRAIN, 'ShaderNodeTree')
    t.interface.new_socket(name='Fresh split', in_out='INPUT', socket_type='NodeSocketColor')
    t.interface.new_socket(name='Surface', in_out='OUTPUT', socket_type='NodeSocketShader')
    inlet = node(t, 'NodeGroupInput', -1160, 1310)
    outlet = node(t, 'NodeGroupOutput', 1220, 374)
    wood = bpy.data.materials['Bare redwood']
    grain = next(n.image for n in wood.node_tree.nodes if n.type == 'TEX_IMAGE'
                 and n.image and 'Diffuse' in n.image.name)
    uv = node(t, 'ShaderNodeUVMap', -2740, 235, uv_map='UVMap')
    image = node(t, 'ShaderNodeTexImage', -2450, 276, image=grain)
    connect(t, image, 'Vector', uv)
    grey = node(t, 'ShaderNodeRGBToBW', -2112, 271)
    connect(t, grey, 0, image)
    face = node(t, 'ShaderNodeAttribute', -2571, 1053, attribute_name=CLEFT)
    cut, bark, exposure = split(t, face.outputs['Vector'], -2311, 1035)
    stripe = smooth(t, grey, .022, .296, .472, 1.743, -1651, 711)
    chip = smooth(t, grey, .101, .334, 1., .134, -1651, 219)
    rind = calc(t, 'MULTIPLY', chip, bark, x=-1259, y=322)
    # Growth rings live in the local section of the log, separate from
    # the long grain and centred on an imperfect split from the heart.
    p = node(t, 'ShaderNodeAttribute', -2493, -538, attribute_name='Growth rings')
    section = node(t, 'ShaderNodeTexWave', -2188, -507, wave_type='RINGS', rings_direction='X')
    connect(t, section, 'Vector', p.outputs['Vector'])
    for k, v in (('Scale', 13.76), ('Distortion', 2.244), ('Detail', 2.62)):
        connect(t, section, k, v)
    rings = calc(t, 'MULTIPLY_ADD', section.outputs['Fac'], .233, .879, x=-1793, y=-425)
    surface = rgb(t, 'MIX', stripe, rings, cut, -981, 489)
    tint = rgb(t, 'MULTIPLY', inlet, surface, 1., -679, 876)
    colour = rgb(t, 'MULTIPLY', tint, exposure, 1., -407, 829)
    colour = rgb(t, 'MULTIPLY', colour, (.157, .182, .212), rind, -123, 754)
    relief = rgb(t, 'MIX', grey, rings, cut, -838, -157)
    rough = calc(t, 'MULTIPLY_ADD', rind, .193, .683, x=-227, y=293)
    norm = bump(t, relief, .0067, .477, -137, -283)
    shader = bsdf(t, colour, rough, spec=.367, normal=norm, x=457, y=498)
    connect(t, outlet, 0, shader)

    # These six finishes are private to the old timber mesh. Retain the
    # original colour choices, material slots and their maritime haze.
    air = None
    for m in me.materials:
        assert m.name.startswith('Cut stock ') and m.users == 1
        tr = m.node_tree
        output = next(n for n in tr.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
        mist = next(n for n in tr.nodes if n.type == 'GROUP' and n.node_tree.name.startswith('Maritime air'))
        air = mist.node_tree
        for n in list(tr.nodes):
            if n != output and n != mist:
                tr.nodes.remove(n)
        treatment = node(tr, 'ShaderNodeGroup', mist.location.x-340, mist.location.y, node_tree=t)
        treatment.inputs[0].default_value = m.diffuse_color
        connect(tr, mist, 0, treatment)
    return air


# A cut into the northeast face leaves the wheel and shafts of the barrow
# clear. The western toe meets the existing bank above the deck.
_CX, _CY = -8.07, -42.59


def _toe(a):
    c, s = cos(a), sin(a)
    rx = 3.05 if c > 0. else 2.578
    ry = 4.03 if s > 0. else 3.702
    wobble = .992+.041*sin(3*a+2.)+.035*sin(5*a-.5)+.024*cos(11*a+1.)+.009*sin(18*a)
    r = wobble/hypot(c/rx, s/ry)
    r += .597*exp(-((a+.731)/.364)**2)
    return r - .953*exp(-((a-1.04)/.543)**2) - .258*exp(-((a-.393)/.287)**2)


def _fines(rng, xyz, faces, shade):
    """An uneven foot and a few broad creases from sliding down the face."""
    u = rng.uniform
    xyz.append((_CX-.482, _CY+.821, DECK+2.654))
    last = [0]
    rings = 42
    for k in range(1, rings+1):
        count = 6*k
        row = []
        for j in range(count):
            a = (2.*pi*(j+u(-.154, .154))/count+pi) % (2.*pi)-pi
            f = (k+u(-.216, .216))/rings if k < rings else 1.
            radius = f*_toe(a)
            x, y = radius*cos(a)-.482*(1.-f), radius*sin(a)+.821*(1.-f)
            crease = ( .111*sin(1.54*x-.81*y+1.19) + .085*sin(2.78*x+1.574*y)
                      + .061*cos(4.461*y-2.225*x) + .029*cos(8.12*x+4.618*y))
            shoulder = (.377*exp(-((x-1.14)**2/.85+(y+1.48)**2/1.42))
                        + .209*exp(-((x+.86)**2/.64+(y+.22)**2/.79)))
            h = 2.654*(1.-f) + (crease+shoulder)*sin(pi*f) + u(-.034, .041)
            row.append(len(xyz))
            xyz.append((_CX+x, _CY+y, DECK+(max(.022, h) if k < rings else 0.)))
        if len(last) == 1:
            for j in range(count):
                faces.append((last[0], row[j], row[(j+1) % count]))
        else:
            # Join the rings with increasing vertex count so that the
            # fractured facets stay about the same size towards the crest.
            i, j = 0, 0
            m = len(last)
            while i < m or j < count:
                first = last[i % m], row[j % count]
                if i == m or (j < count and (j+.5)*m < (i+.5)*count):
                    j += 1
                    faces.append((*first, row[j % count]))
                else:
                    i += 1
                    faces.append((*first, last[i % m]))
        last = row
    shade.extend((u(.897, 1.304), u(.0, .224), u(.34, .688)) for face in faces)

    # Index the actual top triangles for the contact of each loose lump.
    cells = {}
    for a, b, c in faces:
        x, y, z = xyz[a]
        dx, dy, dz = (v-w for v, w in zip(xyz[b], xyz[a]))
        hx, hy, hz = (v-w for v, w in zip(xyz[c], xyz[a]))
        det = dx*hy-dy*hx
        assert det > 0.
        data = x, y, z, dx, dy, dz, hx, hy, hz, det
        for i in range(floor(4*(x+min(.0, dx, hx))), floor(4*(x+max(.0, dx, hx)))+1):
            for j in range(floor(4*(y+min(.0, dy, hy))), floor(4*(y+max(.0, dy, hy)))+1):
                cells.setdefault((i, j), []).append(data)

    def hit(px, py):
        for x, y, z, dx, dy, dz, hx, hy, hz, det in cells.get((floor(px*4), floor(py*4)), ()):
            f = ((px-x)*hy-(py-y)*hx)/det
            g = ((py-y)*dx-(px-x)*dy)/det
            if f >= .0 and g >= .0 and f+g <= 1.:
                return z+f*dz+g*hz, (dz*hy-dy*hz)/det, (dx*hz-dz*hx)/det

    i = len(xyz)
    xyz.append((_CX, _CY, DECK+.006))
    for j, v in enumerate(last):
        faces.append((i, v, last[j-1]))
        shade.append((.68, .0, .63))
    return hit


def _scraps(hit, xyz, faces, shade):
    # The panorama shows isolated pale marks and thin splinters on the
    # darker slope. Let the ends sink into the material independently.
    rng = Random(390717)
    u = rng.uniform
    footprints = []

    def chip(x, y, a, length, width, light):
        c, s = cos(a), sin(a)
        reach = .478*length
        low = hit(x-reach*c, y-reach*s)
        high = hit(x+reach*c, y+reach*s)
        middle = hit(x, y)
        if not low or not high or not middle or middle[0] < DECK+.214:
            return
        if any(hypot(x-i, y-j) < .55*(length+size) for i, j, _, _, size, _ in footprints):
            return
        footprints.append((x, y, c, s, length, width))
        z, sx, sy = middle
        pitch = (high[0]-low[0])/(2.*reach)
        roll = min(.71, max(-.71, sy*c-sx*s))
        height = u(.013, .024)+width*.41
        outline = [(-.5, -.287), (u(-.31, .28), -.5), (.50, u(-.43, .09)),
                   (.41, .376), (-.29, .48), (-.449, .207)]
        start = len(xyz)
        for t, b in outline:
            dx, dy = t*length, b*width
            plane = z+pitch*dx+roll*dy
            for offset in (-height*.75, height*u(.68, .96)):
                xyz.append((x+c*dx-s*dy, y+s*dx+c*dy, plane+offset))
        for j in range(6):
            i, k = start+2*j, start+2*((j+1) % 6)
            faces.append((i, k, k+1, i+1))
            shade.append((light*u(.39, .96), .219, 2.))
        faces.extend((tuple(range(start+1, start+12, 2)), tuple(range(start+10, start-1, -2))))
        shade.extend(((light, .194, 2.), (light*.462, .192, 2.)))

    chip(-9.443, -42.571, .187, .279, .083, .817)
    chip(-9.152, -42.363, -.124, .152, .098, .733)
    chip(-8.691, -42.069, -.614, .141, .079, .437)
    chip(-6.932, -43.926, -.732, .319, .067, .552)
    for _ in range(102):
        chip(u(-9.635, -5.47), u(-45.968, -41.89), u(-pi, pi),
             u(.061, .223), u(.012, .035), u(.153, .448))
    return footprints


def _heap():
    rng = Random(140538)
    u = rng.uniform
    xyz, faces, shade = [], [], []
    hit = _fines(rng, xyz, faces, shade)
    scraps = _scraps(hit, xyz, faces, shade)
    occupied = {}

    def room(x, y, r):
        east = -4.782+min(.973, max(.0, -43.638-y)*1.44)
        if not (-10.819+r < x < east-r and -46.63+r < y < -38.347-r):
            return False
        # Footprint of the loaded barrow, including the splayed handles.
        dx, dy = x+5.89, y+40.08
        a = .7391*dx-.6736*dy
        b = .6736*dx+.7391*dy
        return hypot(max(.0, -.934-a, a-1.58), b) > .654+r

    def lump(x, y, r, floor_litter):
        if not room(x, y, r):
            return False
        q = hit(x, y)
        if floor_litter != (q is None):
            return False
        z, sx, sy = q if q is not None else (DECK, .0, .0)
        key = floor(3.*x), floor(3.*y)
        for i in range(key[0]-1, key[0]+2):
            for j in range(key[1]-1, key[1]+2):
                for xx, yy, rr in occupied.get((i, j), ()):
                    if (x-xx)**2+(y-yy)**2 < (1.018*(r+rr))**2:
                        return False
        if not floor_litter:
            for xx, yy, c, s, length, width in scraps:
                if (abs(c*(x-xx)+s*(y-yy)) < .5*length+1.02*r
                        and abs(c*(y-yy)-s*(x-xx)) < .5*width+1.02*r):
                    return False
        occupied.setdefault(key, []).append((x, y, r))

        # A low cleavage plane, a broken rim and a tilted fresh fracture.
        # The core is embedded in the fines. Spilt pieces sit flat on the deck.
        div = max(1., hypot(sx, sy)/.913)
        sx, sy = sx/div, sy/div
        n = 4 if r < .024 else rng.choice((4, 5, 5, 5, 6, 6))
        az = u(-pi, pi)
        c, s = cos(az), sin(az)
        b = r*u(.437, .936)
        lip = r*u(.336, .842) if r > .021 else r*u(.154, .36)
        value = u(.577, 1.346) if rng.random() < .962 else u(1.593, 2.766)
        if rng.random() < .0024:
            value = u(4.734, 8.381)
        wet = u(.314, .937)
        ash = u(.068, .85)
        bottom = len(xyz)
        for j in range(n):
            angle = 2.*pi*(j+u(-.148, .148))/n
            a = r*cos(angle)*u(.76, 1.)
            v = b*sin(angle)*u(.71, 1.)
            dx, dy = a*c-v*s, a*s+v*c
            foot_z = z if floor_litter else max(DECK, z+sx*dx+sy*dy-.397*r)
            xyz.append((x+dx, y+dy, foot_z))
            scale = u(.513, 1.017)
            top = max(foot_z+.116*r, z+(sx*dx+sy*dy)*scale+lip*u(.553, 1.))
            xyz.append((x+scale*dx, y+scale*dy, top))
        crown = len(xyz)
        xyz.append((x, y, z+lip*u(.817, 1.226)))
        for j in range(n):
            a = bottom+2*j
            d = bottom+2*((j+1) % n)
            faces.append((a, d, d+1, a+1))
            shade.append((value*u(.766, 1.078), wet*.78, ash))
            faces.append((a+1, d+1, crown))
            shade.append((value*u(.874, 1.218), wet, ash))
        foot = len(xyz)
        xyz.append((x, y, max(DECK, z-.436*r)))
        for j in range(n):
            faces.append((foot, bottom+2*((j+1) % n), bottom+2*j))
            shade.append((value*.68, wet*.73, ash))
        return True

    count = 0
    for tries, low, high in ((1687, .048, .106), (6398, .018, .062)):
        for i in range(tries):
            x, y = u(-10.732, -4.841), u(-46.478, -38.534)
            count += lump(x, y, u(low, high), False)
    for i in range(843):
        a = u(-pi, pi)
        d = _toe(a)+.018+(.663+.271*sin(3.44*a+.648)+.184*sin(8.434*a))*rng.random()**2.437
        x, y = _CX+d*cos(a), _CY+d*sin(a)
        count += lump(x, y, u(.013, .066), True)
    # Short runs of fines where the face has been disturbed.
    for a0 in (-1.238, -.954, -.582, -.391):
        for _ in range(136):
            a = a0 + rng.gauss(.0, .094)
            d = _toe(a)+.014+.537*rng.random()**2.238
            count += lump(_CX+d*cos(a), _CY+d*sin(a), u(.008, .024), True)
    return xyz, faces, shade, count


def _dark(air):
    from outcrop import (mat, node, connect, calc, rgb, bsdf, smooth, split,
                         bump, noise, geom, finish)
    material, t = mat(FUEL, '#36312b')
    v, _ = geom(t)
    attr = node(t, 'ShaderNodeAttribute', -3019, 1342, attribute_name=FLECK)
    value, fresh, ash = split(t, attr.outputs['Vector'], -2590, 1242)
    coarse = noise(t, v, 1.26, 4.017, .652, -2952, 759)
    fines = noise(t, v, 27.07, 3.142, .728, -2940, 224)
    grit = node(t, 'ShaderNodeTexVoronoi', -2726, -429, feature='DISTANCE_TO_EDGE')
    connect(t, grit, 'Vector', v)
    connect(t, grit, 'Scale', 17.88)
    seam = smooth(t, grit, .012, .149, .548, 1.163, -2097, -197)
    mottling = smooth(t, coarse, .195, .754, .556, 1.458, -2191, 872)
    dust = calc(t, 'MULTIPLY_ADD', coarse, .163, ash, x=-1824, y=1255)
    colour = rgb(t, 'MIX', '#161c24', '#433d36', dust, -1518, 1284, True)
    flecks = calc(t, 'MULTIPLY_ADD', fines, 2.224, -.091, x=-1582, y=252)
    brash = calc(t, 'MULTIPLY', seam, flecks, x=-1215, y=30)
    patch = calc(t, 'MULTIPLY', value, mottling, x=-1190, y=877)
    colour = rgb(t, 'MULTIPLY', colour, patch, 1., -821, 1230)
    colour = rgb(t, 'MULTIPLY', colour, brash, .791, -528, 1018)
    scrap = smooth(t, ash, 1.04, 1.76, .0, 1., -1591, 1712)
    sliver = rgb(t, 'MULTIPLY', '#bfac8a', patch, 1., -978, 1644)
    colour = rgb(t, 'MIX', colour, sliver, scrap, -280, 1354)
    rough = calc(t, 'MULTIPLY_ADD', fresh, -.437, .812, x=-752, y=549)
    relief = bump(t, brash, .0091, .463, -607, -81)
    shader = bsdf(t, colour, rough, spec=.399, normal=relief, x=-86, y=621)
    haze = node(t, 'ShaderNodeGroup', 354, 626, node_tree=air)
    connect(t, haze, 0, shader)
    finish(t, haze, x=671, y=637)
    return material


def apply(sc):
    """Replace only the split stock, then add the foreground heap to its collection."""
    import bpy
    if HEAP in sc.objects:
        return verify(sc)
    ob = sc.objects[TIMBER]
    assert ob.data.users == 1 and len(ob.data.materials) == 6
    billets = _wood()
    _stack(ob, billets)
    air = _grain(ob.data)
    xyz, faces, shades, count = _heap()
    me = bpy.data.meshes.new(HEAP)
    _mesh(me, xyz, faces)
    _vector(me, FLECK, 'FACE', shades)
    me.materials.append(_dark(air))
    me.update()
    heap = bpy.data.objects.new(HEAP, me)
    ob.users_collection[0].objects.link(heap)
    print('South yard • %d split lengths and %d loose lumps' % (len(billets), count))


def verify(sc):
    """Check the packed scene without re-running the placement solver."""
    import bpy
    wood, heap = sc.objects[TIMBER], sc.objects[HEAP]
    assert set(wood.users_collection).intersection(heap.users_collection)
    assert not heap.modifiers and not wood.modifiers
    m = wood.data
    assert 500*20 < len(m.vertices) < 1600*20
    assert len(m.polygons)*20 == len(m.vertices)*18
    assert m.uv_layers.get('UVMap') and 'Growth rings' in m.attributes
    assert len(m.materials) == 6 and heap.data.materials[0].name == FUEL
    assert len(heap.data.vertices) > 20000 and len(heap.data.polygons) > 28000
    group = bpy.data.node_groups[GRAIN]
    assert group.users == 6
    assert all(any(n.type == 'GROUP' and n.node_tree == group for n in mat.node_tree.nodes)
               for mat in m.materials)
    assert any(n.type == 'TEX_IMAGE' and n.image and n.image.packed_file for n in group.nodes)
    for data, name in ((wood.data, CLEFT), (heap.data, FLECK)):
        assert len(data.attributes[name].data) == len(data.polygons)
        for material in data.materials:
            t = material.node_tree
            output = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
            mist = output.inputs['Surface'].links[0].from_node
            assert mist.type == 'GROUP' and mist.node_tree.name.startswith('Maritime air')
            assert mist.inputs[0].is_linked and all(link.is_valid for link in t.links)
        xyz = np.empty((len(data.vertices), 3), 'f')
        data.vertices.foreach_get('co', xyz.ravel())
        assert np.isfinite(xyz).all()
        a, b, c = xyz.min(0)
        d, e, f = xyz.max(0)
        if data == m:
            assert -5.853 < a < -5.67 and .22 < d < .543
            assert -38.962 < b < -38.29 and -33.59 < e < -32.89
            assert c >= DECK-.001 and 9.16 < f < 9.97
        else:
            assert -10.86 < a < -10.54 and -4.82 < d < -3.79
            assert -46.70 < b < -46.12 and -38.93 < e < -38.31
            assert abs(c-DECK) < .001 and 8.502 < f < 9.41
