"""A paired pull, a second breath and a turn to treading for the northbound swimmer.

Frame 535 starts from the existing overhead reach. The first, long stroke
makes way for a shorter left-led one as the swimmer nears his companion.
The wake and the rig use the same solution in metres and frames.
Run this module directly to regenerate hazel/slowpull_touch.npz.
The file contains the replacement for longpool_touch row 19 as p,
along with paired ankle centres in heels and heel surfaces in soles.
"""

from pathlib import Path

import numpy as np

from toboggan import _BONES, _ease, _rows, _through

BODY = 'slow  ·  241'
DETAIL = 'Sea bathing • 241'
FIRST, LAST = 535.0, 662.0
ROOT = Path(__file__).resolve().parent
PARENTS = np.array([-1, 0, 1, 2, 3, 4, 3, 6, 7, 8, 0, 10, 11, 3, 13, 14, 15, 0, 17, 18, 5, 5, 5, 5, 5])


def xyz(x, y, z):
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1)


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def inverse(m):
    return np.swapaxes(m, -2, -1)


def move(m, xyz):
    return (m @ np.asarray(xyz)[..., None])[..., 0]


def basis(down, front):
    z = -unit(down)
    x = unit(np.cross(-np.asarray(front), z))
    return np.stack([x, np.cross(z, x), z], axis=-1)


def matrix(q):
    w, x, y, z = np.moveaxis(unit(q), -1, 0)
    return np.stack(
        (
            xyz(1.0 - 2.0 * (y * y + z * z), 2.0 * (x * y - z * w), 2.0 * (x * z + y * w)),
            xyz(2.0 * (x * y + z * w), 1.0 - 2.0 * (x * x + z * z), 2.0 * (y * z - x * w)),
            xyz(2.0 * (x * z - y * w), 2.0 * (y * z + x * w), 1.0 - 2.0 * (x * x + y * y)),
        ),
        axis=-2,
    )


def quaternion(m):
    # The dominant eigenvector of the symmetric rotation matrix is stable
    # across the half-turn in the shoulders, including at exactly 180°.
    r = np.empty((*m.shape[:-2], 4, 4))
    t = np.trace(m, axis1=-2, axis2=-1)
    r[..., 0, 0] = t
    r[..., 1:, 1:] = m + inverse(m) - np.eye(3) * t[..., None, None]
    r[..., 0, 1:] = r[..., 1:, 0] = xyz(
        m[..., 2, 1] - m[..., 1, 2], m[..., 0, 2] - m[..., 2, 0], m[..., 1, 0] - m[..., 0, 1]
    )
    return np.linalg.eigh(r)[1][..., -1]


def rot(axis, angle):
    t = np.deg2rad(angle)
    c, s = np.cos(t), np.sin(t)
    r = np.zeros(t.shape + (3, 3))
    a, b = (axis + 1) % 3, (axis + 2) % 3
    r[..., axis, axis] = 1.0
    r[..., a, a] = r[..., b, b] = c
    r[..., a, b], r[..., b, a] = -s, s
    return r


def X(a):
    return rot(0, a)


def Y(a):
    return rot(1, a)


def Z(a):
    return rot(2, a)


def line(f, a, b, c, d):
    return _ease(f, a, b) * _ease(f, d, c)


def torso(f, t):
    # Head, thorax and pelvis don’t all change pitch together. A little
    # extra lift on the left shoulder gives its elbow room above the water.
    short = _ease(f, 564.0, 577.0)
    slow = _ease(f, 600.0, 616.0)
    mid = line(f, 572.0, 578.0, 590.0, 598.0)
    pitch, lean, bank, twist, look, breath, mouth = _through(
        t,
        [
            (0.0, 77.0, -6.0, -1.0, -5.0, 38.0, 1.4, 0.026),
            (6.0, 79.0, -5.0, 1.0, 4.0, 37.0, 1.1, 0.009),
            (11.0, 78.5, -7.0, 4.0, 10.0, 40.0, 2.0, 0.032),
            (15.0, 76.0, -10.0, 6.0, 8.0, 45.0, 4.1, 0.091),
            (19.0, 72.0, -14.0, 2.0, -2.0, 49.0, 7.8, 0.156),
            (22.0, 69.0, -15.0, -2.0, -7.0, 51.0, 8.2, 0.159),
            (26.0, 70.0, -12.0, -4.0, -8.0, 47.0, 4.4, 0.113),
            (30.0, 74.0, -8.0, -3.0, -1.0, 41.0, 1.6, 0.060),
            (34.0, 77.0, -6.0, -2.0, 0.0, 39.0, 1.2, 0.033),
            (36.0, 77.0, -6.0, -1.0, -5.0, 38.0, 1.4, 0.026),
        ],
    )
    pitch -= 2.0 * mid + 6.0 * slow
    bank += 2.6 * mid
    twist += 4.6 * mid
    mouth += 0.007 * short + 0.024 * slow
    mouth -= 0.019 * line(f, 537.0, 541.0, 542.0, 548.0)
    mouth -= 0.034 * line(f, 571.0, 576.0, 577.0, 582.0)
    yaw, turn, cant, eyes = _through(
        f,
        [
            (535.0, 178.4, -3.0, 1.0, -2.0),
            (545.0, 177.5, -2.0, 1.0, -3.0),
            (553.0, 181.6, 4.0, 3.0, 1.0),
            (559.0, 182.8, 2.0, 2.0, -3.0),
            (565.0, 177.9, -6.0, -3.0, -3.0),
            (575.0, 176.4, -2.0, -4.0, -2.0),
            (581.0, 179.1, -11.0, 1.0, 2.0),
            (586.0, 182.3, -14.0, 4.0, 4.0),
            (591.0, 179.4, -8.0, 2.0, 1.0),
            (599.0, 176.7, -2.0, -3.0, -1.0),
            (605.0, 175.2, -5.0, -5.0, -3.0),
            (612.0, 173.1, -13.0, -4.0, -4.0),
            (620.0, 169.2, -22.0, 3.0, -2.0),
            (632.0, 168.5, -13.0, 2.0, 1.0),
            (650.0, 167.3, -8.0, -1.0, 2.0),
        ],
    )
    return (Z(yaw) @ X(pitch) @ Z(bank), lean, twist, look, turn, cant, eyes, breath, mouth)


def pace(f, loc):
    # The pressure phase of each arm sweep moves the body past the hands.
    # A second surge follows from the feet, then the swimmer coasts.
    timing = [
        (535.0, 0.91),
        (544.0, 0.63),
        (547.0, 0.58),
        (554.0, 0.99),
        (557.0, 0.90),
        (562.0, 0.54),
        (565.0, 0.73),
        (569.0, 1.19),
        (574.0, 0.89),
        (580.0, 0.56),
        (586.0, 1.01),
        (590.0, 0.71),
        (593.0, 0.54),
        (597.0, 1.04),
        (602.0, 0.77),
        (608.0, 0.44),
        (614.0, 0.54),
        (620.0, 0.34),
        (625.0, 0.16),
    ]
    time = np.linspace(535.0, 625.0, 901)
    speed = _through(time, timing)[0]
    dis = np.r_[0.0, np.cumsum(speed[1:] + speed[:-1]) * (0.1 / 48.0)]
    start, end = np.interp([535.0, 625.0], f, loc[:, 1])
    y = start + (end - start) * np.interp(f, time, dis) / dis[-1]
    dx = _through(
        f,
        [
            (535.0, 0.0),
            (541.0, -0.012),
            (550.0, -0.026),
            (557.0, -0.002),
            (564.0, 0.026),
            (572.0, 0.003),
            (581.0, -0.036),
            (588.0, -0.013),
            (595.0, 0.019),
            (602.0, 0.028),
            (613.0, 0.008),
            (625.0, 0.0),
        ],
    )[0]
    return xyz(loc[:, 0] + dx, y, 0.0)


def leg(s, t, sk, secondary):
    # The knees gather first. The heels draw up outside them, the soles
    # turn out, and the ankles whip together a beat after knee extension.
    j = 10 if s > 0 else 17
    a, b = sk[j : j + 2, 1] - sk[j : j + 2, 0]
    thigh = inverse(basis(a, [0.0, -1.0, 0.0]))
    shin = inverse(basis(b, [0.0, -1.0, 0.0]))
    u, k, d, spin, arch, turn = _through(
        t,
        [
            (0.0, -0.6, 4.0, -2.0, 0.0, 47.0, 1.0),
            (9.0, 2.6, 7.0, -1.0, 0.0, 44.0, 1.0),
            (14.0, 9.0, 24.0, 2.0, -3.0, 35.0, 2.0),
            (18.0, 19.0, 64.0, 6.0, -8.0, 21.0, 4.0),
            (22.0, 31.0, 106.0, 10.0, -11.0, 2.0, 16.0),
            (25.0, 34.0, 118.0, 12.0, -15.0, -15.0, 31.0),
            (28.0, 25.0, 91.0, 14.0, -19.0, -10.0, 35.0),
            (31.0, 9.0, 36.0, 10.0, -13.0, 13.0, 16.0),
            (34.0, -0.4, 6.0, -1.0, -3.0, 44.0, 4.0),
            (36.0, -0.6, 4.0, -2.0, 0.0, 47.0, 1.0),
        ],
    )
    level = 1.0 - 0.076 * secondary - 0.025 * s
    A = Y(-s * d) @ X(-u * level) @ Z(s * spin)
    B = A @ X(k * level)
    return A @ thigh, B @ shin, B @ Z(s * turn) @ X(arch)


def arm(s, t, sk, shoulder, short):
    # Wrist targets are measured out from the body and forward from the
    # shoulder, with depth measured from the water surface. The outward
    # pole keeps the elbow over the hand instead of reaching straight down.
    j = 7 if s > 0 else 14
    u, v, h = sk[j : j + 3, 1] - sk[j : j + 3, 0]
    A = inverse(basis(u, v))
    B = X(np.rad2deg(np.arccos(unit(u) @ unit(v)))) @ A
    H = inverse(basis(h, -A[1]))
    length, fore = np.linalg.norm(u), np.linalg.norm(v)
    w, reach, height, pole, tilt, spin, curl = _through(
        t,
        [
            (0.0, 0.149, 0.483, -0.021, -0.31, 0.11, 2.0, 2.0),
            (4.0, 0.213, 0.493, -0.031, -0.36, 0.17, 11.0, -2.0),
            (8.0, 0.349, 0.464, -0.045, -0.57, 0.28, 19.0, -7.0),
            (11.0, 0.502, 0.347, -0.082, -0.84, 0.39, 25.0, -11.0),
            (14.0, 0.552, 0.219, -0.153, -0.91, 0.51, 23.0, -12.0),
            (17.0, 0.476, 0.115, -0.236, -0.8, 0.58, 9.0, -7.0),
            (20.0, 0.366, 0.066, -0.234, -0.86, 0.11, 1.0, -7.0),
            (22.0, 0.28, 0.077, -0.189, -0.94, -0.16, -9.0, -9.0),
            (24.0, 0.226, 0.128, -0.137, -1.14, -0.31, -19.0, -12.0),
            (26.0, 0.203, 0.204, -0.077, -1.36, -0.48, -22.0, -12.0),
            (28.0, 0.187, 0.294, -0.028, -1.37, -0.54, -17.0, -8.0),
            (31.0, 0.173, 0.422, 0.008, -1.09, -0.32, -6.0, -1.0),
            (34.0, 0.152, 0.487, -0.012, -0.45, -0.08, 1.0, 3.0),
            (36.0, 0.149, 0.483, -0.021, -0.31, 0.11, 2.0, 2.0),
        ],
    )
    crest = line(t, 1.0, 8.0, 11.0, 17.0)
    height += s * (0.019 + 0.024 * short) * crest
    height += (0.012 + s * 0.014) * line(t, 26.0, 30.0, 31.0, 34.0)
    w += s * 0.013 * crest
    w -= short * 0.024 * line(t, 6.0, 13.0, 16.0, 20.0)
    target = xyz(-s * w - shoulder[:, 0], reach, height - shoulder[:, 2])
    direction = unit(target)
    guide = xyz(-s, pole, tilt)
    perpendicular = unit(guide - direction * np.sum(direction * guide, axis=1)[:, None])
    d = np.clip(np.linalg.norm(target, axis=1), 0.080, length + fore - 0.002)
    y = (d * d + length * length - fore * fore) / (2.0 * d)
    upper = direction * y[:, None] + perpendicular * np.sqrt(length**2 - y * y)[:, None]
    lower = direction * d[:, None] - upper
    U = basis(upper, lower)
    F = basis(lower, -upper)
    return U @ A, F @ Z(0.38 * s * spin) @ B, F @ Z(s * spin) @ X(-curl) @ H


def target(f, sk, base):
    # Thirty-six frames for the first pull and thirty-one for the second.
    # Only the outsweep and catch remain as he stops and begins to tread.
    t = np.interp(f, [535.0, 571.0, 602.0, 623.0], [0.0, 36.0, 72.0, 93.0])
    short = _ease(f, 564.0, 578.0)
    phase = t % 36.0
    pose = np.zeros((len(f), len(sk), 3, 3))
    root, lean, twist, look, turn, cant, eyes, jaw, mouth = torso(f, phase)
    pose[:, 0] = root
    for j, (flex, roll) in enumerate(((0.37, 0.19), (0.36, 0.35), (0.27, 0.46)), 1):
        pose[:, j] = pose[:, j - 1] @ X(flex * lean) @ Z(roll * twist)
    for j, w in ((4, 0.43), (5, 0.57)):
        pose[:, j] = pose[:, j - 1] @ Z(w * turn) @ X(-w * look) @ Y(w * cant)
    pose[:, 20] = pose[:, 5] @ X(jaw)
    blink = line(f, 567.0, 569.0, 570.0, 573.0) + line(f, 594.0, 596.0, 597.0, 600.0)
    lid = np.clip(0.49 + 0.51 * blink + 0.18 * np.cos(np.pi * (phase - 2.0) / 18.0), 0.0, 1.0)
    pose[:, 21] = pose[:, 5] @ X(24.7 * lid)
    pose[:, 22] = pose[:, 5] @ X(-8.9 * lid)
    for j, side in ((23, 1.0), (24, -1.0)):
        pose[:, j] = pose[:, 5] @ Z(eyes - 0.39 * side) @ X(3.6)
    heads = np.zeros((len(f), len(sk), 3))

    def position(j):
        parent = PARENTS[j]
        heads[:, j] = heads[:, parent] + move(pose[:, parent], sk[j, 0] - sk[parent, 0])
        return heads[:, j]

    for j in range(1, 6):
        position(j)
    p = pace(f, base)
    p[:, 2] = (
        mouth - (heads[:, 5] + move(pose[:, 5], np.array([0.0, -0.124, 0.013]) * 1.0208262))[:, 2]
    )
    for s, j in ((1.0, 7), (-1.0, 14)):
        u = (t + s * (0.34 + 0.35 * short)) % 36.0
        lift, shrug = _through(
            u,
            [
                (0.0, 18.0, 7.0),
                (6.0, 19.0, 9.0),
                (13.0, 13.0, 11.0),
                (18.0, 6.0, 9.0),
                (23.0, 5.0, 6.0),
                (27.0, 10.0, 10.0),
                (32.0, 18.0, 12.0),
                (36.0, 18.0, 7.0),
            ],
        )
        pose[:, j - 1] = pose[:, 3] @ Z(-s * shrug) @ Y(-s * lift)
        position(j - 1)
        sh = position(j).copy()
        sh[:, 2] += p[:, 2]
        pose[:, j : j + 3] = np.stack(arm(s, u, sk, sh, short), axis=1)
        v = (t - 0.30 * s) % 36.0
        pose[:, j + 3 : j + 6] = root[:, None] @ np.stack(leg(s, v, sk, short), axis=1)
    local = inverse(pose[:, PARENTS]) @ pose
    local[:, 0] = np.eye(3)
    return p, root, local


def blend(old, target, weight):
    q = quaternion(target)
    norm = np.linalg.norm(old, axis=-1, keepdims=True)
    sign = np.where(np.sum(q * old, axis=-1, keepdims=True) < 0.0, -1.0, 1.0)
    x = weight[..., None]
    result = norm * unit((1.0 - x) * old / norm + x * sign * q)
    return np.where(x > 0.0, result, old)


def swim(f, sk, loc, root, local):
    p, r, q = target(f, sk, loc)
    w = line(f, FIRST, 543.0, 604.0, 624.0)
    movement = line(f, FIRST, 540.0, 619.0, 626.0)
    weight = np.repeat(w[:, None], len(sk), axis=1)
    weight[:, 0] = 0.0
    weight[:, 10:13] = weight[:, 17:20] = line(f, FIRST, 545.0, 607.0, 628.0)[:, None]
    weight[:, 4:6] = line(f, FIRST, 545.0, 612.0, 631.0)[:, None]
    p[:, :2] = loc[:, :2] + movement[:, None] * (p[:, :2] - loc[:, :2])
    p[:, 2] = loc[:, 2] + w * (p[:, 2] - loc[:, 2])
    joints = blend(local, q, weight)
    # A final scull supports him as he sinks to a vertical position.
    # Lift the chin and glance across the bath after the second breath.
    amount = line(f, 618.0, 632.0, 651.0, LAST)
    eye, head, chin, lift = _through(
        f,
        [
            (618.0, 0.0, 0.0, 0.0, 0.000),
            (623.0, -7.0, -6.0, 3.0, 0.006),
            (630.0, -3.0, -17.0, 5.0, 0.013),
            (635.0, 4.0, -12.0, 3.0, 0.008),
            (643.0, 5.0, 4.0, -2.0, 0.024),
            (651.0, -4.0, 7.0, 2.0, 0.011),
            (662.0, 0.0, 0.0, 0.0, 0.000),
        ],
    )
    p[:, 2] += lift * amount
    for j, shift in [(4, 0.44), (5, 0.56)]:
        adjusted = matrix(joints[:, j]) @ Z(shift * head) @ X(-shift * chin)
        joints[:, j] = blend(joints[:, j], adjusted, amount)
    for j in (23, 24):
        joints[:, j] = blend(joints[:, j], matrix(joints[:, j]) @ Z(eye), amount)
    return p, blend(root, r, w), joints


def marks(sk, loc, root, local, extras=False):
    pose = matrix(local)
    pos = np.zeros((len(loc), len(sk), 3))
    pos[:, 0] = loc
    pose[:, 0] = matrix(root) @ pose[:, 0]
    for j, prev in enumerate(PARENTS[1:], 1):
        pos[:, j] = pos[:, prev] + move(pose[:, prev], sk[j, 0] - sk[prev, 0])
        pose[:, j] = pose[:, prev] @ pose[:, j]

    def point(j, v):
        return pos[:, j] + move(pose[:, j], v)

    def end(j, s):
        return point(j, s * (sk[j, 1] - sk[j, 0]))

    contacts = np.stack(
        (
            loc,
            point(3, [0.0, -0.066, 0.089]),
            point(5, np.array([0.0, -0.124, 0.013]) * 1.0208262),
            pos[:, 7],
            pos[:, 14],
            pos[:, 8],
            pos[:, 15],
            end(9, 0.99),
            end(16, 0.99),
            pos[:, 11],
            pos[:, 18],
            end(12, 1.02),
            end(19, 1.02),
        ),
        axis=1,
    )
    if not extras:
        return contacts
    # Back of the calcaneus in each foot's own bind pose.
    heel = np.stack(
        [point(j, [s * 0.0024, 0.0617, -0.0362]) for s, j in ((1.0, 12), (-1.0, 19))], axis=1
    )
    return contacts, pos[:, [12, 19]], heel


def _write(curve, f, value):
    import bpy

    # Preserve all original keys outside the cut, including fractional
    # ones. All source channels on this actor are linear sampled actions.
    old = _rows(curve)
    rows = np.r_[old[old[:, 0] < FIRST], np.column_stack((f, value)), old[old[:, 0] > LAST]].astype(
        'f'
    )
    assert np.isfinite(rows).all() and np.min(np.diff(rows[:, 0])) > 0.0
    points = curve.keyframe_points
    mode = bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    points.clear()
    points.add(len(rows))
    points.foreach_set('co', rows.ravel())
    points.foreach_set('interpolation', np.full(len(rows), mode, dtype=np.int32))
    curve.update()
    assert len(points) == len(rows)


def _portrait(body, f, local):
    # Match the small cheek and eyelid offsets to the new breathing cycle.
    # Some of the rehearsal scenes only carry the underlying facial rig.
    modifier = body.modifiers.get('Portrait modeling')
    if modifier is None:
        return False
    g = modifier.node_group
    action = g.animation_data.action
    assert action.users == 1
    curves = {}
    for n in g.nodes:
        if n.bl_idname == 'ShaderNodeValue':
            path = n.outputs[0].path_from_id('default_value')
            curves[n.label] = action.fcurves.find(path)

    def angle(j):
        m = matrix(local[:, j])
        return np.rad2deg(np.arctan2(m[:, 2, 1], m[:, 2, 2]))

    jaw = angle(20)
    lid = _ease(angle(21), 0.0, 24.7)
    eyes = -0.5 * (angle(23) + angle(24))
    # The lips shape the intake of breath, then close before the dip.
    gap = _ease(jaw, 0.8, 7.6)
    lag = np.interp(f - 0.86, f, gap)
    cues = {
        'Diction': 0.71 * gap + 0.29 * lag,
        'Eyelids': (1.0 - lid) * np.clip(eyes / 10.0, -1.0, 1.0),
        'Lip round': 0.54 * lag + 0.27 * (lag - gap),
    }
    strength = line(f, FIRST, 544.0, 618.0, 633.0)
    for label, target in cues.items():
        c = curves[label]
        old = np.array([c.evaluate(float(t)) for t in f])
        _write(c, f, old + strength * (target - old))
    action.update_tag()
    g.update_tag()
    return True


def apply(sc):
    """Fit the northbound swimmer on RIBBON once, following trail.apply."""
    body = sc.objects[BODY]
    rig = body.parent
    assert rig.rotation_mode == 'QUATERNION'
    extra = sc.objects.get(DETAIL)
    if extra:
        assert extra.parent == rig
        assert next(m for m in extra.modifiers if m.type == 'ARMATURE').object == rig
    action = rig.animation_data.action
    assert action.users == 1
    groups = {}
    for c in action.fcurves:
        groups.setdefault(c.data_path, []).append(c)
    source = _rows(groups['location'][0])[:, 0]
    f = np.unique(
        np.r_[np.arange(FIRST, LAST + 0.001, 0.25), source[(source > FIRST) & (source < LAST)]]
    )

    def read(path, prop):
        if path not in groups:
            return np.broadcast_to(np.array(prop), (len(f), len(prop))).copy()
        channels = sorted(groups[path], key=lambda c: c.array_index)
        assert len(channels) == len(prop) and all(not c.modifiers for c in channels)
        return np.array([[c.evaluate(float(t)) for c in channels] for t in f])

    def write(path, before, after):
        if np.max(abs(before - after)) < 1.0e-7:
            return 0
        assert np.max(abs(before[[0, -1]] - after[[0, -1]])) < 1.0e-8
        if after.shape[1] == 4:
            assert np.min(np.sum(after[1:] * after[:-1], axis=1)) > 0.90, path
        for c in groups[path]:
            _write(c, f, after[:, c.array_index])
        return len(groups[path])

    loc = read('location', rig.location)
    root = read('rotation_quaternion', rig.rotation_quaternion)
    bones = [rig.pose.bones[name] for name in _BONES]
    paths = [pb.path_from_id('rotation_quaternion') for pb in bones]
    sk = np.array([[tuple(pb.bone.head_local), tuple(pb.bone.tail_local)] for pb in bones])
    rest = np.stack([np.array(pb.bone.matrix_local.to_3x3()) for pb in bones])
    raw = np.stack([read(path, pb.rotation_quaternion) for path, pb in zip(paths, bones)], axis=1)
    # Conjugating the Blender quaternion into the anatomical frame is
    # equivalent to changing the basis of its vector part.
    local = raw.copy()
    local[:, :, 1:] = np.einsum('tjk,jik->tji', raw[:, :, 1:], rest)
    p, r, q = swim(f, sk, loc, root, local)
    n = write('location', loc, p) + write('rotation_quaternion', root, r)
    for j, path in enumerate(paths):
        diff = q[:, j] - local[:, j]
        diff[:, 1:] = diff[:, 1:] @ rest[j]
        n += write(path, raw[:, j], raw[:, j] + diff)
    portrait = _portrait(body, f, q)
    action.update_tag()
    rig.update_tag()
    return {
        'actor': 241,
        'frames': (FIRST, LAST),
        'keys_per_curve': len(f),
        'curves': n,
        'portrait': portrait,
        'trim': extra is not None,
    }


def reference(extras=False):
    """Export points in the order used by longpool_touch, row zero at F1."""
    with np.load(ROOT / 'geometry/perf/longpool_touch.npz') as src:
        assert src['names'][19] == BODY
        old = src['p'][19].copy()
    with np.load(ROOT / 'geometry/people/bm00.npz') as src:
        sk = src['sk'].astype(float)
        assert np.array_equal(PARENTS, src['parents'])
        assert list(_BONES) == list(src['bones'])
    frames = np.arange(1.0, len(old) + 1.0)
    with np.load(ROOT / 'geometry/perf/longpool.npz') as src:
        knots = src['19_fr']

        def sample(name):
            y = src['19_' + name]
            arr = np.array([np.interp(frames, knots, c) for c in y.reshape(len(y), -1).T])
            return arr.T.reshape(len(frames), *y.shape[1:])

        srcpos, srcrot, srclocal = [sample(k) for k in ['loc', 'root', 'local']]
    p, r, q = swim(frames, sk, srcpos, srcrot, srclocal)
    world, ankles, heels = marks(sk, p, r, q, extras=True)
    assert np.isfinite(world).all()
    inside = (frames > FIRST) & (frames < LAST)
    old[inside] = world[inside]
    if extras:
        return {'p': old, 'heels': ankles.astype('f'), 'soles': heels.astype('f')}
    return old


if __name__ == '__main__':
    target_path = ROOT / 'hazel/slowpull_touch.npz'
    target_path.parent.mkdir(exist_ok=True)
    tmp = target_path.with_suffix('.writing.npz')
    np.savez(tmp, **reference(extras=True))
    tmp.replace(target_path)
