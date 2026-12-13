"""The south face of the causeway and its pocket beach, in survey metres.

Replace the open photogrammetry patches on this bank with an infill of
individual stones. All geometry is instanced from specimens already in
the file. Nothing here runs during playback.
"""
from math import cos, sin, pi, sqrt
from random import Random

import bpy
import numpy as np
from mathutils import Euler, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


def _read(collection, key, columns=3):
    a = np.empty((len(collection), columns), np.int32 if columns == 1 else np.float32)
    collection.foreach_get(key, a.ravel())
    return a if columns != 1 else a[:, 0]


def _field(me):
    return (_read(me.vertices, 'co'),
            _read(me.attributes['Stone'].data, 'value', 1),
            _read(me.attributes['Aspect'].data, 'vector'),
            _read(me.attributes['Inclination'].data, 'vector'))


def _write(me, contents):
    points, indices, scales, angles = contents
    if len(points) < len(me.vertices):
        me.clear_geometry()
    if len(points) > len(me.vertices):
        me.vertices.add(len(points) - len(me.vertices))
    me.vertices.foreach_set('co', np.ascontiguousarray(points, 'f').ravel())
    for key, values in [('Stone', indices), ('Aspect', scales), ('Inclination', angles)]:
        scalar = key == 'Stone'
        attr = me.attributes.get(key)
        if attr is None:
            attr = me.attributes.new(key, 'INT' if scalar else 'FLOAT_VECTOR', 'POINT')
        attr.data.foreach_set('value' if scalar else 'vector',
                              np.ascontiguousarray(values, 'i' if scalar else 'f').ravel())
    me.update()


def _terrain(sc):
    # Use the final, jittered triangles, not the regular survey raster. The
    # small difference is often larger than a whole pebble on the sand.
    me = sc.objects['Point Lobos • the lee of the headland'].data
    xyz = _read(me.vertices, 'co')
    x, y, _ = xyz.T
    crop = (x > -58.) & (x < -17.) & (y > -64.) & (y < -16.)
    tri = _read(me.loops, 'vertex_index', 1).reshape(-1, 3)
    tri = tri[crop[tri].all(axis=1)]
    remap = np.cumsum(crop, dtype=np.int32) - 1
    tree = BVHTree.FromPolygons(xyz[crop].tolist(), remap[tri].tolist(), all_triangles=True)

    def height(x, y):
        hit = tree.ray_cast((x, y, 20.), (0., 0., -1.), 30.)[0]
        return hit.z if hit is not None else -10.

    return height


def _specimens(group):
    # Names start with a zero-padded instance number, the order used by
    # Collection Info / Separate Children in the existing placement nodes.
    objects = sorted(bpy.data.collections['Specimens • ' + group].objects,
                     key=lambda obj: obj.name)
    pieces = [_read(o.data.vertices, 'co') for o in objects]
    # Whole, small scans. Avoid the one-sided sheets and the high-poly
    # specimens intended for the large blocks on the skyline.
    small = [i for i, o in enumerate(objects)
             if o.name.endswith('_2') and ('rock_moss_set_02' in o.name or
                 any(tag in o.name for tag in ('rock_09', 'set_01_3', 'set_01_4',
                                                'set_01_5', 'boulder_04')))]
    assert small
    return pieces, small


def _face(x):
    q = min(1., max(0., (-x - 6.55) / 57.77))
    return -22.31 + .47*q + 2.66*q*q


def _angles(x, y, size, bed, rng, beach):
    reach = max(.19, .37*size)
    v = Vector((bed(x-reach, y)-bed(x+reach, y),
                bed(x, y-reach)-bed(x, y+reach), 2.*reach)).normalized()
    # A preferred bedding plane, but no preferred orientation in its plane.
    wobble = .12 if beach else .31
    tumble = Euler((rng.gauss(0., wobble), rng.gauss(0., wobble),
                    rng.uniform(-pi, pi))).to_quaternion()
    return tuple((v.to_track_quat('Z', 'Y') @ tumble).to_euler('XYZ'))


def _settle(cloud, x, y, z, angles, bed, expose):
    """Place a real portion of the clast on either side of the surface."""
    local = cloud @ np.asarray(Euler(angles).to_matrix(), dtype='f').T
    bottom, top = local[local[:, 2].argmin()], local[local[:, 2].argmax()]
    lo = bed(x+top[0], y+top[1]) - top[2]
    hi = bed(x+bottom[0], y+bottom[1]) - bottom[2]
    if hi <= lo:
        return None
    target = z - top[2] + expose * (top[2]-bottom[2])
    return float(min(hi - .20*(hi-lo), max(lo + .18*(hi-lo), target)))


def _body(p, cloud, turn):
    return (np.array(p, dtype='f'), _radius(cloud),
            cloud @ np.asarray(Euler(turn).to_matrix(), dtype='f').T)


def _separate(body, other):
    # A sphere test alone wastes a great deal of space between flat stones.
    # Accept only when there is a plane between the *actual* two scans.
    p, r, points = body
    q, s, vertices = other
    delta = p - q
    d2 = float(delta @ delta)
    if d2 > (r+s+.003)**2:
        return True
    reach = (vertices @ delta).max() - (points @ delta).min()
    return d2 > reach + .003*sqrt(d2)


class _Packing:
    """Reject overlaps with old and new blocks, including those at grade."""
    def __init__(self, occupied):
        self.fixed = KDTree(len(occupied))
        self.occupied = occupied
        self.loose = {}
        self.step = .74
        self.largest = 0.
        self.reach = max(r for _, r, _ in occupied)
        for i, (p, _, _) in enumerate(occupied):
            self.fixed.insert(p, i)
        self.fixed.balance()

    def reserve(self, body):
        p, r, _ = body
        for _, i, d in self.fixed.find_range(p, self.reach + r + .003):
            old = self.occupied[i]
            if d < old[1] + r + .003 and not _separate(body, old):
                return False
        u, v = (int(t // self.step) for t in p[:2])
        n = 1 + int((self.largest + r + .003) // self.step)
        for i in range(u-n, u+n+1):
            for j in range(v-n, v+n+1):
                for other in self.loose.get((i, j), ()):
                    if not _separate(body, other):
                        return False
        self.largest = max(self.largest, r)
        self.loose.setdefault((u, v), []).append(body)
        return True


def _candidates(rng, anchors):
    # Blocky fragments in the holes between boulders. Break up the bands of
    # similar material with several scales of change along the embankment.
    for _ in range(34400):
        x = rng.uniform(-55.7, -20.3)
        d = rng.uniform(2.42, 6.94)
        bias = .54 + .26*sin(1.63*x + .79*d) + .20*cos(.45*x - 2.87*d)
        if rng.random() < .29 + .71*bias:
            yield False, .068 * 11.9**rng.random(), x, _face(x)-d
    # Small broken fans behind some of the stones at the limit of the wash.
    # Keep open sand between them. The longer axis runs along the beach.
    for x, y, size in anchors:
        if rng.random() > min(.81, .16 + 1.9*size):
            continue
        scale = rng.uniform(.17, .56)
        for _ in range(rng.randint(3, 12)):
            dx, dy = rng.gauss(0., .61*scale), rng.gauss(0., scale)
            yield True, min(.089, size*.66)*rng.uniform(.33, 1.), x+dx, y+dy


def _radius(cloud):
    return sqrt(float(np.einsum('ij,ij->i', cloud, cloud).max()))


def apply(sc):
    """Seat the foreground rubble once, after outcrop.armouring and stacks."""
    sheets = sc.objects['Slabs along the top of the sea wall'].data
    sites = _field(sheets)
    x, y, _ = sites[0].T
    remove = (x > -64.) & (x < -18.) & (y > -27.) & (y < -20.)
    if not remove.any():
        return
    # These five scans were cut through the surface of the sloping bank.
    # Their raw perimeter projects up to two metres out of the south face.
    assert remove.sum() == 5
    _write(sheets, [v[~remove] for v in sites])

    rng = Random(18981106)
    bed = _terrain(sc)
    anchors, occupied, mobile = [], [], []
    wall = sc.objects['Footings and breakwaters • blocks'].data
    beach = sc.objects['Scree • blocks at the foot of the cliff'].data

    def place(group, me):
        blocks, small = _specimens(group)
        positions, indices, scale, angles = contents = _field(me)
        xx, yy, _ = positions.T
        near = (xx > -58.) & (xx < -18.) & (yy > -62.) & (yy < -19.)
        for i in np.flatnonzero(near):
            x, y, z = map(float, positions[i])
            cloud = blocks[indices[i]] * scale[i]
            r = _radius(cloud)
            if (me == beach and -45. < x < -24.1 and -59.5 < y < -29.4
                    and 1.25 < z < 2.37 and r < .33):
                mobile.append((r, i))
                continue
            if -55.8 < x < -20.2 and _face(x)-7. < y < _face(x)-2.3 and z > 1.35:
                floor = bed(x, y)
                if z > floor + .39*r:
                    level = _settle(cloud, x, y, floor, angles[i], bed, .61)
                    if level is not None:
                        positions[i, 2] = min(z, level)
            elif -55.8 < x < -20.2 and -32. < y < _face(x)+2.9 and z > 1.35:
                # The crest and the ends keep their outline. Tuck in a chip
                # whose underside misses the final survey triangles.
                floor = bed(x, y)
                if z > floor + .39*r:
                    _, _, local = _body(positions[i], cloud, angles[i])
                    support = local[np.argpartition(local[:, 2], 24)[:24]]
                    gap = min(z+dz-bed(x+dx, y+dy) for dx, dy, dz in support)
                    if gap > -.018*r:
                        positions[i, 2] -= gap + .074*r
            occupied.append(_body(positions[i], blocks[indices[i]] * scale[i], angles[i]))
        return contents, blocks, small

    beach_data, chips, _ = place('worn', beach)
    wall_data, blocks, small = place('set_rocks', wall)
    packing = _Packing(occupied)
    positions, indices, scale, angles = beach_data
    # Seat the larger pebbles first. Where two old positions coincide, look
    # for the first free patch of sand within a few stone widths.
    for r, i in sorted(mobile, reverse=True):
        x, y, _ = map(float, positions[i])
        s = scale[i] * np.array([1., 1., rng.uniform(.69, .95)], 'f')
        flat = chips[indices[i]] * s
        for trial in range(24):
            a = rng.uniform(-pi, pi)
            gap = min(1.12, trial*(.033 + .41*r))
            u, v = x + gap*cos(a), y + gap*sin(a)
            z = bed(u, v)
            if not 1.21 < z < 2.44:
                continue
            turn = _angles(u, v, 2*r, bed, rng, True)
            level = _settle(flat, u, v, z, turn, bed, rng.uniform(.37, .66))
            if level is None or not packing.reserve(_body((u, v, level), flat, turn)):
                continue
            positions[i] = (u, v, level)
            angles[i], scale[i] = turn, s
            anchors.append((u, v, 2*r))
            break
        else:
            # An isolated specimen beyond the usable strand stays in place.
            packing.reserve(_body(positions[i], chips[indices[i]] * scale[i], angles[i]))
    _write(beach, beach_data)

    span = {k: np.ptp(blocks[k], axis=0).max() for k in small}
    additions = []
    for sand, size, x, y in sorted(_candidates(rng, anchors), key=lambda a: -a[1]):
        z = bed(x, y)
        if sand:
            if size < .025 or z < 1.32 or z > 2.59 or y > -29. or x > -21.8:
                continue
        elif z < 1.67 or z > 4.13:
            continue
        k = rng.choice(small)
        s = size/span[k] * np.array([rng.uniform(.88, 1.12), rng.uniform(.87, 1.09),
                                    rng.uniform(.66, .94) if sand else rng.uniform(.91, 1.27)], 'f')
        cloud = blocks[k] * s
        turn = _angles(x, y, size, bed, rng, sand)
        level = _settle(cloud, x, y, z, turn, bed,
                        rng.uniform(.36, .64) if sand else rng.uniform(.60, .80))
        if level is None:
            continue
        p = (x, y, level)
        if packing.reserve(_body(p, cloud, turn)):
            additions.append((p, k, s, turn))
    if additions:
        wall_data = [np.concatenate((a, np.asarray(b)), axis=0)
                     for a, b in zip(wall_data, zip(*additions))]
    _write(wall, wall_data)
    print('SUTRO  Causeway • fitted', len(additions), 'stones including',
          sum(p[1] < -29. for p, *_ in additions), 'on the strand', flush=True)
