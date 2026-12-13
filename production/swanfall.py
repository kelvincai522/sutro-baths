"""A forward swan dive from the long board.

Body axes are left, back and up. Lengths are in metres, joint angles in
degrees and times in frames at 24 fps. The launch is a change of support.
The feet determine the hips up to that instant. In air the mass centre
follows a parabola and angular momentum determines the hips' rotation.
"""

from pathlib import Path

import numpy as np

from slowpull import (
    PARENTS,
    X,
    Y,
    Z,
    basis,
    inverse,
    matrix,
    move,
    quaternion,
    unit,
    xyz,
)
from toboggan import _BONES, _ease, _rot, _rows, _through

ROOT = Path(__file__).resolve().parent
BODY = 'On the high board  ·  444'
DETAIL = 'Swan • hair and beads'
BOARD = 'Springboard 5 • ash and canvas'
DROPS = 'Swan • water cast off at takeoff'
FIRST, LAST = float(np.float32(750.488)), float(np.float32(871.552))
LAUNCH, CONTACT = 811.648, 841.792


def timeline(stamps):
    # Preserve knots of the underlying curves, especially in the run-up
    # and underwater, where the old and new actions share the frame.
    t = np.asarray(stamps, float)
    t = np.unique(np.r_[FIRST, t[(t > FIRST) & (t < LAST)], LAST, LAUNCH, CONTACT])
    t = t[np.r_[True, np.diff(t) > 0.012]]
    t[-1] = LAST
    assert LAUNCH in t and CONTACT in t
    step = np.where((t[:-1] > 798.0) & (t[:-1] < 847.0), 0.125, 0.25)
    n = np.ceil(np.diff(t)/step).astype(int)
    return np.r_[np.concatenate([np.linspace(a, b, k, endpoint=False)
                                 for a, b, k in zip(t, t[1:], n)]), LAST]


def fade(f, start, up, down, end):
    return _ease(f, start, up)*_ease(f, end, down)


def blend(source, new, weight):
    # Keep the original quaternion hemisphere and component scale. In the
    # gaps between the baked keys that scale need not be exactly one.
    norm = np.linalg.norm(source, axis=-1, keepdims=True)
    sign = np.where(np.sum(source*new, axis=-1, keepdims=True) < 0.0, -1.0, 1.0)
    w = weight[..., None]
    q = unit((1.-w)*source/norm + w*(new*sign))*norm
    return np.where(w > 0., q, source)


def pose(sk, q):
    # Accumulate joint origins and rotated rest axes relative to the hips.
    frames = matrix(q)
    points = np.zeros(q.shape[:-1]+(3,))
    for j, parent in enumerate(PARENTS[1:], 1):
        points[:, j] = points[:, parent] + move(frames[:, parent], sk[j, 0]-sk[parent, 0])
        frames[:, j] = frames[:, parent] @ frames[:, j]
    return points, frames


def trunk(f, local, w):
    # The chest lags the pelvis as the board unloads. Its high point comes
    # after the hands have begun to open. The head spots the water early.
    arc = [
        # frame, flexion, turn, lateral bend
        (766., -2.7, 0.5, -0.4),
        (779., -3.8, -0.7, -1.2),
        (786., -5.5, -2.3, -0.6),
        (791., 0.2, -1.8, 0.2),
        (797., 13., 1.0, 1.3),
        (802., 27., 1.6, 0.65),
        (804.8, 33.2, 0.6, -0.5),
        (807.1, 27.9, -1.1, -1.2),
        (809.8, 9.3, -2.8, -0.6),
        (812.5, -4.2, -1.5, 0.4),
        (815.5, -13.1, 1.2, 1.4),
        (819.3, -22.5, 3.1, 0.9),
        (822., -20.3, 1.4, -0.85),
        (825.2, -12.5, -1.8, -1.7),
        (828.5, -3.3, -2.2, -0.6),
        (832.6, 5.2, -0.7, 0.9),
        (837., 2.5, 1.0, 0.4),
        (841., -1.2, 0.4, -0.4),
    ]
    w[:, 1:6] = fade(f, 768., 781., 834.8, 840.9)[:, None]
    for j, u, v, lag in [(1, .38, .22, 0.), (2, .36, .36, .4), (3, .26, .42, .91)]:
        lean, twist, side = _through(f-lag, arc)
        local[:, j] = X(lean*u) @ Z(twist*v) @ Y(side*u)
    head = [
        (768., -14., 1.7, 0.3),
        (778., -8.6, 4.4, 1.8),
        (784.5, -6.7, 1.1, 0.2),
        (791.7, -0.1, -2.4, -1.7),
        (798.8, 9.9, -1.6, -1.0),
        (804.1, 17.4, 1.9, 0.9),
        (807.8, 14., 2.5, 1.6),
        (811., 9.7, -0.3, -0.2),
        (815.9, 19.1, -3.7, -2.3),
        (818., 16.2, -2.0, -2.1),
        (821.5, 7.0, 0.8, 0.4),
        (824.6, 9.1, 2.6, 1.6),
        (828.3, 15.2, 1.2, 1.1),
        (832.1, 10.8, -0.9, -0.6),
        (836., 1.8, 0.6, -1.2),
        (840.8, -5.6, 1.2, 0.2),
    ]
    for j, a, lag in [(4, .46, 0.), (5, .54, .52)]:
        pitch, yaw, bank = _through(f-lag, head)
        local[:, j] = Z(a*yaw) @ X(-a*pitch) @ Y(a*bank)
    # A preparatory inhalation. The lids narrow in the rush of air and
    # return to the existing closed-eye response as he turns downward.
    jaw, lids, look, lift = _through(f, [
        (774., 0.3, 0.06,  1.4, -2.6),
        (782., 1.2, 0.1, -2.5, -3.6),
        (787., 2.1, 0.04, -0.8, -1.4),
        (791.9, 1.6, 0.08, 1.2, -4.1),
        (793.6, 0.9, 0.93, 1.1, -3.3),
        (795.7, 0.3, 0.08, -0.4, -2.7),
        (801.2, 1.9, 0.06, 0.2, 2.0),
        (805.8, 4.1, 0.09, 1.4, 3.2),
        (809., 1.7, 0.14, 0., -0.4),
        (811., 0.4, 0.11, -0.5, -2.5),
        (815.5, 0.65, 0.07, 1.8, -7.6),
        (820., 1.6, 0.17, 0.4, -8.2),
        (825., 0.6, 0.22, -1.1, -2.7),
        (829., 0.1, 0.4, 0., 3.8),
        (832., 0.1, 0.92, 0., 1.2),
    ])
    local[:, 20] = X(jaw)
    local[:, 21] = X(lids*24.7)
    local[:, 22] = X(-lids*8.9)
    local[:, 23] = local[:, 24] = Z(look) @ X(-lift)
    w[:, 20:] = fade(f, 774., 781., 827., 832.8)[:, None]


def arms(f, bones, local, weights):
    # The right elbow leads off the plank. As the left arm catches up,
    # the clavicles lift, roll back, and finally rotate forward to reach.
    # The shoulders, elbows, and wrists change direction at different times.
    swing = [
        # frame, sagittal swing, elbow, abduction, humeral rotation, rise, protraction
        (767., 19., 14., 26., 0.,  5.2,  4.3),
        (779., 22., 11., 56., 2.,  7.8,  6.5),
        (785., 17.,  7., 73., 6., 10.1,  4.4),
        (790., 13.,  6., 75., 3.,  8.5,  1.1),
        (795.,  5.,  8., 61., 1.,  5.1, -2.2),
        (800., -9., 13., 33., -3., 1.1, -3.1),
        (804.2, -21., 19., 15., -7., -2.9, -6.6),
        (806.4, -17., 22., 17., -4., -2.1, -6.9),
        (808.6,   9., 22., 24., 2., 1.7, -1.1),
        (811.1,  54., 16., 43., 4., 8.2,  6.5),
        (814.2,  99.,  9., 62., -17., 13.5, 8.2),
        (816.6, 116., 5.4, 75., -35., 11.3, 0.1),
        (818.8, 104., 3.2, 90., -46.,  7.3, -4.7),
        (821.4,  83., 5.1,102., -39.,  4.0, -8.0),
        (823.4,  91., 8.5, 97., -35.,  4.5, -6.0),
        (825.7, 109., 11., 82., -44.,  6.6, -0.7),
        (828.3, 133., 12., 63., -57., 10.0,  4.5),
        (831.1, 148., 10., 43., -62., 13.5,  8.1),
        (833.8, 158.,  8., 24., -64., 14.0, 10.6),
        (836.7, 166.,  8., 12., -65.,12.1,  8.6),
        (839.2, 170., 10.,  4.8, -66., 9.8,  5.9),
    ]
    palms = [
        # frame, forearm rotation, wrist flexion, wrist deviation
        (767., -6.,  0.,  2.),
        (782., -9., -3., -1.),
        (788., -13., -8.,  3.),
        (797., -8.,  2.,  7.),
        (803.,  7.,  8.,  2.),
        (806.7,  9.,  2., -5.),
        (809.4, -5., -14., -9.),
        (812.8, -14., -17., -4.),
        (816.4, 1., -6.,  4.),
        (819.2, 9.,  5.,  7.),
        (822.1, 12., 13.,  2.),
        (825.9, 29.,  4., -9.),
        (829.8, 51., -7., -3.),
        (833.6, 62., -3.,  5.),
        (837.8, 64.,  4.,  6.),
    ]
    # Values at the common contact knot are fitted to the two skinned
    # fingertips. The palms are side by side, clear of the ears and jaw.
    entry = (
        (170.468, 12.502, 2.204, -66.625, 63.530, 8.799, 1.257, 7.296, 7.828),
        (170.583, 10.375, .441, -65.308, 62.877, 9.854, 4.259, 6.550, 10.205),
    )
    for (s, j), end in zip(((1., 7), (-1., 14)), entry):
        # After the hand strike the elbows yield to pressure, maintaining
        # a channel for the head, then part for the first underwater pull.
        lift, elbow, out, twist, spin, flex, wrist, rise, reach = end
        joint = swing + [
            (CONTACT, lift, elbow, out, twist, rise, reach),
            (844.2, lift-1.2, elbow+2.6, out+3.6, twist+1., rise-.5, reach+1.1),
            (848., 166., 13., 10.1, -59., 9., 8.),
            (854., 161., 14., 13., -47., 10., 9.),
            (861., 162., 17., 16., -38., 12., 10.),
            (865., 160., 18., 17., -32., 13., 10.),
            (871., 147., 24., 21., -12., 12., 10.),
        ]
        hand = palms + [
            (CONTACT, spin, flex, wrist),
            (844.4, spin-4., flex+1.2, wrist-.5),
            (850., 48., 1., 3.),
            (858., 27., -3., -2.),
            (864., 8., -7., 0.),
            (871., -27., -5., 4.),
        ]
        offset = _through(f, [
            (766., 0.), (781., -.26), (791., .21), (805., .12),
            (812.7, .32), (818.7, .37), (824., -.23), (830., -.33),
            (835., .14), (839.9, 0.), (852., 0.), (861., -.18), (871., 0.),
        ])[0]
        t = f-s*offset
        lift, elbow, out, twist, rise, reach = _through(t, joint)
        spin, flex, wrist = _through(t-s*.42*fade(f, 799., 807., 830., 839.), hand)
        extra = _through(f, [
            # left minus right half differences
            (768., 0., 0., 0., 0., 0., 0.),
            (783., 1., 2., -2., -1., 2., -2.),
            (789., 2., 1., 1., 0.5, -3., -1.),
            (801., -1., -1., 2., 1., -2., 1.),
            (808., 0., -1., 0., 1., 2., 3.),
            (814.5, 0., 3., -3., -1., 4., 2.),
            (818., 3., 1., 0., -3.6, -4., -3.),
            (821.7, 6., -1., 2., -1.8, -6., -2.),
            (825.4, 2., 2., 1., 2.7, 1., 4.),
            (829., -2., 1., -2., 2., 5., 2.),
            (833., 0., -1., -1., -1., 2., -1.),
            (838., 0., 0., 0., 0., 0., 0.),
        ])*s
        lift, elbow, out, rise, spin, flex = np.array([lift, elbow, out, rise, spin, flex])+extra
        u, v, h = bones[j:j+3]
        upper = basis(u, v).T
        fore = X(np.rad2deg(np.arccos(unit(u) @ unit(v)))) @ upper
        palm = basis(h, -upper[1]).T
        arm = X(-lift) @ Y(-s*out) @ Z(s*twist)
        pronation = Z(s*.38*spin)
        local[:, j-1] = Z(-s*reach) @ Y(-s*rise)
        local[:, j] = arm @ upper
        local[:, j+1] = upper.T @ X(-elbow) @ pronation @ fore
        local[:, j+2] = fore.T @ Z(s*.62*spin) @ X(-flex) @ Y(s*wrist) @ palm
        weights[:, j-1:j+3] = fade(f, 768., 781., 864.3, LAST)[:, None]


def press(f):
    # Clamped cubic. The final four derivatives match the outgoing
    # horizontal speed, vertical impulse and forward angular momentum.
    marks = np.array([
        # frame, pitch of pelvis, leg inclination, knee bend, heel rise
        (790.0, -.8, -1., 1.1, 0.),
        (794.0, .0171, -.8505, 7.3719, .0002),
        (798.0, 2.3436, -.4846, 27.1996, .0033),
        (801.5, 6.6891, .1900, 57.3885, .0112),
        (804.0, 7.7604, 3.6821, 70.3834, 2.3789),
        (805.9, 11.0934, 7.2826, 76.2758, 9.9019),
        (807.4, 12.6823, 13.0227, 73.5123, 13.8276),
        (808.6, 13.6557, 19.5113, 62.1097, 14.0479),
        (809.8, 17.3688, 25.5681, 53.2174, 17.5753),
        (810.8, 21.3747, 30.4001, 40.4843, 23.9767),
        (LAUNCH, 26.3050, 33.4583, 22.3957, 37.6276),
    ])
    t, y = marks[:, 0], marks[:, 1:]
    dt = np.diff(t)
    secant = np.diff(y, axis=0)/dt[:, None]
    A = np.eye(len(t))
    k = np.arange(1, len(t)-1)
    h, g = dt[:-1], dt[1:]
    A[k, k-1], A[k, k], A[k, k+1] = g, 2.*(g+h), h
    rhs = np.zeros_like(y)
    rhs[k] = 3.*(g[:, None]*secant[:-1]+h[:, None]*secant[1:])
    rhs[-1] = [7.3819, 1.9500, -25.0843, 24.4336]
    tangent = np.linalg.solve(A, rhs)
    i = np.clip(np.searchsorted(t, f)-1, 0, len(t)-2)
    u = np.clip((f-t[i])/dt[i], 0., 1.)[:, None]
    values = (y[i]+(y[i+1]-y[i])*u*u*(3.-2.*u)
              +dt[i, None]*u*(1.-u)*((1.-u)*tangent[i]-u*tangent[i+1]))
    values[:, 3] = np.maximum(0., values[:, 3])
    return values.T, y[-1], tangent[-1]


def legs(f, bones, local, weights):
    # Average inclination and knee bend give separate control over how
    # fast the centre moves forward and how hard the legs push upward.
    ready = _through(f, [
        (749., 2.6, 2.4, 4.1, 0.),
        (758., 1.5, 1.4, 3.4, 0.),
        (772., .3, .2, 1.7, 0.),
        (784., -.5, -.7, 1.4, 0.),
        (790., -.8, -1., 1.1, 0.),
    ])
    load, end, rate = press(f)
    pitch, angle, knee, heel = np.where(f >= 790., load, ready)
    opening = f-LAUNCH
    a, t, k, h = end
    da, dt, dk, dh = rate
    for s, j in [(1., 10), (-1., 17)]:
        # One heel finishes the push a little later. The arch of the foot
        # and the straightening of the knee peak on separate beats.
        free = _through(opening, [
            (0., a-t+k*.5, k, -2.52, h-a, 0., 1.),
            (1.50, -.1+.37*s, 3.5+.48*s, -2.55, 33.9-1.7*s, 0., 1.),
            (3.4, -1.2+.6*s, 2.2+.8*s, -2.74, 46.-4.1*s, 1.1*s, .4),
            (5.9, -4.1+1.9*s, 3.5+1.6*s, -3.2, 57.1-1.9*s, 2.1*s, .9),
            (8.8, -2.8+2.6*s, 5.2+2.3*s, -3.5, 54.3+2.8*s, 1.1*s, 1.4),
            (11.2, -.5+1.3*s, 4.3+1.1*s, -3.6, 51.5+2.7*s, 0., .2),
            (14.7, 3.7-1.4*s, 2.4-.4*s, -3.73, 53.-1.5*s, -1.2*s, .2),
            (18.6, 5.6-.7*s, 1.8-.3*s, -3.55, 56.2-1.3*s, -.2*s, .4),
            (22., 2.8+.2*s, 1.3+.5*s, -3.6, 54.+1.4*s, 0., .7),
            (26., 1.1+.6*s, 1.8+.4*s, -3.3, 49.8+.4*s, 0., .9),
            (31., 1.5, 2.9, -2.5, 46.2, 0., 1.),
        ])
        tail = opening*np.clip(1.-opening/1.50, 0., 1.)**2
        free[0] += tail*(da-dt+dk*.5)
        free[1] += tail*dk
        free[3] += tail*(dh-da)
        fixed = np.stack([pitch-angle+knee*.5, knee, np.full_like(f, -2.52),
                          heel-pitch, np.zeros_like(f), np.ones_like(f)])
        thigh, bend, spread, foot, bank, yaw = np.where(opening > 0., free, fixed)
        # Keep the plane of support fixed in X until both toes leave.
        U = X(-thigh) @ Y(-s*spread) @ basis(bones[j], [0., -1., 0.]).T
        V = X(-thigh+bend) @ Y(-s*spread) @ basis(bones[j+1], [0., -1., 0.]).T
        A = X(-pitch) @ Z(s*yaw) @ X(foot+pitch) @ Y(bank)
        local[:, j] = U
        local[:, j+1] = inverse(U) @ V
        local[:, j+2] = inverse(V) @ A
        weights[:, j:j+3] = fade(f, FIRST, 755.5, 835.7, 840.8)[:, None]
    return pitch, heel


def support(f, board, heel, shin):
    # The fabric over the ash and the raised grip strips are displaced by
    # different parts of the same spring key. The load rolls from the ball
    # of the foot to the tip of the great toe during the final push.
    offsets = np.array([
        [-.015244, -.122727, -.069136],
        [-.016397, -.139318, -.066772],
        [ .024850, -.153333, -.064063],
        [-.021263, -.185382, -.066083],
        [-.002468, -.188722, -.063049],
    ])
    A = Z(1.) @ X(heel)
    anchor = .048-move(A, [0., -.186, -.064])[:, 1]
    v = offsets @ inverse(A)
    u = v[..., 1]+anchor[:, None]
    flex = np.interp(f, *board.T)[:, None]

    def sag(y):
        return -.113*(1.-y/2.)**2*(1.+y*.25)

    end = 3.26/16.
    canvas = 5.0245+np.interp(u, [0., end], [sag(0.), sag(end)])*flex
    stripe = 5.035+np.interp(u, [.077, .113], [sag(.077), sag(.113)])*flex
    level = np.where((u >= .077) & (u <= .113), stripe, canvas)
    height = np.max(level-v[..., 2], axis=1)

    # During the roll the leading edge of the grip can sit between two
    # sole vertices. Include the intersection of the triangles at that
    # line, including the small shin contribution at the second vertex.
    p = move(A, [-.02281675, -.15822770, -.06505340])
    w = np.full(len(f), 5./255.)
    mixed = matrix(blend(quaternion(A), quaternion(shin), w))
    q = move(mixed, [-.02294290, -.14792675, -.06413734])
    cut = (.077-anchor-p[:, 1])/np.maximum(q[:, 1]-p[:, 1], 1.e-6)
    edge = 5.035+sag(.077)*flex[:, 0]-p[:, 2]-cut*(q[:, 2]-p[:, 2])
    height = np.where((cut >= 0.) & (cut <= 1.), np.maximum(height, edge), height)
    return xyz(20.245, 78.07+anchor, height+.00032)


def mass(sk, points, frames):
    # Segment masses are fractions of the total. Six samples per segment
    # retain its axial and transverse second moments as the shape changes.
    # The torso is split across the pelvis, lumbar spine, ribs and chest.
    parts = [
        # bone, mass, longitudinal centre, centre offset in Y, axis spreads
        (0, .115, .18, .002, .087, .053, .061),
        (1, .104, .64, -.014, .074, .052, .056),
        (2, .101, .50, -.036, .079, .059, .044),
        (3, .130, .46, -.052, .087, .063, .056),
        (4, .013, .40, .000, .028, .029, .025),
        (5, .070, .45, -.010, .044, .050, .060),
    ]
    for k in [0, 7]:
        parts += [
            (k+6, .016, .59, -.002, .035, .031, .043),
            (k+7, .028, .44, .000, .026, .026, .073),
            (k+8, .016, .43, .000, .022, .022, .076),
            (k+9, .006, .78, .000, .019, .016, .047),
            (k+10, .105, .43, .000, .047, .045, .114),
            (k+11, .046, .43, .000, .032, .035, .118),
            (k+12, .014, .40, .000, .024, .021, .067),
        ]
    data = np.array(parts)
    j = data[:, 0].astype(int)
    axis = sk[j, 1]-sk[j, 0]
    centre = data[:, 2:3]*axis
    centre[:, 1] += data[:, 3]
    centre[j == 12, 2] -= .032
    centre[j == 19, 2] -= .032
    up = np.where(np.isin(j, [12, 19])[:, None], [0., 0., 1.], [0., -1., 0.])
    rays = inverse(basis(axis, up))*data[:, 4:, None]*np.sqrt(3.)
    rest = centre[:, None, :]+np.concatenate([rays, -rays], axis=1)
    x = points[:, j, None, :]+rest @ inverse(frames[:, j])
    x = x.reshape(len(points), -1, 3)
    m = np.repeat(data[:, 1], 6)
    m /= m.sum()
    c = m @ x
    return c, x-c[:, None, :], m


def skew_vector(M):
    return xyz(M[..., 1, 2]-M[..., 2, 1], M[..., 2, 0]-M[..., 0, 2],
               M[..., 0, 1]-M[..., 1, 0])


def step_rotation(v):
    # Small rotation vectors in radians, with the exact zero limit.
    x, y, z = np.moveaxis(v, -1, 0)
    a = np.zeros_like(x)
    skew = np.stack([xyz(a, -z, y), xyz(z, a, -x), xyz(-y, x, a)], axis=-2)
    h = np.sum(v*v, axis=-1)[..., None, None]
    return np.eye(3)+(1.-h/6.+h*h/120.)*skew+(.5-h/24.+h*h/720.)*(skew @ skew)


def rotation(f, cloud, m, launch, touch):
    """Shoot a single conserved angular momentum between the two poses.

    For neighbouring poses a and b relative to the mass centre, choose
    the root orientations R and S so sum(m * cross(Ra, Sb)) = L * dt.
    When the arms tuck or the back opens, rotation consequently changes
    without changing the inertial vector L.
    """
    C = inverse(cloud[:-1]) @ (cloud[1:]*m[:, None])
    dt = np.diff(f)/24.
    # Linearization of the cross products with respect to a small turn.
    tr = np.trace(C, axis1=-2, axis2=-1)[:, None, None]
    J = np.linalg.inv(np.eye(3)*tr-inverse(C))
    initial = skew_vector(C)

    def fly(momentum):
        path = np.empty((len(f), len(momentum), 3, 3))
        path[0] = launch
        for i in range(len(dt)):
            goal = move(inverse(path[i]), momentum)*dt[i]
            increment = step_rotation(move(J[i], goal-initial[i]))
            for _ in range(2):
                miss = goal-skew_vector(C[i] @ inverse(increment))
                increment = step_rotation(move(J[i], miss)) @ increment
            path[i+1] = path[i] @ increment
        return path

    momentum = np.array([.315, 0., 0.])
    probes = np.vstack([np.zeros(3), np.eye(3)*1.e-5])
    for _ in range(9):
        path = fly(momentum+probes)
        error = skew_vector(inverse(touch) @ path[-1])*.5
        if np.linalg.norm(error[0]) < 1.e-9:
            assert np.max(abs(path[-1, 0]-touch)) < 1.e-7
            return path[:, 0], momentum
        jac = (error[1:]-error[0]).T/1.e-5
        momentum -= np.linalg.solve(jac, error[0])
    raise ArithmeticError('Could not fit the launch rotation to the water contact')


def solve(f, sk, loc, root, local, board, info=None):
    a, b = np.searchsorted(f, [LAUNCH, CONTACT])
    assert abs(f[a]-LAUNCH) < .0001 and abs(f[b]-CONTACT) < .0001
    bones = sk[:, 1]-sk[:, 0]
    target = matrix(local)
    w = np.zeros(local.shape[:2])
    trunk(f, target, w)
    arms(f, bones, target, w)
    pitch, heel = legs(f, bones, target, w)
    q = blend(local, quaternion(target), w)
    points, frames = pose(sk, q)
    centre, cloud, m = mass(sk, points, frames)
    rot = matrix(root)
    p = loc.copy()
    # Solve the centre of the planted ankles against the flexing plank.
    prep = slice(0, a+1)
    R = X(pitch[prep])
    ankle = .5*(points[prep, 12]+points[prep, 19])
    origin = support(f[prep], board, heel[prep], R @ frames[prep, 11])-move(R, ankle)
    load = _ease(f[prep], FIRST, 755.5)
    p[prep] += load[:, None]*(origin-p[prep])
    r = root.copy()
    r[prep] = blend(root[prep], quaternion(R), load)
    rot[prep] = matrix(r[prep])

    # The hands touch at the previous instant. The required horizontal
    # speed and vertical impulse follow from the two mass-centre positions.
    air = slice(a, b+1)
    flight, L = rotation(f[air], cloud[air], m, rot[a], rot[b])
    c0 = p[a]+rot[a] @ centre[a]
    c1 = p[b]+rot[b] @ centre[b]
    t = (f[air]-f[a])/24.
    g = np.array([0., 0., -9.81])
    speed = (c1-c0)/t[-1]-.5*t[-1]*g
    c = c0+t[:, None]*(speed+.5*t[:, None]*g)
    rot[air] = flight
    p[air] = c-move(flight, centre[air])

    # As the hands seat, water pressure takes up the residual rotation.
    # Match velocities at the boundary and return the hips and legs to
    # the recorded underwater path before their own surface contacts.
    delta = f[b:]-f[b]
    turn = .5*skew_vector(inverse(rot[b-1]) @ rot[b])/(f[b-1]-f[b])
    turn -= .5*skew_vector(inverse(rot[b+1]) @ rot[b])/(f[b+1]-f[b])
    v = (p[b]-p[b-1])/(f[b]-f[b-1])-(loc[b+1]-loc[b])/(f[b+1]-f[b])
    damp = delta*np.maximum(1.-delta/1.84, 0.)**2
    rot[b:] = rot[b:] @ step_rotation(damp[:, None]*turn)
    p[b:] += damp[:, None]*v
    r = blend(root, quaternion(rot), ((f > FIRST) & (f < CONTACT+1.84)).astype(float))
    if info is not None:
        info.update(launch_velocity=speed, angular_momentum=L, launch_centre=c0, entry_centre=c1)
    return p, r, q


# The familiar hand model carries a little curl in all four fingers and
# the thumb is abducted. At entry, lengthen the fingers from the knuckles,
# draw them together and rotate the thumb in toward the first finger.
FINGERS = [
    (768., 0., 0.),
    (781., .31, .23),
    (787.6, .58, .54),
    (795., .16, .23),
    (804.8, .03, .08),
    (810.3, .09, .17),
    (814.6, .36, .58),
    (818.5, .74, .83),
    (821.2, .83, .64),
    (824.8, .38, .24),
    (828., .51, .39),
    (833., .82, .73),
    (837., .98, .96),
    (840., 1., 1.),
    (843.1, 1., 1.),
    (849., .85, .90),
    (858., .54, .61),
    (867., 0., 0.),
]


def finger_offsets(v, sk):
    delta = np.zeros_like(v)
    bones = sk[:, 1]-sk[:, 0]
    for s, j in [(1., 9), (-1., 16)]:
        arm = basis(bones[j-2], bones[j-1]).T
        palm = basis(bones[j], -arm[1]).T
        sign = np.array([s, 1., -1.])
        mask = v[:, 0]*s > .37
        point = ((v[mask]-sk[j, 0]) @ palm.T)*sign
        u, y, z = point.T
        knuckle = _ease(z, .071, .116)
        q = np.deg2rad(21.)*knuckle
        a, h = u+.013, z-.088
        reach = xyz(a*np.cos(q)+h*np.sin(q)-.013, y,
                    h*np.cos(q)-a*np.sin(q)+.088)
        group = (.006*_ease(-y, .028, .036)-.0036*_ease(y, -.007, .001)
                 -.0036*_ease(y, .017, .024))
        reach[:, 1] += _ease(z, .092, .147)*group

        thumb = (_ease(.75*(-u-.026)+.6*(-y-.035)-.17*(z-.058), -.002, .033)
                 *_ease(z, .012, .046)*_ease(z, .103, .091))
        base = np.array([-.033, -.042, .046])
        a, b, h = (point-base).T
        eta = np.deg2rad(30. if s > 0. else 31.)*thumb
        phi = np.deg2rad(16. if s > 0. else 21.)*thumb
        a, h = a*np.cos(eta)+h*np.sin(eta), h*np.cos(eta)-a*np.sin(eta)
        b, h = b*np.cos(phi)+h*np.sin(phi), h*np.cos(phi)-b*np.sin(phi)
        change = (reach-point)*(1.-thumb[:, None])
        change += xyz(a, b, h)+base-point
        delta[mask] = (change*sign) @ palm
    return delta


def skin_transforms(sk, points, frames, weights):
    """Dual-quaternion skinning, matching the preserve-volume armature."""
    q = quaternion(frames)
    for j, parent in enumerate(PARENTS[1:], 1):
        opposite = np.sum(q[..., j, :]*q[..., parent, :], axis=-1) < 0.
        q[..., j, :] *= np.where(opposite[..., None], -1., 1.)
    t = points-move(frames, sk[:, 0])
    twin = _rot(np.concatenate([np.zeros_like(t[..., :1]), t], axis=-1), q)
    if q.ndim == 2:
        average = weights @ q
        dual = weights @ twin
    else:
        average = np.einsum('ij,ijk->ik', weights, q)
        dual = np.einsum('ij,ijk->ik', weights, twin)
    conjugate = average*[1., -1., -1., -1.]
    shift = _rot(dual, conjugate)[..., 1:]/np.sum(average*average, axis=-1, keepdims=True)
    return matrix(average), shift


def nearby(source, samples, count=6):
    # A small inverse-distance stencil in the bind pose. It is also used
    # for the beads on the moving wool and skin.
    ii, ww = [], []
    length = np.sum(source*source, axis=1)
    for start in range(0, len(samples), 128):
        v = samples[start:start+128]
        d = length+np.sum(v*v, axis=1, keepdims=True)-2.*(v @ source.T)
        ix = np.argpartition(d, count, axis=1)[:, :count]
        w = (np.take_along_axis(d, ix, axis=1)+.005**2)**-2.
        ii.append(ix)
        ww.append(w/w.sum(1, keepdims=True))
    return np.concatenate(ii), np.concatenate(ww)


def shoulder_mask(v):
    x, _, z = v.T
    return (_ease(abs(x), .082, .149)*_ease(abs(x), .324, .224)
            *_ease(z, .255, .354)*_ease(z, .588, .517))


def deltoid(sk, points, rest, tri, mask):
    # Relax the skin over each moving shoulder in its posed frame. Densely
    # packed edges inside the armpit open as a fold, avoiding the long
    # stretched triangles of a single hard hinge at the humeral head.
    pairs = np.r_[tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]
    pairs = pairs[mask[pairs].sum(1) > .0001]
    i, j = np.unique(np.sort(pairs, axis=1), axis=0).T
    length = np.linalg.norm(rest[j]-rest[i], axis=1)
    weight = 1./np.maximum(.007, length)
    total = (np.bincount(i, weight, minlength=len(rest))
             +np.bincount(j, weight, minlength=len(rest)))
    scale = mask/np.maximum(total, 1.e-6)
    v = points.copy()
    for _ in range(14):
        edge = v[j]-v[i]
        stretch = 1.-length/np.maximum(np.linalg.norm(edge, axis=1), .0002)
        coeff = weight*(.18+.73*np.maximum(0., stretch))
        force = edge*coeff[:, None]
        delta = np.zeros_like(v)
        np.add.at(delta, i, force)
        np.add.at(delta, j, -force)
        v += .74*delta*scale[:, None]+.025*mask[:, None]*(points-v)
    # Retain the cap of the deltoid after distributing the strain.
    shoulder = np.where(rest[:, 0:1] > 0., sk[7, 0], sk[14, 0])
    radius = np.linalg.norm(rest-shoulder, axis=1)
    cross = np.cross(v[tri[:, 1]]-v[tri[:, 0]], v[tri[:, 2]]-v[tri[:, 0]])
    normal = np.zeros_like(v)
    for k in range(3):
        np.add.at(normal, tri[:, k], cross)
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1.e-9)
    lost = np.sum((points-v)*normal, axis=1)
    cap = .005*np.exp(-((radius-.060)/.045)**2)
    v += normal*(mask*(.62*np.clip(lost, 0., .015)+cap))[:, None]
    return v-points


def jersey(rest, cloth, skin, points, chest):
    # Use the side view in the ribcage frame to keep the lower armhole
    # outside the moving fold. Both sides of a fabric seam share the lift.
    x, _, z = rest.T
    falloff = (_ease(abs(x), .123, .158)*_ease(z, .237, .309)*_ease(z, .452, .379))
    disp = np.zeros_like(rest)
    m = points @ chest
    for side in [1., -1.]:
        active = (side*x > .096) & (z > .219) & (z < .463)
        top = cloth[active[cloth]]
        tri = skin[active[skin].all(1)]
        a, b, c = m[tri].transpose(1, 0, 2)
        u, v = b-a, c-a
        det = u[:, 1]*v[:, 2]-u[:, 2]*v[:, 1]
        det = np.where(abs(det) > 1.e-9, det, 1.e10)
        depth = []
        for lo in range(0, len(top), 96):
            k = top[lo:lo+96]
            y = m[k, 1:2]-a[:, 1]
            h = m[k, 2:3]-a[:, 2]
            r = (y*v[:, 2]-h*v[:, 1])/det
            t = (h*u[:, 1]-y*u[:, 2])/det
            offset = side*(a[:, 0]+r*u[:, 0]+t*v[:, 0]-m[k, 0:1])
            valid = (r >= 0.) & (t >= 0.) & (r+t <= 1.) & (abs(offset) < .029) & (abs(det) < 1.)
            depth.append(np.max(np.where(valid, offset, -.1), axis=1))
        gap = np.clip(np.concatenate(depth)+.005, 0., .024)
        vv = rest[top]
        radius = np.sum(vv*vv, axis=1)
        w = np.exp(-(radius[:, None]+radius[None, :]-2.*(vv @ vv.T))/(.021**2))
        smooth = w @ gap/w.sum(1)
        clearance = .003+.4*gap+.7*smooth
        disp[top] = (falloff[top]*clearance*side)[:, None]*chest[:, 0]
    return disp


SHAPES = [
    # frame and the weights of five shoulder poses
    (767., 0., 0., 0., 0., 0.),
    (785., 1., 0., 0., 0., 0.),
    (790., 1., 0., 0., 0., 0.),
    (802., 0., 0., 0., 0., 0.),
    (807., 0., 0., 0., 0., 0.),
    (813.5, 0., 1., 0., 0., 0.),
    (820.5, 0., 0., 1., 0., 0.),
    (829., 0., 0., 0., 1., 0.),
    (837., 0., 0., 0., 0., 1.),
    (860., 0., 0., 0., 0., 1.),
    (871., 0., 0., 0., 0., 0.),
]


def sample(f, v, times):
    i = np.clip(np.searchsorted(f, times), 1, len(f)-1)
    u = (times-f[i-1])/(f[i]-f[i-1])
    return v[i-1]+(v[i]-v[i-1])*u.reshape((-1,)+(1,)*(v.ndim-1))


def shoulders(f, q, sk, rest, src):
    stamps = np.array([783., 813.5, 820.5, 829., 837.])
    points, frames = pose(sk, sample(f, q, stamps))
    materials = list(src['materials'])
    skin = src['f'][src['mi'] == materials.index('skin')]
    cloth = np.unique(src['f'][src['mi'] == materials.index('cloth')])
    mask = shoulder_mask(rest)
    cloth = cloth[mask[cloth] > .0001]
    ids = np.unique(skin)
    ids = ids[mask[ids] > .0001]
    ix, w = nearby(rest[ids], rest[cloth])
    k = ids[ix]
    shapes = []
    for p, A in zip(points, frames):
        R, t = skin_transforms(sk, p, A, src['w']/255.)
        v = move(R, rest)+t
        correction = deltoid(sk, v, rest, skin, mask)
        field = (correction[k]*w[..., None]).sum(1)
        follow = move(R[k], rest[cloth, None])+t[k]+correction[k]
        fit = ((follow-v[cloth, None])*w[..., None]).sum(1)
        correction[cloth] = (.70*field+.18*fit)*mask[cloth, None]
        correction += jersey(rest, cloth, skin, v+correction, A[3])
        shapes.append(move(inverse(R), correction))
    return np.stack(shapes)


def dressing(source, extra, shapes):
    # Offset the matching beads. Restrict the lookup to the two small
    # regions around the shoulder seam, retaining the original vertex order.
    result = np.zeros((len(shapes), len(extra), 3), dtype='f')
    for side in [1., -1.]:
        def patch(v, side=side):
            x, _, z = v.T
            return np.flatnonzero((x*side > .06) & (x*side < .35) & (z > .22) & (z < .605))
        i, j = patch(source), patch(extra)
        nearest, w = nearby(source[i], extra[j], count=4)
        result[:, j] = np.sum(shapes[:, i[nearest]]*w[None, ..., None], axis=2)
    return result


def spray(f, sk, motion, board, src, hands, shapes, info):
    # Reuse the same 250 beads, detachment times, sizes and lifetimes
    # as sling.spray(444). Sample the newly posed skin at each release.
    rng = np.random.default_rng(444*5115)
    groups = [(9, 36, -3.1, 1.711), (16, 43, -2.734, 1.612), (9, 13, 4.35, 1.79),
              (16, 11, 4.74, 1.38), (12, 47, .53, .863), (19, 52, 1.163, .895),
              (10, 14, -.12, 1.63), (17, 12, .33, 1.383), (8, 9, -2., 1.57),
              (15, 13, -1.942, 1.667)]
    vertices = src['v']
    cloth = np.unique(src['f'][src['mi'] == list(src['materials']).index('cloth')])
    records = []
    for j, n, dt, spread in groups:
        t = LAUNCH+np.clip(dt+rng.normal(0., spread, n), -7.32, 8.73)
        possible = np.flatnonzero(src['w'][:, j] > 210)
        length = np.linalg.norm(vertices[possible]-src['sk'][j, 0].astype(float), axis=1)
        probability = (length/length.max())**(7.1 if j in [9, 16] else 3.)
        if j in [10, 17]:
            probability *= np.isin(possible, cloth)
            probability += 1.e-8
        choose = possible[rng.choice(len(possible), n, p=probability/probability.sum())]
        radius = .00067+.00278*rng.beta(1.68, 2.76, n)
        kick = rng.uniform(.067, .413, n)
        drift = rng.normal(0., .177, (n, 3))
        gain = rng.uniform(.92, 1.037, n)
        slip = rng.uniform(.36, .83, n) if j in [12, 19] else np.zeros(n)
        life = rng.uniform(13., 28., n)
        records.append(np.column_stack([np.full(n, j), choose, t, radius, kick, drift, gain, slip, life]))
    data = np.concatenate(records)
    joint, index = data[:, :2].T.astype(int)
    start, radius, kick = data[:, 2:5].T
    drift = data[:, 5:8]
    gain, slip, life = data[:, 8:].T
    stamps = (start[:, None]+np.array([-.133, 0., .133])).ravel()
    ids = np.repeat(index, 3)
    loc, r, q = (sample(f, v, stamps) for v in motion)
    points, frames = pose(sk, q)
    R, shift = skin_transforms(sk, points, frames, src['w'][ids]/255.)
    palm = _through(stamps, FINGERS)
    grip = np.where(vertices[ids, 0] > 0., palm[0], palm[1])
    bind = vertices[ids].astype(float)+hands[ids]*grip[:, None]
    bind += np.einsum('si,sij->ij', _through(stamps, SHAPES), shapes[:, ids])
    for offsets, control in src['details']:
        bind += offsets[ids]*np.interp(stamps, *control.T)[:, None]
    posed = move(R, bind)+shift
    world = matrix(r)
    sites = (loc+move(world, posed)).reshape(-1, 3, 3)
    centers = points[1::3][np.arange(len(joint)), joint]
    away = move(world[1::3], posed[1::3]-centers)
    p = sites[:, 1].copy()
    v = (sites[:, 2]-sites[:, 0])*(24./.266)
    v += unit(away)*kick[:, None]+drift
    v *= gain[:, None]
    v[:, 1] -= slip

    # Integrate the new initial conditions at 288 Hz. Suppress each drop
    # on its first return to the moving board or the pool.
    ca = .48*3.*1.216/(8.*998.*radius[:, None])
    ca *= .872+rng.uniform(0., .31, ca.shape)
    flow = np.array([.13, .041, 0.])
    g = np.array([0., 0., -9.80665])
    first, last = int(start.min()-2.), int(start.max()+31.)
    times = np.arange(first, last+1)
    xyz_frames, speed = [], []
    for k in range((last-first)*12+1):
        now = first+k/12.
        if k % 12 == 0:
            xyz_frames.append(p.copy())
            speed.append(v.copy())
        dt = np.clip((now+1./12.-start)/24., 0., 1./288.)[:, None]
        rel = v-flow
        acceleration = g-ca*np.linalg.norm(rel, axis=1, keepdims=True)*rel
        p += dt*(v+.5*dt*acceleration)
        v += dt*acceleration
    pos, speed = np.stack(xyz_frames), np.stack(speed)
    age = times[:, None]-start
    show = (_ease(age, -.013, .784)*_ease(life-age, 0., 4.1)
            *_ease(pos[..., 2], .047, .237))
    along = pos[..., 1]-78.07
    lateral = abs(pos[..., 0]-20.245)
    depth = np.clip(1.-along/2., 0., 1.)
    bend = -.113*depth*depth*(1.5-.5*depth)*np.interp(times, *board.T)[:, None]
    stripe = np.any(abs(along[..., None]-[.095, .205, .315]) <= .018, axis=2)
    surface = 5.0245+.0105*stripe+bend
    back = ((pos[..., 2] < surface+radius) & (lateral < .305)
            & (along > 0.) & (along < 3.26) & (age > .01) & (speed[..., 2] < 0.))
    show[np.maximum.accumulate(back, axis=0)] = 0.

    # Keep the existing Fibonacci sphere indexing and the volume of each
    # ellipsoid, turning its long axis into the instantaneous velocity.
    i = np.arange(26)
    angle = i*(3.-np.sqrt(5.))*np.pi
    z = (i+.5)*(2./len(i))-1.
    ring = np.sqrt(1.-z*z)
    base = xyz(np.cos(angle)*ring, np.sin(angle)*ring, z)
    long_axis = unit(speed)
    x = unit(np.cross(long_axis, [0., 1., 0.]))
    y = np.cross(long_axis, x)
    stretch = (1.+.22*_ease(np.linalg.norm(speed, axis=-1), 1.2, 6.4)
               +.38*np.exp(-abs(age)*.854))
    width = radius*np.maximum(.001, show)
    transverse = (width/np.sqrt(stretch))[..., None]
    M = np.stack([x*transverse, y*transverse, long_axis*(stretch*width)[..., None]], axis=-2)
    verts = pos[..., None, :]+base @ M
    assert np.all(np.isfinite(verts)) and np.ptp(pos, axis=(0, 1)).max() < 19.
    info.update(drops=len(start), peak_drops=int((width > .0001).sum(1).max()))
    return times, verts.reshape(len(times), -1, 3).astype('f')


def update_spray(obj, times, coords):
    mesh = obj.data
    blocks = mesh.shape_keys.key_blocks
    assert len(blocks) == len(times) and len(mesh.vertices) == coords.shape[1]
    mesh.vertices.foreach_set('co', coords[0].ravel())
    for i, key in enumerate(blocks):
        assert key.name == ('Gather' if i == 0 else f'Arc {times[i]:04d}')
        key.data.foreach_set('co', coords[i].ravel())
    mesh.shape_keys.update_tag()
    mesh.update()
    obj.update_tag()


def write_curve(curve, f, values):
    import bpy

    old = _rows(curve)
    rows = np.r_[old[old[:, 0] < f[0]], np.c_[f, values], old[old[:, 0] > f[-1]]].astype('f')
    assert np.isfinite(rows).all() and np.min(np.diff(rows[:, 0])) > 0.
    points = curve.keyframe_points
    code = bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    points.clear()
    points.add(len(rows))
    points.foreach_set('co', rows.ravel())
    points.foreach_set('interpolation', np.full(len(rows), code, dtype=np.int32))
    curve.update()
    assert len(points) == len(rows)


def node(group, kind, x, y, label):
    n = group.nodes.new(kind)
    n.location = x, y
    n.label = label
    return n


def control(group, label, f, values, x, y):
    out = node(group, 'ShaderNodeValue', x, y, label).outputs[0]
    out.default_value = 0.
    out.keyframe_insert(data_path='default_value', frame=float(f[0]), group='Swan dive')
    curve = group.animation_data.action.fcurves.find(out.path_from_id('default_value'))
    write_curve(curve, f, values)
    return out


def value_curve(group, label):
    n = next(n for n in group.nodes if n.type == 'VALUE' and n.label == label)
    out = n.outputs[0]
    c = group.animation_data.action.fcurves.find(out.path_from_id('default_value'))
    return out, c


def portrait(body, f, q):
    # Keep the face rig and the small skin displacements in agreement.
    group = body.modifiers['Portrait modeling'].node_group

    def angle(j):
        m = matrix(q[:, j])
        return np.rad2deg(np.arctan2(m[:, 2, 1], m[:, 2, 2]))

    breath = _ease(angle(20), .7, 7.8)
    lag = np.interp(f-.67, f, breath)
    eyes = -.5*(angle(23)+angle(24))
    lids = _ease(angle(21), 0., 24.7)
    cues = {
        'Diction': .71*breath+.29*lag,
        'Eyelids': (1.-lids)*np.clip(eyes/10., -1., 1.),
        'Lip round': .44*lag+.22*(lag-breath),
    }
    weight = fade(f, 774., 781., 827., 832.8)
    for j, (name, target) in enumerate(cues.items()):
        previous, c = value_curve(group, name)
        old = np.array([c.evaluate(float(t)) for t in f])
        sockets = [link.to_socket for link in previous.links]
        y = -2020.-j*310.
        delta = control(group, 'Dive • '+name, f, weight*(target-old), -2110, y)
        n = node(group, 'ShaderNodeMath', -1870, y, 'Movement of the face')
        n.operation = 'ADD'
        group.links.new(previous, n.inputs[0])
        group.links.new(delta, n.inputs[1])
        for socket in sockets:
            group.links.new(n.outputs[0], socket)
    group.animation_data.action.update_tag()
    group.update_tag()


def vectors(mesh, name=None):
    v = np.empty((len(mesh.vertices), 3), dtype='f')
    if name is None:
        mesh.vertices.foreach_get('co', v.ravel())
    else:
        mesh.attributes[name].data.foreach_get('vector', v.ravel())
    return v.astype(float)


def cloth_and_skin(body, extra, f, sk, q, src):
    # Add fields to the existing shared pre-armature group. Nothing is
    # added to the modifier stacks and all mesh indices stay unchanged.
    group = body.modifiers['Expression'].node_group
    assert extra.modifiers['Expression'].node_group == group
    assert body.data.users == 1 and extra.data.users == 1
    rest = vectors(body.data)
    detail = vectors(extra.data)
    assert len(rest) == len(src['v'])
    palm = vectors(body.data, 'Palms 444')
    face = vectors(body.data, 'Expression 444')
    tension = vectors(body.data, 'Tension 444')
    value = _rows(value_curve(group, 'Expression')[1])
    curl = _rows(value_curve(group, 'Fingers')[1])
    knit = _rows(value_curve(body.modifiers['Jersey • gathering 444'].node_group, 'Tension 444')[1])
    src['details'] = [(palm, curl), (face, value), (tension, knit)]
    bind = rest+palm+.47*face+tension
    beads = detail+vectors(extra.data, 'Palms 444')+.47*vectors(extra.data, 'Expression 444')
    hands = finger_offsets(bind, sk)
    fingers = finger_offsets(beads, sk)
    shapes = shoulders(f, q, sk, bind, src)
    trim = dressing(bind, beads, shapes)
    assert np.max(abs(shapes)) < .085
    sink = next(n for n in group.nodes if n.bl_idname == 'GeometryNodeSetPosition').inputs['Offset']
    current = sink.links[0].from_socket
    frame = np.unique(np.r_[np.arange(766., 872.1, .25), LAUNCH, CONTACT])

    def scalar(op, x, y, label, *args):
        n = node(group, 'ShaderNodeMath', x, y, label)
        n.operation = op
        for k, socket in enumerate(args):
            if isinstance(socket, float):
                n.inputs[k].default_value = socket
            else:
                group.links.new(socket, n.inputs[k])
        return n.outputs[0]

    def field(label, index, surface, accents, amount):
        nonlocal current
        name = 'Swan • '+label
        for mesh, data in [(body.data, surface), (extra.data, accents)]:
            assert name not in mesh.attributes
            attr = mesh.attributes.new(name=name, domain='POINT', type='FLOAT_VECTOR')
            attr.data.foreach_set('vector', np.ascontiguousarray(data, dtype='f').ravel())
        x, y = -1520+index*245, -1180.
        source = node(group, 'GeometryNodeInputNamedAttribute', x, y, label)
        source.data_type = 'FLOAT_VECTOR'
        source.inputs['Name'].default_value = name
        mul = node(group, 'ShaderNodeVectorMath', x, y+285., label)
        mul.operation = 'SCALE'
        group.links.new(source.outputs[0], mul.inputs[0])
        group.links.new(amount, mul.inputs['Scale'])
        add = node(group, 'ShaderNodeVectorMath', x, y+570., label)
        add.operation = 'ADD'
        group.links.new(current, add.inputs[0])
        group.links.new(mul.outputs[0], add.inputs[1])
        current = add.outputs[0]

    left, right = _through(frame, FINGERS)
    L = control(group, 'Left fingers', frame, left, -2390, -1320)
    R = control(group, 'Right fingers', frame, right, -2390, -1530)
    pos = node(group, 'GeometryNodeInputPosition', -2850, -840, 'Rest position')
    split = node(group, 'ShaderNodeSeparateXYZ', -2630, -840, 'Across the hands')
    group.links.new(pos.outputs[0], split.inputs[0])
    choose = scalar('GREATER_THAN', -2390, -880, 'Left side', split.outputs[0], 0.)
    difference = scalar('SUBTRACT', -2150, -1320, 'Release', L, R)
    amount = scalar('MULTIPLY_ADD', -1900, -1020, 'Open palms', choose, difference, R)
    field('Fingers', 0, hands, fingers, amount)
    labels = ['Balance', 'Push from the plank', 'Open chest', 'Close the arms', 'Entry']
    for i, (label, a) in enumerate(zip(labels, _through(frame, SHAPES))):
        amount = control(group, label, frame, a, -1520+(i+1)*245, -1480)
        field(label, i+1, shapes[i], trim[i], amount)
    group.links.new(current, sink)
    assert all(link.is_valid for link in group.links)
    group.animation_data.action.update_tag()
    group.update_tag()
    body.data.update()
    extra.data.update()
    return hands, shapes


def apply(sc):
    """Fit the high diver already present in SURF. Other actors retain their takes."""
    body, extra = sc.objects[BODY], sc.objects[DETAIL]
    rig = body.parent
    assert rig == extra.parent and rig.rotation_mode == 'QUATERNION'
    action = rig.animation_data.action
    assert action.users == 1
    groups = {}
    for c in action.fcurves:
        groups.setdefault(c.data_path, []).append(c)
    f = timeline(_rows(groups['location'][0])[:, 0])
    board = _rows(sc.objects[BOARD].data.shape_keys.animation_data.action.fcurves[0])

    def read(path, fallback):
        if path not in groups:
            return np.broadcast_to(np.array(fallback), (len(f), len(fallback))).copy()
        channel = sorted(groups[path], key=lambda c: c.array_index)
        assert len(channel) == len(fallback) and all(not c.modifiers for c in channel)
        return np.stack([np.interp(f, *_rows(c).T) for c in channel], axis=1)

    def write(path, old, value):
        if np.max(abs(value-old)) < 1.e-7:
            return 0
        assert np.max(abs(value[[0, -1]]-old[[0, -1]])) < 1.e-8
        if value.shape[1] == 4:
            assert np.min(np.sum(value[1:]*value[:-1], axis=1)) > .90, path
        for c in groups[path]:
            write_curve(c, f, value[:, c.array_index])
        return len(groups[path])

    loc = read('location', rig.location)
    root = read('rotation_quaternion', rig.rotation_quaternion)
    bones = [rig.pose.bones[name] for name in _BONES]
    paths = [pb.path_from_id('rotation_quaternion') for pb in bones]
    sk = np.array([[tuple(pb.bone.head_local), tuple(pb.bone.tail_local)] for pb in bones])
    rest = np.stack([np.array(pb.bone.matrix_local.to_3x3()) for pb in bones])
    raw = np.stack([read(path, pb.rotation_quaternion) for path, pb in zip(paths, bones)], axis=1)
    local = raw.copy()
    local[:, :, 1:] = np.einsum('tjk,jik->tji', raw[:, :, 1:], rest)
    info = {'actor': 444, 'frames': (FIRST, LAST), 'samples': len(f), 'launch': LAUNCH, 'touch': CONTACT}
    p, r, q = solve(f, sk, loc, root, local, board, info)
    with np.load(ROOT/'geometry/people/bm06.npz') as file:
        src = {name: file[name] for name in ('v', 'w', 'f', 'mi', 'materials', 'sk')}
    assert np.max(abs(src['sk']-sk)) < .0001
    hands, shapes = cloth_and_skin(body, extra, f, sk, q, src)
    portrait(body, f, q)
    times, coords = spray(f, sk, (p, r, q), board, src, hands, shapes, info)
    update_spray(sc.objects[DROPS], times, coords)
    changed = write('location', loc, p)+write('rotation_quaternion', root, r)
    for j, path in enumerate(paths):
        diff = q[:, j]-local[:, j]
        diff[:, 1:] = diff[:, 1:] @ rest[j]
        changed += write(path, raw[:, j], raw[:, j]+diff)
    action.update_tag()
    rig.update_tag()
    info['curves'] = changed
    return {key: v.tolist() if isinstance(v, np.ndarray) else v for key, v in info.items()}
