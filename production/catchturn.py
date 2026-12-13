"""The springboard swimmer breaking the surface.

Anatomical coordinates are left, back, up in the bind pose. The swim runs
west (-X), the left side facing the camera (-Y). Distances in metres,
angles in degrees and times in frames at 24 fps. Apply once, before
sampling water or air emitters. The rig has no runtime Python dependencies.
It keeps all body and accessory vertex indices, the modifier order, and
the original take through the water entry and after the swimmer leaves.
"""
import numpy as np
from slowpull import X, Y, Z, basis, inverse, move, matrix, quaternion, unit, xyz
from toboggan import _through, _ease, _rows, _BONES
from swanfall import pose

BODY = 'Spring dive'
DETAIL = 'Approach • hair and beads'
FIRST, LAST = (float(np.float32(x)) for x in (428.14, 489.464))


def smooth(t, a, b):
    u = np.clip((t-a)/(b-a), 0., 1.)
    return u**3*(10.-15.*u+6.*u*u)


def arc(t, a, b, c, d):
    return smooth(t, a, b)*smooth(t, d, c)


def path(t, marks, width=.48):
    # A little inertia on changes of direction, including in between frames.
    return (.6*_through(t, marks) + .2*_through(t-width, marks) + .2*_through(t+width, marks))


def join(original, target, weight):
    goal = quaternion(target)
    norm = np.linalg.norm(original, axis=-1, keepdims=True)
    sign = np.where(np.sum(goal*original, axis=-1, keepdims=True) < 0., -1., 1.)
    a = weight[..., None]
    mixed = unit((1.-a)*original/norm+a*goal*sign)*norm
    return np.where(a > 0., mixed, original)


def axes(v, k):
    # Rest transforms of the arm, palm, thigh and shin. The two-bone
    # chain is coplanar in these frames before pronating the forearm.
    a, b, h, t, u = v[k:k+5]
    A = basis(a, b).T
    B = X(np.rad2deg(np.arccos(unit(a) @ unit(b)))) @ A
    H = basis(h, -A[1]).T
    front = [0., -1., 0.]
    return A, B, H, basis(t, front).T, basis(u, front).T


def body_line(f, sk, loc, root, local):
    # Counter-rotation at the waist. As the right arm breaks out, the
    # right shoulder rises. The pelvis follows. This reverses on the left
    # recovery. Keep the chin at its existing height in the bow wave.
    old, base = pose(sk, local)
    R = matrix(root)
    face = np.array([.0, -.1266, .0133])
    mouth = move(R, old[:, 5]+move(base[:, 5], face))
    roll, neck, pitch, surge, breath = path(f, [
        # frame, shoulder roll, look toward air, chin lift, surge and air gap (mm)
        (431.,  0.,  0.,  0.,  0.,  0.),
        (437., -2., -1.,   .5, 2.,  0.),
        (443., -6., -2.,  1.,  4.,  0.),
        (447.,-11.,  1.,  2., -3.,  0.),
        (451., -7.,  2.,  1.,-11., -2.),
        (454.,  1.,  4., -2.,  6.,  1.),
        (458., 10.,  7., -3., 14.,  4.),
        (461., 13., 10., -2.,  9.,  7.),
        (464., 12.,  9.,   .5,-4.,  4.),
        (468.,  6.,  4.,  1.,-10.,  0.),
        (472.,  1., -3.,  0., -6., -4.),
        (476., -7., -4., -1., 10., -1.),
        (481.,-10., -2.,  1.,  8.,  0.),
        (487.,  0.,  0.,  0.,  0.,  0.),
    ], .65)
    live = arc(f, 431., 442., 476., 488.6)
    # Reduce the lateral sweep of the hips as they come level with the
    # surface. The long axis of the chest banks over the loaded forearm.
    bank = R[:, 1, 0]
    axial = np.rad2deg(np.arctan2(R[:, 1, 2], -bank))
    hip_roll = np.interp(f-1.3, f, roll)
    adjusted = R @ Y(.385*axial) @ Z(.39*hip_roll)
    r = join(root, adjusted, live)
    q = local.copy()
    for j, w in ((1, .19), (2, .36), (3, .45)):
        twist = w*(roll-.39*hip_roll)
        q[:, j] = join(q[:, j], matrix(q[:, j]) @ Z(twist), live)
    for j, w in ((4, .46), (5, .54)):
        aim = matrix(q[:, j]) @ Z(w*(neck-.58*roll)) @ X(-w*pitch)
        q[:, j] = join(q[:, j], aim, live)
    points, frame = pose(sk, q)
    p = loc.copy()
    p[:, 0] -= .001*surge*live
    current = move(matrix(r), points[:, 5]+move(frame[:, 5], face))
    p[:, 1] += .19*(mouth[:, 1]-current[:, 1])*live
    p[:, 2] += (mouth[:, 2]-current[:, 2]+.001*breath)*live
    return p, r, q


# Swing of the wrist from the shoulder (forward, outside, up in cm),
# elbow angle from full extension, elbow guide (back, outside, up),
# clavicle lift and forward reach, forearm rotation and hand flexion,
# hand deviation.
LEFT = [
    (429., 49.,  -9., -3.,  5.,  .0,-.25,-1., 19., 13., -26.,  0.,  0.),
    (431., 49.,  -8.,  3.,  6., -.1, .08,-1., 19., 13., -28.,  0.,  0.),
    (433., 49.,  -7.,  8.,  7., -.2, .22,-1., 19., 13., -29.,  0.,  0.),
    (438., 48.,  -6., 14., 11., -.4, .84,-.6, 18., 14., -23.,  8.,  2.),
    (442., 47.,  -2., 11., 17., -.4,1.00,-.2, 17., 15., -12., 11.,  2.),
    (445., 45.,   2.,  2., 29., -.2,1.00, .2, 15., 15.,   7., 14.,  0.),
    (447., 40.,   4.,-12., 43., -.2,1.00, .4, 12., 14.,  17., 14., -2.),
    (449., 30.,   4.,-29., 58., -.2,1.00, .5,  8., 12.,  18., 11., -4.),
    (451., 10.,   2.,-40., 70., .2,1.00, .4,  5.,  8.,  -4.,  8., -3.),
    (453.,-13.,   0.,-42., 64., .7, .86, .4,  3.,  4., -33.,  4., -1.),
    (455.,-33.,   1.,-32., 47., .8, .77, .6,  1.,  0., -46., -2.,  3.),
    (457.,-44.,   3.,-24., 28., .6, .62, .9,  0., -3., -43., -8.,  4.),
    (459.,-44.,   8.,-14., 48., .3, .47,1.1,  2., -5., -15., -1.,  5.),
    (461.,-37.,  15., -5., 73., .0, .33,1.1,  4., -4.,   3.,  8.,  4.),
    (464.,-18.,  25.,  7., 99.,-.1,-.10,1.1,  7., -1.,  29., 13.,  2.),
    (467.,  4.,  30., 14.,104., .3,-.18,1.0, 10.,  3.,  36., 16.,  5.),
    (470., 26.,  20., 19., 86., .6, .23,1.0, 13.,  8.,  23., 11.,  2.),
    (473., 43.,   5., 12., 49., .1, .86, .6, 17., 13.,   3.,  6., -3.),
    (476., 49.,  -8., -5., 19.,-.3,1.00, .4, 19., 15., -20.,  5., -6.),
    (479., 47.,  -7.,-14., 29.,-.3,1.00, .4, 17., 14., -29., 10., -5.),
    (483., 38.,  -4.,-29., 48.,-.2,1.00, .3, 14., 13., -24., 14., -3.),
    (487., 25.,  -6.,-37., 64., .0,1.00, .0, 10., 11., -19., 15., -1.),
]
RIGHT = [
    (429., 49.,  -9.,-10.,  5.,  .0,-.24,-1., 20., 13., -26.,  0.,  0.),
    (431., 49.,  -8., -6.,  6., -.1, .08,-1., 20., 14., -28.,  0.,  0.),
    (433., 48.,  -7.,  2.,  6., -.2, .22,-1., 20., 14., -28.,  0.,  0.),
    (438., 44.,  -8., 22., 10., -.4, .95,-.5, 19., 14., -28.,  7.,  1.),
    (441., 41.,  -8., 23., 19., -.1,1.00, .3, 18., 11.,  -4.,  7.,  3.),
    (444., 36.,  -6., 20., 48.,  .2, .93, .7, 16.,  8.,  20., 10.,  5.),
    (447., 27.,  -6., 14., 82.,  .5, .69,1.0, 13.,  5.,  36., 17.,  6.),
    (449., 24.,  -4., 16., 88.,  .5, .59,1.0, 12.,  5.,  40., 19.,  4.),
    (451., 32.,  -4., 17., 70.,  .4, .69, .9, 14.,  9.,  31., 14.,  1.),
    (453., 45.,  -8.,  7., 38.,  .1, .91, .7, 17., 14.,  16.,  6., -2.),
    (455., 50., -10., -5., 16., -.2,1.00, .4, 19., 16.,   7.,  0., -3.),
    (457., 50.,  -8., -9., 15., -.3,1.00, .3, 19., 16.,   4.,  2., -4.),
    (460., 46.,  -6.,-16., 26., -.3,1.00, .4, 18., 16.,   9.,  9., -3.),
    (463., 38.,  -5.,-26., 46., -.3,1.00, .5, 15., 15.,  19., 13.,  2.),
    (466., 25.,  -4.,-32., 69., -.2,1.00, .6, 11., 12.,  24., 12.,  4.),
    (469.,  9.,  -6.,-38., 78.,  .1,1.00, .5,  8.,  8.,   8., 10.,  2.),
    (471., -4.,  -8.,-40., 73.,  .4,1.00, .4,  6.,  5., -16.,  5.,  1.),
    (474.,-24.,  -5.,-36., 57.,  .8, .81, .5,  3.,  1., -26.,  0., -2.),
    (477.,-42.,   4.,-25., 32.,  .7, .56, .9,  1., -3., -29., -5., -3.),
    (480.,-44.,  10.,-13., 48.,  .2, .38,1.1,  2., -4., -13.,  1.,  2.),
    (483.,-31.,  22.,  3., 86., -.1, .06,1.1,  5., -3.,  15., 10.,  5.),
    (486.,-12.,  29., 10.,100.,  .1,-.23,1.0,  7.,  0.,  32., 16.,  5.),
    (489., 10.,  30., 15.,102.,  .4,-.27,1.0, 10.,  4.,  36., 16.,  4.),
]


def arm(f, s, bones, chest, q, notes):
    # From a target reach and the interior elbow angle, form a triangle
    # using the actor's actual upper arm and forearm lengths. Neither bone
    # stretches. The pole travels outside and above the hand on the catch.
    j = 7 if s > 0. else 14
    A, B, H, _, _ = axes(bones, j)
    u, v = np.linalg.norm(bones[j:j+2], axis=-1)
    ahead, width, up, flexion, back, side, high, lift, reach, spin, tip, dev = path(
        f, LEFT if s > 0. else RIGHT, .57)
    d = unit(xyz(-ahead, -s*width, up))
    pole = xyz(back, -s*side, high)
    raw = pole-np.sum(pole*d, axis=-1)[:, None]*d
    n = unit(raw)
    b = np.deg2rad(flexion)
    a = np.arctan2(v*np.sin(b), u+v*np.cos(b))
    upper = d*np.cos(a)[:, None]+n*np.sin(a)[:, None]
    lower = d*np.cos(b-a)[:, None]-n*np.sin(b-a)[:, None]
    humerus = basis(upper, lower)
    radius = basis(lower, -upper)
    collar = Z(-s*reach) @ Y(-s*lift)
    start = chest @ collar
    # Pronate throughout the forearm. The slightly curved fingers of
    # the rest mesh already sit 13 degrees in front of the hand bone.
    forearm = radius @ Z(s*.48*spin) @ B
    hand = radius @ Z(s*spin) @ Y(s*(tip-13.)) @ X(dev) @ H
    poses = [collar, inverse(start) @ humerus @ A,
             A.T @ inverse(humerus) @ forearm, inverse(forearm) @ hand]
    for k, target in enumerate(poses):
        on = arc(f, FIRST, 431.7, 476., 487.5) if k == 3 else arc(f, FIRST, 431.75, 476., 487.5)
        q[:, j+k-1] = join(q[:, j+k-1], target, on)
    # As the hands unstack, clear the wrists vertically before separating
    # the arms. Carry the upper hand over the lower through the release.
    if s < 0.:
        untuck = -6.56*arc(f, FIRST, 429.99, 430., 432.98)
        target = inverse(start) @ Y(untuck) @ start @ matrix(q[:, j])
        q[:, j] = join(q[:, j], target, (untuck != 0.).astype(float))
    if notes is not None:
        notes[s] = (humerus, radius, hand, np.linalg.norm(raw, axis=1))


# The near heel draws up, the far heel rises into the spray, then the
# knees close. Each ankle follows its shin with a different delay.
NEAR = [
    # frame, hip flexion, knee flexion, opening, thigh rotation, point,
    # toe out, inversion
    (429.,  2.,  4., -2.,   1., 44.,  2., -3.),
    (435.,  3.,  7., -1.,   2., 48.,  3., -2.),
    (441.,  5.,  9.,  1.,   4., 41.,  4., -3.),
    (445.,  7., 17.,  3.,   6., 34.,  6., -4.),
    (448., 10., 27.,  5.,   8., 30.,  9., -6.),
    (450., 17., 39.,  8.,   7., 23., 13., -6.),
    (452., 28., 60., 11.,   4., 16., 16., -4.),
    (454., 38., 76., 13.,   1.,  8., 20., -2.),
    (456., 34., 64., 11.,  -4., -2., 19.,  3.),
    (458., 22., 32.,  8.,  -6.,  5., 12.,  5.),
    (460., 10., 10.,  4.,  -5., 26.,  6.,  4.),
    (462.,  4.,  5.,  2.,  -2., 44.,  1.,  0.),
    (465.,  2.,  7.,  0.,   0., 49., -4., -4.),
    (468.,  5., 11.,  0.,   1., 38., -3., -2.),
    (473., 10., 17.,  2.,   3., 31.,  2.,  1.),
    (478., 12., 16.,  4.,   6., 28.,  3.,  2.),
    (484.,  6., 12.,  3.,   9., 30.,  1.,  1.),
]
FAR = [
    (429.,  2.,  3., -2.,   1., 44.,  2.,  4.),
    (435.,  1.,  4., -2.,   0., 45.,  1.,  3.),
    (440.,  3.,  7., -2.,   0., 42.,  2.,  2.),
    (445., 10., 11.,  1.,   2., 37.,  4.,  2.),
    (448., 10., 16.,  3.,   6., 31.,  8.,  3.),
    (451.,  0., 24., 11.,   7., 27., 11.,  5.),
    (453., -8., 28., 18.,   6., 18., 13.,  5.),
    (455.,-12., 28., 21.,   5., 11., 15.,  1.),
    (457.,-13., 23., 20.,   2., 15., 12., -4.),
    (459.,-10., 18., 16.,  -2., 26.,  8., -6.),
    (461., -5., 12.,  9.,  -4., 37.,  4., -4.),
    (464.,  0.,  5.,  3.,  -4., 44.,  1.,  0.),
    (468.,  3.,  4.,  1.,  -1., 41.,  0.,  2.),
    (473.,  4.,  7.,  2.,   2., 35.,  2.,  2.),
    (478.,  1.,  8.,  4.,   5., 33.,  2.,  1.),
    (484.,  4.,  9.,  4.,   7., 31.,  1., -1.),
]


def legs(f, s, bones, q):
    j = 10 if s > 0. else 17
    _, _, _, T, S = axes(bones, j-3)
    hip, knee, spread, twist, tip, turn, cant = path(f, NEAR if s > 0. else FAR, .75)
    thigh = Y(-s*spread) @ X(-hip) @ Z(s*twist) @ T
    shin = T.T @ X(knee) @ S
    ankle = S.T @ Z(s*turn) @ X(tip) @ Y(s*cant)
    active = arc(f, FIRST, 435., 474., 487.)
    for k, target in enumerate((thigh, shin, ankle)):
        q[:, j+k] = join(q[:, j+k], target, active)


def swim(f, sk, loc, root, local, notes=None):
    p, r, q = body_line(f, sk, loc, root, local)
    bones = sk[:, 1]-sk[:, 0]
    chest = matrix(r) @ pose(sk, q)[1][:, 3]
    for s in (1., -1.):
        arm(f, s, bones, chest, q, notes)
        legs(f, s, bones, q)
    return p, r, q


def bake(curve, f, values, hold=None):
    """A sampled linear channel with the old take on either side."""
    import bpy

    old = _rows(curve)
    rows = np.r_[old[old[:, 0] < f[0]], np.c_[f, values], old[old[:, 0] > f[-1]]].astype('f')
    assert np.isfinite(rows).all() and np.min(np.diff(rows[:, 0])) > 0.
    k = curve.keyframe_points
    enum = bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items
    modes = np.full(len(rows), enum['LINEAR'].value, dtype=np.int32)
    if hold is not None:
        modes[rows[:, 0] == hold] = enum['CONSTANT'].value
    k.clear()
    k.add(len(rows))
    k.foreach_set('co', rows.ravel())
    k.foreach_set('interpolation', modes)
    curve.update()
    assert len(k) == len(rows), (curve.data_path, len(k), len(rows))
    assert np.array_equal(_rows(curve), rows)


def branch(f, value):
    """Choose a continuous quaternion lift, preserving both boundary keys."""
    if value.shape[-1] != 4:
        return f, value, None
    dots = np.sum(value[:-1]*value[1:], axis=1)
    assert np.min(abs(dots)) > .93
    if np.min(dots) > 0.:
        return f, value, None
    value = value.copy()
    changes = np.cumprod(np.sign(dots))
    value[1:] *= changes[:, None]
    if changes[-1] > 0.:
        return f, value, None
    # Removing a full turn changes the quaternion sign on the rest of
    # the action. Match it to the old take after the swimmer leaves
    # camera. The two signs represent the same physical orientation.
    # Hold for 1/64 frame so the four components cannot interpolate
    # through zero and Blender keeps both keys on an action update.
    guard = np.float32(489.)
    k = int(np.searchsorted(f, guard))
    assert f[k] == guard
    value[k+1:] *= -1.
    f = np.insert(f, k+1, guard+1./64.)
    value = np.insert(value, k+1, -value[k], axis=0)
    return f, value, guard


def rig_action(rig):
    assert rig.rotation_mode == 'QUATERNION'
    action = rig.animation_data.action
    assert action.users == 1
    groups = {}
    for curve in action.fcurves:
        groups.setdefault(curve.data_path, []).append(curve)
    knots = np.unique(np.concatenate([_rows(c)[:, 0] for c in action.fcurves]))
    f = np.unique(np.r_[knots[(knots >= FIRST) & (knots <= LAST)], np.arange(428.25, 489.26, .25)])
    assert f[0] == FIRST and f[-1] == LAST

    def read(path, prop):
        channels = sorted(groups[path], key=lambda c: c.array_index)
        assert len(channels) == len(prop) and all(not c.modifiers for c in channels)
        return np.stack([np.interp(f, *_rows(c).T) for c in channels], axis=1)

    stepped = []

    def write(path, before, after):
        if np.max(abs(after-before)) < 1.e-8:
            return 0
        assert np.max(abs(after[[0, -1]]-before[[0, -1]])) < 1.e-9
        t, values, hold = branch(f, after)
        if hold is not None:
            stepped.append(path)
        for c in groups[path]:
            assert all(k.interpolation == 'LINEAR' for k in c.keyframe_points)
            bake(c, t, values[:, c.array_index], hold)
        return len(groups[path])

    poses = [rig.pose.bones[name] for name in _BONES]
    keys = [b.path_from_id('rotation_quaternion') for b in poses]
    sk = np.array([[tuple(b.bone.head_local), tuple(b.bone.tail_local)] for b in poses])
    rest = np.stack([np.array(b.bone.matrix_local.to_3x3()) for b in poses])
    input_q = np.stack([read(k, b.rotation_quaternion) for k, b in zip(keys, poses)], axis=1)
    local = input_q.copy()
    local[..., 1:] = np.einsum('fji,jki->fjk', input_q[..., 1:], rest)
    loc = read('location', rig.location)
    root = read('rotation_quaternion', rig.rotation_quaternion)
    p, r, q = swim(f, sk, loc, root, local)
    count = write('location', loc, p)+write('rotation_quaternion', root, r)
    for j, key in enumerate(keys):
        delta = q[:, j]-local[:, j]
        delta[:, 1:] = delta[:, 1:] @ rest[j]
        count += write(key, input_q[:, j], input_q[:, j]+delta)
    action.update_tag()
    rig.update_tag()
    info = dict(frames=(FIRST, LAST), samples=len(f), curves=count, steps=stepped)
    return info, sk, f, q


# Long axis of the middle finger, across the knuckles, and into the
# palm. The bather has a separate thumb pose on each side.
PALM = {
    1: np.array([[.32509309, .34302907, -.88127495],
                 [-.64566830, .76139783, .05818762],
                 [-.69096088, -.55009491, -.46900817]]),
    -1: np.array([[-.32509309, -.33948101, .88264780],
                  [-.64566830, .76162575, .05512411],
                  [-.69096088, -.55197723, -.46679139]]),
}
# frame, thumb opposition, finger adduction, reach, and toe extension.
# These are independent of the old resting curl already on the figure.
LH = [
    (428.75, .00, .00,  .00,  .00),
    (433.0, .82, .81,  .74, -.25),
    (438.0, .94, .93,  .82, -.39),
    (443.0, .73, .64,  .54,  .07),
    (447.0, .84, .78,  .66,  .21),
    (450.0, .94, .94,  .53,  .56),
    (453.0, .78, .88,  .18,  .37),
    (455.4, .57, .61,  .23, -.18),
    (458.0, .49, .45,  .60, -.69),
    (461.0, .31, .31, -.26, -.26),
    (464.5, .50, .54, -.58,  .57),
    (469.0, .67, .69, -.07,  .09),
    (474.0, .94, .98,  .96, -.22),
    (478.0, .85, .81,  .71,  .05),
    (482.0, .78, .72,  .38,  .23),
    (488.5, .00, .00,  .00,  .00),
]
RH = [
    (428.75, .00, .00,  .00,  .00),
    (433.5, .78, .80,  .68, -.32),
    (438.0, .93, .86,  .68, -.10),
    (442.0, .68, .53,  .41,  .09),
    (446.5, .38, .43, -.22,  .23),
    (449.0, .51, .54, -.32, -.08),
    (451.0, .74, .72,  .32, -.37),
    (453.4, .96, .97,  .89,  .14),
    (456.0, .89, .95,  .85,  .58),
    (459.0, .72, .65,  .34,  .26),
    (462.0, .75, .76,  .58, -.42),
    (465.0, .91, .89,  .78, -.31),
    (469.0, .97, .86,  .48,  .06),
    (472.0, .83, .81,  .21,  .25),
    (476.0, .58, .53,  .41, -.12),
    (479.3, .44, .34,  .07,  .10),
    (482.0, .36, .41, -.33,  .08),
    (488.5, .00, .00,  .00,  .00),
]


def digits(vertices, sk):
    fields = np.zeros((4, len(vertices), 3), dtype=np.float32)
    for s, j in ((1, 9), (-1, 16)):
        sel = vertices[:, 0]*s > .431
        pts = (vertices[sel]-sk[j, 0]) @ PALM[s]
        x, y, z = pts.T
        # Thumb, metacarpals, and four fingers are fitted separately.
        # Rotate the thumb in two planes from the base of the thenar pad.
        th = _ease(.71*z-.70*y-.17*(x-.053), .023, .072)
        th *= _ease(x, .021, .071)*_ease(x, .142, .114)
        pin = np.array([.052, -.043, .013])
        a, b, h = (pts-pin).T
        e = np.deg2rad((34. if s == 1 else 36.)*th)
        p = np.deg2rad((9. if s == 1 else 16.)*th)
        a, h = a*np.cos(e)+h*np.sin(e), h*np.cos(e)-a*np.sin(e)
        a, b = a*np.cos(p)-b*np.sin(p), b*np.cos(p)+a*np.sin(p)
        fields[0, sel] = (xyz(a, b, h)+pin-pts) @ PALM[s].T

        index = _ease(y, -.030, -.037)
        ring = _ease(y, -.007, .000)
        pinky = _ease(y, .018, .025)
        palm = (1.-th)*_ease(x, .063, .103)
        base = .103-.012*pinky-.004*ring
        spread = .0054*index-.0034*ring-.0024*pinky+.0004
        shift = spread*_ease(x, base+.012, .172-.018*pinky)*palm
        fields[1, sel] = xyz(0., shift, .0016*pinky*_ease(x, .11, .154)) @ PALM[s].T

        # Opening is led at the first knuckle. The last two joints
        # uncurl independently, with a slightly longer reach at the index.
        u = x.copy()
        n = z.copy()
        for key, hand, extension in ((.068, 4., .008), (.042, 6., .009), (0., 10., .014)):
            center = base+key*(1.-.19*pinky)
            m = -.012+.004*index-.002*ring+.003*pinky+.004*(key/.068)
            phi = np.deg2rad(hand*(1.0+.08*index-.16*pinky))
            phi *= _ease(x-center, -extension, extension)*palm
            dx, dz = u-center, n-m
            u = center+dx*np.cos(phi)+dz*np.sin(phi)
            n = m+dz*np.cos(phi)-dx*np.sin(phi)
        fields[2, sel] = xyz(u-x, 0., n-z) @ PALM[s].T

        sole = (vertices[:, 2] < -.84) & (s*vertices[:, 0] > .055)
        x, y, z = (vertices[sole]-sk[j+3, 0]).T
        joint = .143-.012*_ease(x*s, -.013, .038)
        a = -y-joint
        b = z+.057
        btm = _ease(a, -.015, .017)
        phi = np.deg2rad(9.8+3.1*_ease(-x*s, .0, .033))*btm
        fields[3, sole] = xyz(0., a*(1.-np.cos(phi))+b*np.sin(phi),
                                 b*(np.cos(phi)-1.)+a*np.sin(phi))
    return fields


def controls(f):
    return np.stack([path(f, keys, .48) for keys in (LH, RH)], axis=1)



# The five phases use different shoulder and armhole shapes, timed to
# each side's actual pull. A skin field is stored on the existing mesh
# so that displacement, hair and beads can follow through motion blur.
PHASES = ('Glide', 'Catch', 'Sweep', 'Push', 'High elbow')
L_PHASE = [(428.85, -1), (434., 0), (442., 0), (447.5, 1), (452.5, 2),
           (458., 3), (462., 3), (466.5, 4), (471., 4), (475., 0),
           (479., 0), (483.5, 1), (488.5, -1)]
R_PHASE = [(428.85, -1), (434., 0), (440., 0), (445., 4), (450., 4),
           (454., 0), (458., 0), (464.5, 1), (470., 2), (473., 2),
           (478., 3), (481., 3), (485., 4), (488.5, -1)]


def phase_mix(f):
    basis = np.r_[np.eye(len(PHASES)), np.zeros((1, len(PHASES)))]
    def weights(labels):
        return path(f, [(t, *basis[i]) for t, i in labels], .56)
    return np.stack([weights(L_PHASE), weights(R_PHASE)], axis=1)


def caps(f, q, sk, rest, faces, materials, weights):
    from swanfall import deltoid, jersey, nearby, shoulder_mask, skin_transforms

    times = np.array([[437., 438.], [447.5, 464.5], [452.5, 471.], [458., 478.], [467., 447.]])
    points, frames = pose(sk, q[np.searchsorted(f, times.ravel())])
    skin = faces[materials == 0]
    cloth = np.unique(faces[np.isin(materials, [6, 7, 8])])
    mask = shoulder_mask(rest)
    cloth = cloth[mask[cloth] > .0001]
    ids = np.unique(skin)
    ids = ids[mask[ids] > .0001]
    ix, w = nearby(rest[ids], rest[cloth])
    k = ids[ix]
    rib = rest[cloth]
    radius = np.sum(rib*rib, axis=1)
    smooth = np.exp(-(radius[:, None]+radius[None, :]-2.*(rib @ rib.T))/(.017**2))
    smooth /= smooth.sum(1, keepdims=True)
    x, y, z = rib.T
    armpit = np.exp(-((z-.348)/.064)**2-((abs(x)-.166)/.062)**2-(y/.118)**2)
    shapes = []
    for p, A in zip(points, frames):
        R, t = skin_transforms(sk, p, A, weights)
        v = move(R, rest)+t
        correction = deltoid(sk, v, rest, skin, mask)
        field = (correction[k]*w[..., None]).sum(1)
        follow = move(R[k], rest[cloth, None])+t[k]+correction[k]
        fit = ((follow-v[cloth, None])*w[..., None]).sum(1)
        correction[cloth] = (.70*field+.18*fit)*mask[cloth, None]
        correction += jersey(rest, cloth, skin, v+correction, A[3])
        # Ease the piping around the opening as the arm lifts. Tiny
        # displacements are shared at duplicated vertices along the seam.
        c = correction[cloth]
        correction[cloth] = .42*c+.58*smooth @ c
        raised = (1., .66, .17, .07, .54)[len(shapes)//2]
        lift = (.0065*raised*armpit*np.sign(x))[:, None]*A[3, :, 0]
        correction[cloth] += lift
        shapes.append(move(inverse(R), correction))
    pairs = np.stack(shapes).reshape((len(times), 2, *rest.shape))
    return np.where(rest[None, :, 0:1] > 0., pairs[:, 0], pairs[:, 1])


def cloth_shapes(body, detail, f, q, sk):
    from swanfall import dressing, vectors

    mesh = body.data
    rest = vectors(mesh)+.83*vectors(mesh, 'Tension 54')+vectors(mesh, 'Person 54')
    assert len(rest) == 19455
    faces = np.empty((len(mesh.polygons), 3), dtype=np.int32)
    materials = np.empty(len(faces), dtype=np.int32)
    mesh.polygons.foreach_get('vertices', faces.ravel())
    mesh.polygons.foreach_get('material_index', materials)
    weights = np.zeros((len(rest), len(_BONES)))
    assert tuple(g.name for g in body.vertex_groups) == tuple(_BONES)
    for i, vertex in enumerate(mesh.vertices):
        for g in vertex.groups:
            weights[i, g.group] = g.weight
    shapes = caps(f, q, sk, rest, faces, materials, weights)
    extras = None
    if detail is not None:
        spots = vectors(detail.data)
        extras = dressing(rest, spots, shapes)
    return shapes, extras


def shape_rig(body, detail, sk, f, q):
    """Drive the fingers, toes, shoulders and armholes before skinning."""
    from swanfall import node, vectors

    labels = ('Thumb', 'Finger spread', 'Reach', 'Toes')+PHASES
    group = body.modifiers['Portrait modeling'].node_group
    sink = next(n for n in group.nodes if n.bl_idname == 'GeometryNodeSetPosition').inputs['Offset']
    current = sink.links[0].from_socket
    assert group.animation_data.action.users == 1
    for obj, cloth in zip((body, detail), cloth_shapes(body, detail, f, q, sk)):
        if obj is None:
            continue
        assert obj.data.users == 1 and obj.modifiers['Portrait modeling'].node_group == group
        mesh = obj.data
        deltas = [*digits(vectors(mesh), sk), *cloth]
        for label, vec in zip(labels, deltas):
            key = 'Catch • '+label
            assert key not in mesh.attributes
            if np.max(abs(vec)) < 1.e-8:
                continue
            attr = mesh.attributes.new(name=key, domain='POINT', type='FLOAT_VECTOR')
            attr.data.foreach_set('vector', np.ascontiguousarray(vec, dtype='f').ravel())
        mesh.update()

    def control(label, values, x, y):
        out = node(group, 'ShaderNodeValue', x, y, label).outputs[0]
        out.default_value = 0.
        out.keyframe_insert(data_path='default_value', frame=float(f[0]), group='Spring dive')
        curve = group.animation_data.action.fcurves.find(out.path_from_id('default_value'))
        assert values[0] == values[-1] == 0.
        bake(curve, f, values)
        return out

    pos = node(group, 'GeometryNodeInputPosition', -1420, -1810, 'Rest position')
    split = node(group, 'ShaderNodeSeparateXYZ', -1190, -1810, 'Across the hands')
    group.links.new(pos.outputs[0], split.inputs[0])
    left = node(group, 'ShaderNodeMath', -970, -1810, 'Left side')
    left.operation = 'GREATER_THAN'
    group.links.new(split.outputs[0], left.inputs[0])
    left.inputs[1].default_value = 0.
    for i, (label, values) in enumerate(zip(labels, [*controls(f), *phase_mix(f)])):
        x, y = -680+260*i, -1280.-i*230
        source = node(group, 'GeometryNodeInputNamedAttribute', x, y, label)
        source.data_type = 'FLOAT_VECTOR'
        source.inputs['Name'].default_value = 'Catch • '+label
        amount = node(group, 'GeometryNodeSwitch', x, y-265., label)
        amount.input_type = 'FLOAT'
        group.links.new(left.outputs[0], amount.inputs['Switch'])
        L = control(label+' L', values[0], x, y-510.)
        R = control(label+' R', values[1], x, y-690.)
        group.links.new(L, amount.inputs['True'])
        group.links.new(R, amount.inputs['False'])
        mul = node(group, 'ShaderNodeVectorMath', x, y+285., label)
        mul.operation = 'SCALE'
        group.links.new(source.outputs[0], mul.inputs[0])
        group.links.new(amount.outputs[0], mul.inputs['Scale'])
        add = node(group, 'ShaderNodeVectorMath', x, y+570., label)
        add.operation = 'ADD'
        group.links.new(current, add.inputs[0])
        group.links.new(mul.outputs[0], add.inputs[1])
        current = add.outputs[0]
    group.links.new(current, sink)
    assert all(link.is_valid for link in group.links)
    group.animation_data.action.update_tag()
    group.update_tag()
    return dict(controls=labels)


def apply(sc):
    """Revise only the breakout of the diver and his attached wet detail."""
    body = sc.objects[BODY]
    detail = sc.objects.get(DETAIL)
    rig = body.parent
    if detail is not None:
        assert detail.parent == rig
        assert next(m for m in detail.modifiers if m.type == 'ARMATURE').object == rig
    info, sk, f, q = rig_action(rig)
    info.update(shape_rig(body, detail, sk, f, q))
    return info
