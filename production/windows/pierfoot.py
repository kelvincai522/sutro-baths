"""The low tramway alongside the glasshouse.

T17 shows round, pale piles, dark headstocks and a few short, bolted
knees. The exact joints are an interpretation. The stones are left in
place. At a crowded bent, shift the pile under its cap or omit a knee
that would foul the riprap. At the bend, the long diagonals pass clear of
the ashlar face of the intake channel.
"""
from math import cos, floor, pi, sin, hypot
from random import Random

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

import shopfront as s

FRAME = 'The piles and scarfs • aged timber'
BOLTS = 'Feed pipe and couplings'
STEMS = 'Tramway • piles driven through rubble'
CAPS = 'Tramway • transverse caps and bearing blocks'
BRACES = 'Tramway • knees above the rock'
IRON = 'Tramway • straps, dogs and drift pins'
GRADE = 'Height above stone'
Z = Vector((0., 0., 1.))


def _read(seq, key='co', cols=3, dtype='f'):
    a = np.empty((len(seq), cols), dtype)
    seq.foreach_get(key, a.ravel())
    return a if cols > 1 else a[:, 0]


def _triangles(me):
    return _read(me.loops, 'vertex_index', 1, 'i').reshape(-1, 3)


def _tree(v, f):
    return BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True)


class _Bed:
    """Survey triangles and the actual oriented stone scans around the line.

    A vertical ray in the survey becomes an oblique ray in each specimen.
    This lets every copy of the same specimen share one small search tree.
    """
    def __init__(self, sc):
        terrain = sc.objects['Point Lobos • the lee of the headland'].data
        v = _read(terrain.vertices)
        x, y, _ = v.T
        near = (x > -44.) & (x < -8.) & (y > -31.) & (y < 98.)
        near &= (y > 67.) | (x > -19.)
        f = _triangles(terrain)
        f = f[near[f[:, 0]]]
        f = f[near[f].all(axis=1)]
        self.ground = _tree(v[near], (near.cumsum(dtype='i')-1)[f])

        me = sc.objects['Footings and breakwaters • blocks'].data
        p = _read(me.vertices)
        index = _read(me.attributes['Stone'].data, 'value', 1, 'i')
        scale = _read(me.attributes['Aspect'].data, 'vector')
        turn = _read(me.attributes['Inclination'].data, 'vector')
        refs = sorted(bpy.data.collections['Specimens • set_rocks'].objects,
                      key=lambda o: o.name)
        x, y, z = p.T
        use = (x > -45.) & (x < -7.) & (y > -30.) & (y < 98.) & (z > 0.)
        use &= (y > 68.) | (x > -19.)
        self.cells = {}
        for k in np.unique(index[use]):
            block = refs[k].data
            cloud = _read(block.vertices)
            tree = _tree(cloud, _triangles(block))
            for i in np.flatnonzero(use & (index == k)):
                m = Euler(turn[i]).to_matrix() @ Matrix.Diagonal(Vector(scale[i]))
                w = cloud @ np.asarray(m, 'f').T + p[i]
                left, bottom, _ = w.min(0)
                right, top, high = w.max(0)
                if high < 1. or right < -44. or left > -9.:
                    continue
                inv = m.inverted()
                d = inv @ -Z
                rec = Vector(p[i]), inv, d, 1./d.length, tree, high
                for a in range(floor(left), floor(right)+1):
                    for b in range(floor(bottom), floor(top)+1):
                        self.cells.setdefault((a, b), []).append(rec)

    def __call__(self, pt):
        origin = Vector((pt.x, pt.y, 14.))
        h = self.ground.ray_cast(origin, -Z)[0].z
        for p, m, d, step, tree, high in self.cells.get((floor(pt.x), floor(pt.y)), ()):
            if high <= h:
                continue
            dist = tree.ray_cast(m @ (origin-p), d)[3]
            if dist is not None:
                h = max(h, origin.z - step*dist)
        return h


def _members(me):
    # B emits each solid in one contiguous run. A cut after a vertex
    # belongs between two solids precisely when no edge crosses the cut.
    edges = _read(me.edges, 'vertices', 2, 'i')
    open_edges = np.zeros(len(me.vertices), 'i')
    np.add.at(open_edges, edges.min(axis=1), 1)
    np.add.at(open_edges, edges.max(axis=1), -1)
    start = 0
    for end in np.flatnonzero(open_edges.cumsum() == 0)+1:
        yield slice(start, int(end))
        start = int(end)


def _remove(me, mask):
    bm = bmesh.new()
    bm.from_mesh(me)
    lost = [v for v in bm.verts if mask[v.index]]
    bmesh.ops.delete(bm, geom=lost, context='VERTS')
    bm.to_mesh(me)
    bm.free()
    me.update()


def _survey(sc):
    """Preserve the turnout, cart, track, pipes and all their fastenings."""
    me = sc.objects[FRAME].data
    xyz = _read(me.vertices)
    runs = list(_members(me))
    posts = [i for i, run in enumerate(runs)
             if run.stop-run.start == 24 and np.ptp(xyz[run, 2]) > 5.]
    # Each bent has two tapering twelve-sided piles. Use their actual
    # centres, radii and rake. No need to replay the builder's random state.
    assert len(posts) == 70
    collars, cheeks = [], []
    cut = np.zeros(len(xyz), bool)
    bents = []
    for j in range(len(posts)//2):
        front, back = posts[2*j:2*j+2]
        limit = posts[2*j+2] if 2*j+2 < len(posts) else len(runs)
        cap = next(i for i in range(back+3, limit)
                   if abs(np.ptp(xyz[runs[i], 2])-.182) < .001)
        pair = []
        for start, end in [(front, back), (back, cap)]:
            a = xyz[runs[start]]
            top = Vector(a[12:].mean(0))
            foot = Vector(a[:12].mean(0))
            radius = (Vector(a[12])-top).length
            pair.append((top, foot, radius))
            assert .17 < radius < .23 and .116 < np.ptp(xyz[runs[start+1], 2]) < .118
            # Keep the buried approach and the flume's interior framing.
            if j > 25 and start == back:
                continue
            if j:
                collars.append(xyz[runs[start+1]].mean(0))
            if j == 25 and start == back:
                end = start+3
            for k in range(start if j else start+3, end):
                cut[runs[k]] = True
                piece = xyz[runs[k]]
                if .54 < np.ptp(piece[:, 2]) < .81:
                    cheeks.append(piece.mean(0))
        if j:
            cut[runs[cap]] = True
        bents.append(pair)
    # The old band bolts and doubled knee cheek pins are batched with the
    # pipe fittings. Keep the new scarf plates and every rail spike.
    iron = sc.objects[BOLTS].data
    v = _read(iron.vertices)
    pins = np.zeros(len(v), bool)
    for run in _members(iron):
        n = run.stop-run.start
        if n not in (12, 14):
            continue
        p = v[run].mean(0)
        targets, radius = (collars, .295) if n == 12 else (cheeks, .524)
        if np.linalg.norm(targets-p, axis=1).min() < radius:
            pins[run] = True
    assert pins.sum() == len(collars)*12 + len(cheeks)*28
    return bents, [(me, cut), (iron, pins)]


def _wood():
    # Keep the surveyed metre scale and grain from the sawn redwood.
    # The signed height is measured around EACH shaft, so the dark edge
    # climbs over the stones and recedes into the hollows between them.
    m = s.D.oak.copy()
    m.name = 'Peeled piles • salt, seepage and green stain'
    t = m.node_tree
    p = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    base, rough = [p.inputs[k].links[0].from_socket for k in ('Base Color', 'Roughness')]
    p.location = (1608, 287)
    next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').location = (1972, 287)
    v = s.node(t, 'ShaderNodeNewGeometry', -1724, -806).outputs['Position']
    uv = s.vec(t, 'MULTIPLY', v, (5.3, 5.3, .719), -1467, -829)
    tide = s.noise(t, uv, 1.78, 3.7, .623, -1178, -812)
    height = s.node(t, 'ShaderNodeAttribute', -1156, -1283, attribute_name=GRADE)
    slip = s.calc(t, 'MULTIPLY_ADD', tide, .252, height.outputs['Fac'], -844, -861)
    wet = s.smooth(t, slip, .14, .548, 1., .0, -595, -852)
    drip = s.smooth(t, tide, .307, .694, .067, .591, -578, -1177)
    grey = s.node(t, 'ShaderNodeRGBToBW', 218, 959)
    s.connect(t, grey, 0, base)
    bleached = s.rgb(t, 'MIX', base, grey, .61, 462, 863)
    pale = s.rgb(t, 'MULTIPLY', bleached, (1.314, 1.342, 1.327), 1., 684, 843)
    checking = s.rgb(t, 'MULTIPLY', pale, (.618, .586, .551), drip, 952, 811)
    dark = s.rgb(t, 'MULTIPLY', checking, (.216, .275, .234), wet, 1223, 713)
    r = s.calc(t, 'MULTIPLY_ADD', wet, -.208, rough, 1129, 116)
    film = s.calc(t, 'MULTIPLY', wet, .096, x=1261, y=-263)
    for key, value in [('Base Color', dark), ('Roughness', r), ('Coat Weight', film)]:
        s.connect(t, p, key, value)
    return m


def _circle(out, along):
    return [-out*cos(i*pi/8.)+along*sin(i*pi/8.) for i in range(16)]


def _seat(bed, old, out, along, side):
    head, buried, r = old
    # A projecting cap lets the crew shift a pile off a high block
    # without moving the centre line, deck, or stringers.
    choices = (.23, .14, .31, .39, .06, .466) if side == 0 else (0., -.14, .138)
    ring = _circle(out, along)
    best = None
    for offset in choices:
        for move in (0., .071, -.071):
            shift = out*offset+along*move
            top = head + shift - Z*.268
            h = np.array([bed(top+r*d) for d in ring])
            clear = top.z - h
            q = np.sort(clear)
            score = (.44*min(q[1], .72) + .39*min(q[7], .91) + .17*min(q[11], 1.14)
                     - .537*abs(offset-choices[0]) - .592*abs(move))
            if best is None or score > best[0]:
                best = (score, top, buried+shift, r, h)
    return best[1:]


def _pile(batch, material, grade, seat, out, along, rng):
    top, foot, r, h = seat
    ring = _circle(out, along)
    # Blend around the circumference to suppress isolated chips. Retain a
    # taller mark on the landward face, where the bank is consistently high.
    level = .43*h + .21*(np.roll(h, 1)+np.roll(h, -1)) + .15*np.median(h)
    phase = rng.uniform(-pi, pi)
    offsets = [r*d*(1.+.019*cos(i*3*pi/8.+phase)+.008*sin(i*7*pi/8.))
               for i, d in enumerate(ring)]
    base = batch.pts(foot+d/.938 for d in offsets)
    batch.pts(top+d for d in offsets)
    grade.extend(foot.z-level)
    grade.extend(top.z-level)
    batch.face(tuple(range(base+15, base-1, -1)), material)
    batch.face(tuple(range(base+16, base+32)), material)
    u, v = rng.uniform(0., 3.), rng.uniform(0., 3.)
    step = 2.*pi*r/16
    t = v+top.z-foot.z
    for i in range(16):
        a, b = base+i, base+(i+1)%16
        batch.face((a, b, b+16, a+16), material, True,
                   [(u, v), (u+step, v), (u+step, t), (u, t)])
        u += step


def _pin(g, p, out, size=.034):
    g.barrel(p-out*.018, p+out*.011, size*1.52, s.D.iron, 12)
    g.barrel(p+out*.008, p+out*.044, size, s.D.rust, 6, s=False)


def _knee(bed, seat, head, neighbour, outward):
    """Find a clear run from a post cheek to the adjacent stringer."""
    top, foot, radius, _ = seat
    for drop in (1.38, 1.045, .851, .71, .581, .479, .382, .304):
        post = top.lerp(foot, drop/(top.z-foot.z))
        run = min(1.624, .50+1.27*drop)
        high = head.lerp(neighbour, run/(neighbour-head).length)-Z*.097
        d = (high-post)
        d.z = 0.
        d.normalize()
        low = post + d*(radius*.715)
        span = (high-low).dot(d)
        rise = high.z-low.z
        half = .075*hypot(span, rise)
        # The lower saw-cut is plumb, the upper one seats flat into
        # a short bearing block. Check the swept underside across its width.
        a, b = low-Z*(half/span), high+d*(half/rise)
        n = Z.cross(d)
        if n.dot(outward) < 0.:
            n.negate()
        lower = post + n*radius
        if bed(lower) > lower.z-.084:
            continue
        clear = min(q.z-bed(q+n*w)
                    for q in (a.lerp(b, i/32.) for i in range(33))
                    for w in (-.077, -.038, 0., .038, .077))
        if clear > .039:
            return post, radius, low, high, d, n, half/span, half/rise, clear


def _brace(parts, caps, iron, fit, wood, rng):
    post, radius, low, high, d, n, heel, toe, clear = fit
    u = Z.cross(d)
    # Start with longitudinal UVs. Change the two end cuts only.
    j = len(parts.verts)
    parts.beam(low, high, .148, .15, wood, tex=(rng.random(), rng.random()))
    for k, p in enumerate((low-Z*heel, high+d*toe, high+d*toe, low-Z*heel,
                           low+Z*heel, high-d*toe, high-d*toe, low+Z*heel)):
        parts.verts[j+k] = tuple(p+u*(.074 if k in (2, 3, 6, 7) else -.074))
    caps.beam(high-d*(toe+.046)+Z*.047, high+d*(toe+.046)+Z*.047,
              .252, .110, s.D.wet, tex=(rng.random(), rng.random()))
    _strap(iron, post, radius, low, high, n)
    return clear


def _strap(iron, post, radius, low, high, n):
    # A forged strap turns in from the outer pile face to the knee.
    p = post+n*radius
    q = low.lerp(high, min(.4, .282/(high-low).length))+n*.076
    ext = (q-p).normalized()*.059
    iron.beam(p-ext, q+ext, .028, .117, s.D.rust)
    for x in (p, q):
        _pin(iron, x+n*.011, n, .029)


def _bvh(obj):
    return BVHTree.FromPolygons([v.co for v in obj.data.vertices],
                                [tuple(p.vertices) for p in obj.data.polygons])


def _wall(sc):
    # Probe the actual individual courses, including the joins at corners.
    surfaces = [_bvh(sc.objects[k]) for k in
                ('Draining stone at the sluice', 'Catch basin and outfall')]

    def gap(p, out):
        d = [t.ray_cast(p+2.*out, -out, 5.)[3] for t in surfaces]
        return min((v-2. for v in d if v is not None), default=3.)
    return gap


def _outside(bed, wall, old, out, along):
    head, buried, r = old
    top = head-Z*.268
    # The last pier is close to a turn. A centreline at the same distance
    # from the track there would disappear into the channel wall.
    offset = .17
    for j in range(36):
        p = top.lerp(buried, .02*j)
        for w in (-.114, 0., .114):
            reach = (r*r-w*w)**.5
            offset = max(offset, reach+.069-wall(p+along*w, out))
    top += out*offset
    h = np.array([max(2.04, bed(top+r*d)) for d in _circle(out, along)])
    return top, buried+out*offset, r, h


def _long_knee(bed, wall, previous, seat, parts, iron, rng):
    # A clear full-length brace from the upstream pile to the next cap.
    # Both ends seat into timber, even where the wall turns behind them.
    top, foot, radius, _ = seat
    high = previous[0]+Z*.166
    post = top.lerp(foot, rng.uniform(1.467, 1.693)/(top.z-foot.z))
    d = high-post
    d.z = 0.
    d.normalize()
    n = d.cross(Z)
    low = post+d*(radius*.67)
    high -= d*.10
    wood = rng.choice((s.D.oak, s.D.sill, s.D.oak, s.D.wet))
    parts.beam(low, high, .161, .17, wood, tex=(rng.random(), rng.random()))
    _strap(iron, post, radius, low, high, n)
    _pin(iron, high.lerp(low, .054)+n*.083, n)
    margin = 3.
    for q in (low.lerp(high, i/80.) for i in range(81)):
        for w in (-.082, 0., .082):
            margin = min(margin, q.z-.095-bed(q+w*n))
        for dz in (-.094, 0., .094):
            margin = min(margin, wall(q+Z*dz-n*.082, n))
    assert margin > .039, (top, margin)
    return margin


def apply(sc):
    if STEMS in sc.objects:
        return check(sc)
    bents, changes = _survey(sc)
    bed = _Bed(sc)
    wall = _wall(sc)
    rng = Random(18960822)
    piles = s.B(STEMS, s.TRAM, True)
    caps = s.B(CAPS, s.TRAM, True)
    knees = s.B(BRACES, s.TRAM, True)
    iron = s.B(IRON, s.TRAM)
    timber = _wood()
    grade, clearances = [], []
    for j in range(1, len(bents)):
        pair = bents[j]
        head, back = pair[0][0], pair[1][0]
        out = (head-back).normalized()
        along = out.cross(Z)
        if j > 25:
            seats = [_outside(bed, wall, pair[0], out, along)]
            clearances.append(_long_knee(bed, wall, previous, seats[0], knees, iron, rng))
        else:
            seats = [_seat(bed, old, out, along, side) for side, old in enumerate(pair)]
        previous = seats[0]
        reach = max(rng.uniform(.523, .658), (seats[0][0]-head).dot(out)+.317)
        cap_end = head+out*reach-Z*.099
        caps.beam(cap_end, back-out*.88-Z*.099, .341, .182, s.D.wet,
                  tex=(rng.uniform(.4, 2.9), rng.uniform(.1, 3.5)))
        _pin(iron, cap_end, out)
        for side, seat in enumerate(seats):
            top, foot, r, h = seat
            _pile(piles, timber, grade, seat, out, along, rng)
            caps.beam(top-out*.263+Z*.039, top+out*.263+Z*.039,
                      .482, .086, s.D.sill, tex=(rng.random(), rng.random()))
            if top.z-np.median(h) < .217:
                continue
            band = top-Z*.083
            iron.barrel(band-Z*.046, band+Z*.046, r+.012, s.D.steel, 16)
            _pin(iron, band+out*(r+.009), out, .029)
            if j > 25:
                continue
            sides = [-1, 1] if j%5 != 2 else [1, -1]
            doubled = j in (3, 7, 11, 12, 18, 20, 22, 24)
            for sign in sides:
                if j+sign > 25:
                    continue
                fit = _knee(bed, seat, pair[side][0], bents[j+sign][side][0], out)
                if fit:
                    m = rng.choice((s.D.sill, s.D.wet, s.D.oak, s.D.wet))
                    if j in (5, 13, 14, 18):
                        m = s.D.split
                    clearances.append(_brace(knees, caps, iron, fit, m, rng))
                    if not doubled:
                        break
    for me, mask in changes:
        _remove(me, mask)
    shafts = piles.finish()
    s.attr(shafts.data, GRADE, 'FLOAT', grade)
    caps.finish(.007, 1)
    ob = knees.finish(.005, 1)
    ob['Minimum clearance (m)'] = float(min(clearances))
    iron.finish(.0024, 1)
    check(sc)
    s.log('Western line • 34 bents, %d fitted knees, %.0f mm minimum clearance' %
          (len(clearances), 1000.*min(clearances)))


def check(sc):
    for name in (STEMS, CAPS, BRACES, IRON):
        obj = sc.objects[name]
        assert not obj.hide_render and obj.type == 'MESH'
        assert np.isfinite(_read(obj.data.vertices)).all()
    piles = sc.objects[STEMS].data
    assert len(piles.vertices) == 59*32
    levels = _read(piles.attributes[GRADE].data, 'value', 1).reshape(-1, 32)
    assert np.isfinite(levels).all() and (levels[:, :16] < 0.).all()
    assert (levels[:50:2, 16:].mean(1) > .21).sum() >= 22
    assert any(getattr(n, 'attribute_name', '') == GRADE
               for n in piles.materials[0].node_tree.nodes)
    knees = sc.objects[BRACES]
    assert len(knees.data.vertices) >= 8*25 and knees['Minimum clearance (m)'] > .039
    # Each cuboid has six faces. Insist on physical contact at both joints.
    tree = _bvh(knees)
    ids = set(range(len(knees.data.vertices)//8))
    for partner in (STEMS, CAPS):
        contact = tree.overlap(_bvh(sc.objects[partner]))
        assert {a//6 for a, _ in contact} == ids, partner
    assert not any(a//6 != b//6 for a, b in tree.overlap(tree))
    caps = _bvh(sc.objects[CAPS])
    track = _bvh(sc.objects['Track and sleepers • along the seaward footing'])
    # Every transverse cap and every short knee block meets a stringer.
    assert len({a//6 for a, _ in caps.overlap(track)}) >= 34+len(ids)-9
    for wall in ('Draining stone at the sluice', 'Catch basin and outfall'):
        assert not tree.overlap(_bvh(sc.objects[wall])), wall
