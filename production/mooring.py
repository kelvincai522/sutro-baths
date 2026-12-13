"""Two ladders at the north tank. All lengths are in metres.

The first metre is the contact surface for the bathers. Keep its original
mesh, then take the stiles out past the face beam, flare the grips and return
them to the front of two newels. The gallery mouldings and the little collars
belong to a second mesh that comes into view at frame 725.
"""
from hashlib import sha256
from math import cos, pi, sin
from types import SimpleNamespace

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from studio import B
from finishes import grained

WALK = 'North tank • catwalk and signage'
TRIM = 'Diving gallery • handrail fittings'
NICKEL = '05 · Nickel plate'
POLISH = '05 · Hand-polished nickel | tank ladders'
ENAMEL = '05 · Warm white | pipes'
POST = .374
FRONT = 80.930
GRIP = 5.562
PITCH = .284
FIRST = 1.134
SLEEVES = (2.05, 3.19, 4.33)
# Opening, original stile centres, limits of the fence run.
BAYS = ((4.67, 4.46, 4.88, .21, 10.881),
        (18.66, 18.44, 18.881, 12.52, 19.58))
# Sorted float32 positions under one metre in TOWER. Includes the 0.282 m
# rung, on which the hand of swimmer 233 was fitted, and both waterline cuffs.
CONTACT = {
    WALK: '3f124e04adf1417d5f01f117b576ddc29dc1c958fd025ba1ee08c284d1f162e7',
    TRIM: 'abd5110e08f2601ff230dc1c1a8e168b64be9318f7b7c4e0a3a74275c7808939',
}


def _points(me):
    v = np.empty((len(me.vertices), 3), 'f')
    me.vertices.foreach_get('co', v.ravel())
    return v


def _contact(ob):
    v = _points(ob.data)
    x, y, z = v.T
    q = v[(z < 1.) & (y > 80.7) & (y < 81.4) &
          ((abs(x-4.67) < .59) | (abs(x-18.66) < .59))]
    ordered = q[np.lexsort(q.T)].astype('<f4')
    assert sha256(ordered.tobytes()).hexdigest() == CONTACT[ob.name], ob.name
    return len(q)


def _pieces(me):
    """Each piece of milled stock was written in consecutive vertex order."""
    v = _points(me)
    e = np.empty((len(me.edges), 2), np.int32)
    me.edges.foreach_get('vertices', e.ravel())
    # A cut between two pieces is crossed by zero edges.
    openings = np.bincount(e.min(1), minlength=len(v))
    closings = np.bincount(e.max(1), minlength=len(v))
    end = np.flatnonzero(np.cumsum(openings-closings) == 0)+1
    start = np.r_[0, end[:-1]]
    lo = np.minimum.reduceat(v, start, axis=0)
    hi = np.maximum.reduceat(v, start, axis=0)
    return zip(start, end, lo, hi)


def _ease(t):
    u = min(1., max(0., t))
    return u*u*(3.-2.*u)


def _depth(z):
    # Straight stock between two gentle bends, each one tread high. A
    # cubic across the whole run would bow visibly in the raking view.
    span = 4.30-FIRST
    u = max(0., min(span, z-FIRST))
    if u < PITCH:
        offset = .5*u*u/PITCH
    elif u > span-PITCH:
        offset = span-PITCH-.5*(span-u)**2/PITCH
    else:
        offset = u-.5*PITCH
    return 81.232 + (FRONT-81.232)*offset/(span-PITCH)


def _tangent(z):
    return Vector((0., (_depth(z+.001)-_depth(z-.001))/.002, 1.)).normalized()


def _move(v, axis, value, uv):
    # The existing planar metre UVs must remain registered on the cut ends.
    old = v.co[axis]
    v.co[axis] = value
    for loop in v.link_loops:
        coords = loop[uv].uv
        if abs(coords[0]-old) < .00001:
            coords[0] = v.co[axis]
        if abs(coords[1]-old) < .00001:
            coords[1] = v.co[axis]


def _part_rail(bm, vs, centre, depth, uv):
    """Preserve bevel weights, worn edges, UVs and the rail under 572's palm."""
    es = {e for v in vs for e in v.link_edges}
    fs = {f for v in vs for f in v.link_faces}
    result = bmesh.ops.duplicate(bm, geom=vs+sorted(es, key=lambda e: e.index)
                                 +sorted(fs, key=lambda f: f.index))
    other = [v for v in result['geom'] if isinstance(v, bmesh.types.BMVert)]
    assert len(other) == len(vs)
    for v in vs:
        if v.co.x > centre:
            _move(v, 0, centre-depth, uv)
    for v in other:
        if v.co.x < centre:
            _move(v, 0, centre+depth, uv)


def _cut(bm, me, detail):
    verts = list(bm.verts)
    uv = bm.loops.layers.uv['UVMap']
    discard = []
    rails = slats = shifted = shortened = rungs = cuffs = caps = 0
    for a, b, low, high in _pieces(me):
        x, y, z = .5*(low+high)
        if not (81.14 < y < 81.38):
            continue
        n = b-a
        for centre, left, right, first, last in BAYS:
            if abs(low[0]-first) < .001 and abs(high[0]-last) < .001:
                assert n == (20 if detail else 8) and 4.9 < z < 5.8
                # The mahogany cap overhangs the jamb. Mortise the lower
                # rails and beads into the outer shoulder of each post.
                cap = not detail and abs(z-5.74) < .001
                _part_rail(bm, verts[a:b], centre, POST + (-.076 if cap else .044), uv)
                rails += 1
                continue
            if abs(x-centre) > .88:
                continue
            vs = verts[a:b]
            picket = (n == 8 and abs(z-5.3325) < .001 and not detail)
            pin = (n == 16 and min(abs(z-5.028), abs(z-5.671)) < .001 and detail)
            if picket or pin:
                if abs(x-centre) < .45:
                    discard.extend(vs)
                    slats += 1
                elif 3.86 < x < 4.23:
                    # Redistribute just the last three balusters to the left
                    # of the first opening. Move their pin heads with them.
                    i = round((x-3.711375)/.166734375)
                    dest = 3.711375+(centre-POST-3.711375)*i/4
                    for v in vs:
                        _move(v, 0, v.co.x+float(dest-x), uv)
                        if pin and v.co.y > y:
                            # Let the rear of each moved head bite into the
                            # board. The original pin stopped 0.5 mm short.
                            _move(v, 1, v.co.y+.002, uv)
                    shifted += 1
                continue
            if not detail:
                if n == 18 and high[2] > 5.36 and low[2] < -.71:
                    assert min(abs(x-left), abs(x-right)) < .002
                    # Keep the old tube below the first new coupling.
                    for v in vs:
                        if v.co.z > 5.:
                            _move(v, 2, FIRST+.007, uv)
                    shortened += 1
                elif n == 16 and abs(x-centre) < .001 and abs(y-81.204) < .001 and z > 1.:
                    discard.extend(vs)
                    rungs += 1
            elif min(abs(x-left), abs(x-right)) < .001 and abs(y-81.232) < .001:
                if z > 5.28 and n in (32, 98):
                    discard.extend(vs)
                    caps += 1
                elif n == 28 and 1. < z < 4.4:
                    # Both halves of a cuff turn together about the tangent
                    # of the swept stile. Leave the 884 mm collars alone.
                    at = min(SLEEVES, key=lambda h: abs(h-.030-z))
                    h = at-.030
                    assert abs(z-h) < .026
                    x0 = min((left, right), key=lambda t: abs(x-t))
                    src = Vector((x0, 81.232, h))
                    dest = Vector((x0, _depth(at), at))
                    rotate = Vector((0., 0., 1.)).rotation_difference(_tangent(at))
                    for v in vs:
                        v.co = dest + rotate @ (v.co-src)
                    cuffs += 1
    counts = (rails, slats, shifted, shortened, rungs, cuffs, caps)
    assert counts == ((8, 22, 6, 0, 0, 24, 8) if detail else
                      (8, 11, 3, 4, 28, 0, 0)), counts
    bmesh.ops.delete(bm, geom=discard, context='VERTS')


def _materials():
    m = bpy.data.materials
    # Slight variation in roughness on wet nickel. Procedural, with no image
    # dependencies. The old nickel below the swimmer's hand is unchanged.
    wet = m.get(POLISH) or grained(POLISH, '#e7e3d7', .252, .826, .179,
                                   6.14, .201, .0016, .142)
    return SimpleNamespace(
        nickel=wet, bright=m[NICKEL], white=m[ENAMEL], brass=m['05 · Lacquered brass'],
        copper=m['05 · Aged copper'], iron=m['01 · Wrought straps'],
        head=m['01 · Hammered heads'], dark=m['04 · Dark timbers | brine'],
        green=m['03 · Pool rail green'], bottle=m['03 · Bottle green shutters'],
        wood=m['04 · Oiled mahogany'], cedar=m['04 · Sawn cedar'])


class _Stock(B):
    def __init__(self):
        super().__init__('Ladder parts', uv=True)
        self.boards = []

    def stock(self, p, size, material, bevel=.52):
        self.boards.append((len(self.verts), material, bevel))
        self.box(p, size, material)

    def attach(self, bm, me, m):
        """Add loose solids to the existing datablock, retaining its layers."""
        slots = []
        for material in self.mats:
            i = me.materials.find(material.name)
            if i < 0:
                i = len(me.materials)
                me.materials.append(material)
            slots.append(i)
        verts = [bm.verts.new(p) for p in self.verts]
        uv = bm.loops.layers.uv['UVMap']
        grain = bm.verts.layers.float_vector['End grain']
        paint = bm.loops.layers.float_vector['Painted arrises']
        weights = bm.edges.layers.float['bevel_weight_edge']
        coords = iter(self.uv)
        for face, idx, smooth in zip(self.faces, self.mi, self.sm):
            f = bm.faces.new([verts[i] for i in face])
            f.material_index = slots[idx]
            f.smooth = smooth
            for loop in f.loops:
                loop[uv].uv = next(coords)
            if self.mats[idx] == m.white and len(face) == 4:
                # Use the gallery's existing damp enamel shader.
                f.normal_update()
                drip = .0105*(1.-max(.18, min(.81, .26+.53*f.normal.z)))
                for loop in f.loops:
                    loop[paint] = (0., drip, .72)
        rng = np.random.default_rng(18169)
        for first, mat, edge in self.boards:
            vs = verts[first:first+8]
            for v in vs:
                for e in v.link_edges:
                    e[weights] = edge
            if mat in (m.dark, m.green, m.wood, m.cedar):
                tint = rng.uniform(-.075, .051)
                grade = rng.uniform(.62, .91)
                for j, v in enumerate(vs):
                    v[grain] = (grade, tint, float(j >= 4))
            if mat == m.bottle:
                for f in {f for v in vs for f in v.link_faces}:
                    ls = list(f.loops)
                    w, h = (ls[j].edge.calc_length() for j in (0, 1))
                    signs = (-1, 1, 1, -1) if w < h else (-1, -1, 1, 1)
                    half = .5*min(w, h)
                    for loop, sign in zip(ls, signs):
                        loop[paint] = (half*sign, half, .71)
        assert next(coords, None) is None


def _bolt(b, m, x, y, z, r, cap=None):
    # The washer sits slightly into the supporting face.
    b.barrel((x, y+.002, z), (x, y-.004, z), r*1.47, m.iron, 12)
    b.barrel((x, y-.003, z), (x, y-.011, z), r, cap or m.head, 6, r*.91, s=False)


def _landing(b, m, c):
    # Two wet treads over the projecting joist. The brass nosing stops
    # short of the top rung and the return at the back meets the deck.
    for y, width, material in ((81.117, .126, m.wood), (81.241, .1178, m.cedar)):
        b.stock((c, y, 4.834), (.932, width, .112), material, .56)
    b.stock((c, 81.180, 4.832), (.916, .011, .109), m.dark, .12)
    b.barrel((c-.465, 81.054, 4.876), (c+.465, 81.054, 4.876), .0117, m.brass, 14)
    for y in (81.089, 81.133, 81.211, 81.255):
        b.stock((c, y, 4.889), (.582, .009, .006), m.iron, .14)
    for side in (-1, 1):
        x = c+side*POST
        b.stock((x, 81.052, 4.824), (.080, .014, .077), m.iron, .36)
        _bolt(b, m, x, 81.045, 4.826, .013)
        # Full-height jamb and its raised foot, under the old hand rest.
        b.stock((x, 81.290, 5.302), (.132, .132, .827), m.bottle, .85)
        b.stock((x, 81.29, 5.004), (.154, .155, .222), m.green, .69)
        b.stock((x, 81.29, 5.131), (.152, .152, .030), m.cedar, .41)
        b.stock((x, 81.29, 5.644), (.149, .149, .035), m.cedar, .40)
        b.stock((x, 81.29, 5.670), (.139, .139, .019), m.brass, .24)
        b.stock((x, 81.21, 5.010), (.103, .013, .155), m.iron, .25)
        for z in (4.963, 5.056):
            _bolt(b, m, x, 81.2035, z, .012, m.brass)
        # Turned rose, a short neck and the grip's retaining lip.
        b.lathe((x, 81.226, GRIP),
                [(0., .060), (.006, .062), (.013, .062), (.016, .056),
                 (.020, .040), (.028, .037), (.064, .037), (.068, .040)],
                m.copper, 24, axis=(0, -1, 0))
        b.barrel((x, 81.161, GRIP), (x, 81.149, GRIP), .041, m.brass, 20)
        for dx in (-.036, .036):
            for dz in (-.036, .036):
                _bolt(b, m, x+dx, 81.211, GRIP+dz, .0062, m.brass)


def _bracket(b, m, x):
    # The bracket is tied through the face beam. Keep clear of the two
    # raised timber beads at 4.429 m and 4.721 m.
    b.stock((x, 81.140, 4.575), (.143, .021, .240), m.iron, .47)
    for dx in (-.046, .046):
        for z in (4.482, 4.667):
            _bolt(b, m, x+dx, 81.129, z, .0118, m.brass)
    b.barrel((x, 81.136, 4.621), (x, 81.099, 4.621), .049, m.copper, 18, .040)
    b.barrel((x, 81.110, 4.621), (x, FRONT+.018, 4.621), .027, m.iron, 16)
    b.col(x, FRONT, 4.573, 4.669, .041, m.copper, 18)
    for z in (4.580, 4.654):
        b.col(x, FRONT, z, z+.011, .0425, m.brass, 18)
    b.col(x, FRONT, 4.282, 4.363, .038, m.iron, 18)
    b.barrel((x, FRONT+.017, 4.313), (x, 81.136, 4.523), .018, m.iron, 14)
    b.barrel((x, 81.139, 4.518), (x, 81.119, 4.518), .034, m.copper, 14)


def _stile(b, m, x, jamb):
    # A single smooth tube from the coupling to the return socket.
    heights = np.r_[np.linspace(FIRST-.007, FIRST+PITCH, 6),
                    np.linspace(FIRST+PITCH, 4.30-PITCH, 11)[1:],
                    np.linspace(4.30-PITCH, 4.30, 6)[1:]]
    points = [(x, _depth(z), z) for z in heights]
    points += [(x, FRONT, z) for z in (4.542, 4.705, 4.826)]
    for i in range(1, 15):
        t = i/14.
        points.append((x+(jamb-x)*_ease(t), FRONT, 4.826+.432*t))
    radius = .164
    for a in np.linspace(0., pi*.5, 15):
        points.append((jamb, FRONT+radius*(1.-cos(a)), GRIP-radius+radius*sin(a)))
    points += [(jamb, FRONT+radius+.022, GRIP), (jamb, 81.183, GRIP)]
    b.tube(points, .031, m.nickel, 18)
    b.lathe((x, 81.232, FIRST),
            [(-.050, .033), (-.043, .038), (-.038, .039), (.038, .039),
             (.043, .038), (.050, .033)], m.copper, 18)
    for z in (FIRST-.044, FIRST+.036):
        b.col(x, 81.232, z, z+.008, .0397, m.brass, 18)
    # Keep a turned inner sleeve in the wide shot. The additional gallery
    # detailing at F725 only picks out its rim, even on the dark bracket.
    for z in SLEEVES:
        at = Vector((x, _depth(z), z))
        axis = _tangent(z)
        b.barrel(at-axis*.027, at+axis*.024, .040, m.copper, 16)
        b.barrel(at+axis*.019, at+axis*.028, .041, m.brass, 16)
    _bracket(b, m, x)


def _ladder(b, m, c, left, right):
    _landing(b, m, c)
    _stile(b, m, left, c-POST)
    _stile(b, m, right, c+POST)
    for i in range(14):
        z = FIRST+i*PITCH
        y = _depth(z)
        b.barrel((left+.027, y, z), (right-.027, y, z), .023, m.white, 16)
        for x, sign in ((left, 1), (right, -1)):
            # The enamel ends in pressed sockets. No exposed tube ends.
            colour = m.copper if i in (0, 3, 7, 11, 13) else m.nickel
            b.barrel((x+sign*.014, y, z), (x+sign*.047, y, z),
                     .0301, colour, 14, .026)
            b.barrel((x+sign*.044, y, z), (x+sign*.051, y, z),
                     .027, m.brass if colour == m.copper else m.bright, 14)


def apply(sc):
    """Fit two openings. No object, image, keyframe or scene is created."""
    walk, trim = (sc.objects[name] for name in (WALK, TRIM))
    if POLISH in walk.data.materials:
        return verify(sc)
    before = len(bpy.data.objects), len(bpy.data.images), len(bpy.data.meshes)
    for ob, size in ((walk, 7800), (trim, 51452)):
        assert not ob.data.shape_keys and len(ob.data.vertices) == size
        assert ob.matrix_world == Matrix.Identity(4)
        _contact(ob)
    stock = _Stock()
    m = _materials()
    for c, left, right, _, _ in BAYS:
        _ladder(stock, m, c, left, right)
    for ob in (walk, trim):
        me = ob.data
        bm = bmesh.new()
        try:
            bm.from_mesh(me)
            _cut(bm, me, ob == trim)
            if ob == walk:
                stock.attach(bm, me, m)
            bm.normal_update()
            bm.to_mesh(me)
            me.update()
        finally:
            bm.free()
    assert before == (len(bpy.data.objects), len(bpy.data.images), len(bpy.data.meshes))
    return verify(sc)


def verify(sc):
    """Verify clear passages and rung faces on the stored meshes at any frame."""
    protected = 0
    for name in (WALK, TRIM):
        ob = sc.objects[name]
        me = ob.data
        protected += _contact(ob)
        v = _points(me)
        assert np.isfinite(v).all() and 'UVMap' in me.uv_layers
        idx = np.empty(len(me.loops), np.int32)
        starts = np.empty(len(me.polygons), np.int32)
        mat = np.empty_like(starts)
        me.loops.foreach_get('vertex_index', idx)
        me.polygons.foreach_get('loop_start', starts)
        me.polygons.foreach_get('material_index', mat)
        lo = np.minimum.reduceat(v[idx], starts, axis=0)
        hi = np.maximum.reduceat(v[idx], starts, axis=0)
        if name == WALK:
            for layer in ('End grain', 'Painted arrises', 'bevel_weight_edge'):
                assert layer in me.attributes
            metals = [me.materials.find(key) for key in (POLISH, ENAMEL, NICKEL)]
            assert min(metals) >= 0
            tube = np.isin(mat, metals)
            # 572 leans on the long unbroken part of the mahogany cap.
            hand_rest = ((lo[:, 0] < 3.70) & (hi[:, 0] > 4.32) &
                         (lo[:, 1] < 81.211) & (hi[:, 1] > 81.369) &
                         (abs(hi[:, 2]-5.7685) < .00001) & (abs(lo[:, 2]-5.7685) < .00001))
            assert hand_rest.sum() == 1
        for c, left, right, _, _ in BAYS:
            inside = ((lo[:, 0] < c+.289) & (hi[:, 0] > c-.289) &
                      (lo[:, 1] < 81.40) & (hi[:, 1] > 81.035) &
                      (lo[:, 2] < 5.85) & (hi[:, 2] > 4.91))
            assert not inside.any(), (name, c, 'blocked passage')
            if name == TRIM:
                for x in (left, right):
                    for h in SLEEVES:
                        q = v[(abs(v[:, 0]-x) < .05) & (abs(v[:, 2]-h) < .04) & (v[:, 1] < 81.4)]
                        assert len(q) == 56 and abs(q[:, 1].mean()-_depth(h)) < .005
                continue
            facing = ((lo[:, 0] < c+.27) & (hi[:, 0] > c-.27) &
                      (hi[:, 2] > 4.414) & (lo[:, 2] < 4.780) & tube)
            assert facing.any() and hi[facing, 1].max() < 80.97, 'stile intersects fascia'
            cross = (mat == me.materials.find(ENAMEL)) & (lo[:, 0] < c) & (hi[:, 0] > c)
            for i in range(14):
                z = FIRST+i*PITCH
                rung = cross & (abs(lo[:, 2]-z) < .025)
                assert rung.sum() == 16 and abs(hi[rung, 1].max()-_depth(z)-.023) < .00002
            for x in (left, right):
                bracket = v[(abs(v[:, 0]-x) < .076) & (v[:, 1] < 81.16) & (abs(v[:, 2]-4.62) < .175)]
                assert bracket[:, 1].min() < 80.9 and bracket[:, 1].max() > 81.145
    return dict(openings=2, renewed_rungs=28, protected_vertices=protected)
