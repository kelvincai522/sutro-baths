"""Three seated descents on the brass chutes.

The armature carries both the figure and the detail mesh. The seated hip,
timing along the brass, and the pose at entry come from the original take.
All angles are in degrees in the bather's own frame, left, back and up.
"""
from itertools import pairwise

import numpy as np


def _ease(x, a, b):
    u = np.clip((x-a)/(b-a), 0., 1.)
    return (3.-2.*u)*u*u


def _through(f, keys):
    """Shape-preserving Hermite curves, with zero slope at reversals."""
    a = np.asarray(keys, dtype=float)
    t, y = a[:, 0], a[:, 1:]
    dt = np.diff(t)[:, None]
    v = np.diff(y, axis=0)/dt
    tangent = np.zeros_like(y)
    c = 2.*dt[1:]+dt[:-1]
    d = dt[1:]+2.*dt[:-1]
    tangent[1:-1] = np.divide(
        (c+d)*v[:-1]*v[1:], c*v[1:]+d*v[:-1],
        out=np.zeros_like(v[1:]), where=v[:-1]*v[1:] > 0.)
    left = np.clip(np.searchsorted(t, f, side='right')-1, 0, len(t)-2)
    u = np.clip((f-t[left])[:, None]/dt[left], 0., 1.)
    return (y[left] + (y[left+1]-y[left])*u*u*(3.-2.*u)
            + dt[left]*u*(1.-u)*((1.-u)*tangent[left]-u*tangent[left+1])).T


def _axis(k, degrees):
    u = np.deg2rad(degrees)*.5
    q = np.zeros(np.shape(u)+(4,))
    q[..., 0], q[..., k+1] = np.cos(u), np.sin(u)
    return q


def _x(a):
    return _axis(0, a)


def _y(a):
    return _axis(1, a)


def _z(a):
    return _axis(2, a)


def _inv(q):
    return q*np.array([1., -1., -1., -1.])


def _rot(*seq):
    q = seq[0]
    for r in seq[1:]:
        a, b, c, d = np.moveaxis(q, -1, 0)
        e, f, g, h = np.moveaxis(r, -1, 0)
        q = np.stack((a*e-b*f-c*g-d*h, a*f+b*e+c*h-d*g,
                      a*g+c*e+d*f-b*h, a*h+d*e+b*g-c*f), axis=-1)
    return q


def _unit(v):
    return v/np.linalg.norm(v, axis=-1, keepdims=True)


def _rest(down, forward):
    """Rotation from the limb's rest shape to its neutral bending plane."""
    z = -_unit(down)
    x = _unit(np.cross(-np.asarray(forward), z))
    m = np.stack([x, np.cross(z, x), z])
    assert np.trace(m) > -0.99
    return _unit(np.array([1.+np.trace(m), m[2, 1]-m[1, 2],
                           m[0, 2]-m[2, 0], m[1, 0]-m[0, 1]]))


def _move(q, v):
    return _rot(q, np.r_[0., v], _inv(q))[1:]


class Rider:
    """The chest, gaze and limb chains have independent times of release."""
    def __init__(self, frames, local, sk):
        self.f = frames
        self.old = local
        self.q = local.copy()
        self.axes = sk[:, 1]-sk[:, 0]

    def replace(self, j, target, w):
        src = self.old[:, j]
        norm = np.linalg.norm(src, axis=1, keepdims=True)
        sign = np.where((src*target).sum(1, keepdims=True) < 0., -1., 1.)
        blended = _unit((1.-w[:, None])*src/norm + w[:, None]*sign*target)
        use = w > 0.
        self.q[use, j] = (blended*norm)[use]

    def trunk(self, keys, w):
        # Let the pelvis carry the speed. The ribcage and clavicles follow
        # the waist by a little over one frame through the lower turn.
        for j, bend, twist, side, lag in [(1, .39, .22, .37, 0.),
                                           (2, .36, .38, .35, .58),
                                           (3, .25, .40, .28, 1.16)]:
            lean, yaw, cant = _through(self.f-lag, keys)
            self.replace(j, _rot(_x(bend*lean), _z(twist*yaw), _y(side*cant)), w)

    def look(self, keys, w):
        # Relative to the trunk. The neck cushions the head as the pitch changes.
        for j, u, lag in [(4, .46, 0.), (5, .54, .72)]:
            pitch, yaw, cant = _through(self.f-lag, keys)
            self.replace(j, _rot(_z(yaw*u), _x(-pitch*u), _y(cant*u)), w)

    def breath(self, keys, w):
        # Leave the existing blink and the hard squint at entry in place.
        jaw, tilt, turn = _through(self.f, keys)
        self.replace(20, _x(jaw), w)
        for j, side in ((23, 1.), (24, -1.)):
            self.replace(j, _rot(_z(turn-.39*side), _x(-tilt)), w)

    def arm(self, s, keys, w):
        """Elevation, opening, humeral roll, elbow, pronation, flexion,
        deviation, shoulder lift and protraction. The hand trails the elbow.
        """
        j = 7 if s > 0 else 14
        u, v, h = self.axes[j:j+3]
        upper = _rest(u, v)
        elbow = _rot(_x(np.rad2deg(np.arccos(_unit(u)@_unit(v)))), upper)
        hand = _rest(h, _move(_inv(upper), [0., -1., 0.]))
        swing, out, roll, bend, spin, flex, tip, lift, shrug = _through(self.f, keys)
        bend, spin = _through(self.f-.62, keys)[3:5]
        flex, tip = _through(self.f-1.36, keys)[5:7]
        self.replace(j-1, _rot(_z(-s*shrug), _y(-s*lift)), w)
        self.replace(j, _rot(_x(-swing), _y(-s*out), _z(s*roll), upper), w)
        self.replace(j+1, _rot(_inv(upper), _x(-bend), _z(.38*s*spin), elbow), w)
        self.replace(j+2, _rot(_inv(elbow), _z(.62*s*spin), _x(-flex),
                               _y(s*tip), hand), w)

    def leg(self, s, keys, w):
        """Thigh lift, knee flexion, spread, tibial rotation and instep."""
        j = 10 if s > 0 else 17
        u, v = self.axes[j:j+2]
        thigh, shin = [_rest(a, [0., -1., 0.]) for a in [u, v]]
        up, bend, out, twist, point = _through(self.f, keys)
        self.replace(j, _rot(_z(s*out), _x(-up), _z(s*twist), thigh), w)
        self.replace(j+1, _rot(_inv(thigh), _x(bend), shin), w)
        self.replace(j+2, _rot(_inv(shin), _x(point)), w)


def _north(r):
    f = r.f
    def active(a, b, c, d=724.5):
        return _ease(f, a, b)*_ease(f, d, c)

    # The push, the tip over the crown, catching balance, then bracing at
    # the curve. The near and far shoulder do not lead at the same time.
    r.trunk([
        (666, -3, -3, -1),
        (672, 4.8, -5, 3),
        (678, -2.5, 4, 6),
        (684, -10, 9, -2),
        (692, -27, 2, -9),
        (697, -22, -7, -3),
        (704, -11, -6, 7),
        (709, -14, 6, 4),
        (714, -22, 10, -4),
        (717, -18, 7, -8),
        (721, 1, -2, -4),
        (724, 16, 2, 4),
    ], active(665., 672., 721.))
    r.look([
        (666, -6, 1, 1),
        (673, -21, 2, -4),
        (680, -17, -7, -2),
        (686, -26, -12, 5),
        (692, -32, -13, 6),
        (698, -10, 4, 4),
        (702, -7, 15, -2),
        (708, -23, -3, -4),
        (714, -33, -16, 3),
        (719, -28, -13, 5),
        (724, -20, 6, 0),
    ], active(665., 673., 721.))

    r.breath([
        (666, 2., -3, 1),
        (671, .8, -11, 2),
        (679, 3.7, -9, -3),
        (687, 6.1, -8, -4),
        (694, 5.5, -6, 3),
        (699, 10.4, -2, 2),
        (705, 8.1, -7, -4),
        (711, 4.5, -11, 1),
        (716, 9.3, -9, 5),
        (721, 4.1, -4, 2),
        (723, 2.7, -1, -1),
    ], active(665., 670., 722.))

    # The right hand leaves first and rises. On the steepest part of the
    # bed it comes down wide before the involuntary second reach.
    r.arm(-1, [
        (668, -28.98, 41.06, -30.43, 61.41, -64.13, 25.16, -4.13, 12.15, 9.03),
        (672, -13.96, 41.47, -38.45, 67.33, -57.76, 23.58, -2.73, 2.98, 5.04),
        (678, 3, 38, -22, 57, -50, -8, -6, 3, 5),
        (682, 52, 46, -32, 53, -41, -19, 2, 8, 12),
        (687, 109, 44, -18, 27, -22, -2, 11, 15, 7),
        (692, 133, 36, -8, 13, -15, 11, 4, 18, 6),
        (698, 98, 56, -9, 21, -32, 17, -8, 14, 7),
        (704, 41, 58, -15, 26, -57, -18, -2, 4, 12),
        (708, 64, 52, -20, 33, -44, -16, 8, 9, 11),
        (714, 131, 42, -17, 26, -20, 7, 11, 17, 6),
        (717, 138, 46, -6, 16, -29, 15, 4, 18, 4),
        (721, 103, 53, -12, 34, -44, 14, -9, 13, 5),
        (725, 74, 48, -15, 32, -39, -3, -2, 12, 11),
    ], active(665., 670., 720.))
    r.arm(1, [
        (669, -26.68, 42.64, -33.88, 59.46, -64.64, 23.28, -5.07, 10.21, 3.34),
        (672, -32.47, 37.68, -30.29, 68.22, -58.33, 25.29, -3.56, 8.42, 3.12),
        (675, -26.67, 40.28, -26.94, 68.25, -54.78, 20.38, -6.17, 10.35, 6.89),
        (680, 2, 32, -23, 61, -51, -6, -3, 7, 9),
        (684, 17, 40, -24, 56, -50, -17, 9, 10, 9),
        (688, 18, 54, -22, 31, -42, -22, 8, 8, 7),
        (692, 46, 58, -15, 18, -32, -8, 4, 11, 7),
        (697, 71, 57, -4, 21, -31, 12, -8, 15, 4),
        (703, 91, 37, -17, 24, -44, 14, -10, 17, 11),
        (708, 48, 32, -30, 36, -47, -16, 3, 9, 15),
        (713, 25, 50, -18, 22, -26, 0, 8, 6, 7),
        (718, 43, 58, -7, 12, -27, 13, 6, 11, 5),
        (722, 65, 38, -9, 29, -41, 12, -6, 14, 8),
        (725, 59, 39, -7, 31, -40, 8, -3, 12, 10),
    ], active(665., 670., 720.))

    # Raise alternate knees. Extend the right leg as the curve flattens
    # at the exit, keeping both heels clear of the brass.
    r.leg(-1, [
        (668, 92, 16, 0, 3, 11),
        (674, 96, 21, 2, 6, 4),
        (679, 84, 31, 4, 5, 1),
        (684, 76, 35, 6, 3, 10),
        (689, 66, 29, 4, 6, 21),
        (695, 50.7, 12, 1, 5, 16),
        (700, 49, 10, 0, 2, 5),
        (706, 64, 22, 5, 4, 1),
        (710, 62, 26, 6, 4, 6),
        (714, 61, 16, 4, 5, 13),
        (717, 72, 8, 0, 4, 4),
        (720, 94, 10, -1, 2, -3),
        (722, 109, 16, 1, 4, 0),
        (725, 97, 17, 2, 4, 1),
    ], active(665., 673., 721.))
    r.leg(1, [
        (668, 94, 17, 0, 3, 16),
        (675, 82, 10, 1, 4, 16),
        (681, 68.8, 13, 3, 5, 21),
        (687, 54.1, 9, 1, 3, 14),
        (691, 54.3, 18, -1, 2, 8),
        (697, 71, 36, 5, 1, 3),
        (701, 66, 31, 6, 3, 5),
        (706, 49.6, 10, 2, 5, 22),
        (711, 49.7, 10, 1, 4, 13),
        (715, 67, 24, 5, 4, 7),
        (718, 93, 39, 6, 2, 6),
        (721, 120, 44, 4, 3, 3),
        (723, 124, 38, 2, 4, 8),
        (725, 111, 33, 2, 4, 9),
    ], active(665., 673., 721.))


def _warm(r):
    f = r.f
    def active(b, c):
        return _ease(f, 1076., b)*_ease(f, 1134., c)

    # He waits on the near hand, lets his legs lead, then glances across
    # the water and folds in as the curve starts pushing back.
    r.trunk([
        (1076, -1, -4, -1),
        (1083, 6, 6, -4),
        (1089, 1, 2, -4),
        (1096, -9, -7, 5),
        (1104, -21, -14, 8),
        (1109, -24, -9, 4),
        (1116, -15, 2, -7),
        (1122, -8, -4, -4),
        (1126, -13, -12, 2),
        (1129, -10, -8, 4),
        (1133, 14, 4, 1),
    ], active(1083., 1129.))
    r.look([
        (1076, -2, 0, 1),
        (1084, -17, -4, 2),
        (1093, -21, 5, -3),
        (1102, -31, 7, -7),
        (1108, -29, -8, -1),
        (1113, -18, -13, 4),
        (1120, -24, -3, 2),
        (1126, -32, 7, -2),
        (1131, -18, 4, 0),
    ], active(1082., 1130.))
    r.breath([
        (1078, 2, -3, 2),
        (1089, 1, -8, 1),
        (1101, 4, -12, -3),
        (1109, 6, -4, -3),
        (1116, 9, -8, 4),
        (1120, 7.5, -8, 2),
        (1127, 3, -4, 4),
        (1131, 5, -2, 1),
    ], active(1084., 1130.))
    r.arm(-1, [
        (1079, -29.99, 36.97, -26.34, 70.66, -55.89, 19.08, -3.79, 12.84, 2.86),
        (1083, -31.53, 36.7, -34.63, 73.1, -55.89, 24.42, -1.73, 11.4, 2.11),
        (1086, -26.16, 33.5, -28.6, 74.61, -51.75, 24.35, -2.04, 14.7, 6.03),
        (1088, -19, 34.2, -20, 72, -49, 13, -2, 13, 7),
        (1091, 5, 29, -15, 67, -45, -15, 2, 8, 6),
        (1097, 29, 31, -21, 46, -51, -19, -6, 7, 5),
        (1104, 40, 58, -9, 22, -34, -7, 2, 8, 7),
        (1111, 53, 69, -17, 17, -49, 3, 8, 12, 4),
        (1116, 29, 58, -25, 26, -60, -19, -1, 6, 8),
        (1121, 35, 32, -24, 35, -44, -12, -8, 6, 13),
        (1127, 62, 39, -14, 33, -31, 7, 4, 9, 14),
        (1131, 74, 55, -11, 24, -27, -7, 8, 13, 9),
        (1134, 75, 64, -4, 18, -17, -10, 2, 13, 7),
    ], active(1081., 1130.))
    r.arm(1, [
        (1080, -33.3, 35.21, -27.59, 61.36, -62.09, 22.25, -2.95, 9.3, 13.72),
        (1084, -10.89, 36.14, -31.28, 68.38, -54.98, 16.45, -3.21, 5.22, 9.0),
        (1089, 9, 28, -26, 62, -48, -13, 2, 6, 9),
        (1093, 46, 35, -25, 49, -56, -16, 9, 10, 14),
        (1099, 75, 47, -11, 29, -37, 7, 8, 12, 9),
        (1106, 94, 59, -9, 19, -31, 14, -2, 15, 5),
        (1112, 125, 44, -16, 25, -34, 1, -8, 16, 6),
        (1118, 107, 38, -24, 38, -47, -13, 5, 13, 10),
        (1124, 74, 29, -10, 28, -51, -11, 9, 9, 14),
        (1128, 91, 28, -19, 32, -28, 11, -1, 14, 9),
        (1131, 79, 24, -11, 43, -21, 8, -4, 11, 14),
        (1134, 61, 37, -6, 41, -31, 13, 1, 11, 12),
    ], active(1081., 1130.))
    r.leg(-1, [
        (1078, 91, 21, 2, 4, 7),
        (1085, 83, 10, 1, 5, 11),
        (1091, 73, 14, 2, 7, 15),
        (1097, 54.8, 13, 2, 7, 9),
        (1102, 50.0, 15, 0, 5, 3),
        (1109, 61.5, 30, 4, 2, 5),
        (1115, 56.4, 21, 2, 4, 15),
        (1119, 49.3, 13, 0, 7, 17),
        (1123, 55.0, 19, 2, 5, 11),
        (1126, 72.6, 27, 4, 4, 2),
        (1129, 99, 33, 6, 3, 4),
        (1132, 123, 49, 3, 4, 2),
        (1134, 120, 55, 3, 4, 2),
    ], active(1083., 1131.))
    r.leg(1, [
        (1078, 93, 16, 1, 3, 15),
        (1086, 99, 30, 4, 1, 4),
        (1092, 82, 38, 7, 4, 5),
        (1097, 69, 34, 6, 4, 9),
        (1104, 60, 19, 3, 5, 16),
        (1110, 47.8, 10, 2, 5, 14),
        (1114, 47.9, 10, 2, 3, 8),
        (1120, 59, 23, 4, 3, 2),
        (1124, 60, 14, 3, 3, -1),
        (1127, 74, 10, 2, 5, 6),
        (1130, 97, 13, 1, 6, 12),
        (1132, 103, 14, 2, 4, 12),
        (1134, 97, 18, 3, 4, 9),
    ], active(1084., 1130.))


def _brass(r):
    f = r.f
    def active(b, c):
        return _ease(f, 1275., b)*_ease(f, 1332., c)

    # A look back up to the attendant, then both elbows open out from
    # the ribcage. The near hand swings ahead of the tucked knees.
    r.trunk([
        (1276, -1, -3, -1),
        (1282, 2, -9, 2),
        (1288, -4, -4, 5),
        (1294, -12, 5, 4),
        (1301, -23, 9, -5),
        (1305, -25, 5, -9),
        (1311, -20, -3, -2),
        (1317, -13, -8, 5),
        (1323, -18, 3, 7),
        (1327, -8, 7, 1),
        (1331, 14, 1, -2),
    ], active(1283., 1328.))
    r.look([
        (1276, 0, -3, 1),
        (1282, 2, -31, -5),
        (1287, -17, -9, -3),
        (1293, -26, -5, 0),
        (1303, -25, -14, 6),
        (1310, -28, -16, 2),
        (1317, -13, 8, -6),
        (1324, -29, -8, -5),
        (1329, -17, -3, 1),
    ], active(1282., 1328.))
    r.breath([
        (1277, 3, 1, -10),
        (1283, 6, -5, -3),
        (1291, 1, -11, 4),
        (1299, 4, -8, -3),
        (1306, 8, -4, 1),
        (1316, 9, -7, -1),
        (1323, 5, -6, -2),
        (1329, 2, 0, 3),
    ], active(1280., 1329.))
    r.arm(-1, [
        (1278, -33.89, 32.89, -25.55, 61.98, -58.37, 22.85, -3.25, 12.47, 10.42),
        (1282, -16.87, 33.14, -33.75, 62.36, -53.05, 15.45, -3.71, 6.32, 12.35),
        (1287, 7, 28, -20, 62, -46, -9, 2, 7, 11),
        (1293, 17, 39, -33, 73, -20, -13, 4, 9, 14),
        (1299, 35, 60, -26, 38, -15, -4, 9, 9, 8),
        (1304, 18, 74, -15, 19, -37, 5, 5, 8, 1),
        (1310, 1, 66, -9, 18, -42, 13, -5, 5, -1),
        (1316, 40, 75, 1, 13, -33, -10, -8, 8, 3),
        (1321, 55, 66, -8, 27, -35, -14, -3, 8, 8),
        (1325, 79, 54, -21, 31, -50, -6, 7, 10, 9),
        (1329, 110, 44, -14, 20, -34, -13, 1, 14, 7),
        (1332, 117, 46, -6, 16, -43, -8, 2, 12, 6),
    ], active(1280., 1329.))
    r.arm(1, [
        (1278, -29.66, 35.25, -28.45, 58.85, -55.04, 19.14, -4.82, 10.86, 3.81),
        (1282, -32.78, 38.76, -34.11, 65.12, -53.62, 23.34, -1.26, 7.25, 4.02),
        (1285, -28.36, 41.27, -31.68, 69.67, -52.8, 26.53, -1.97, 7.59, 3.78),
        (1290, -3, 32, -24, 62, -55, -6, 3, 8, 8),
        (1295, 27, 41, -22, 42, -46, -18, 8, 9, 11),
        (1300, 36, 54, -13, 22, -29, -9, 3, 11, 9),
        (1306, 17, 61, -14, 26, -46, 8, -7, 9, 7),
        (1313, 58, 50, -23, 31, -40, 11, -9, 12, 7),
        (1319, 101, 41, -18, 23, -25, -5, 2, 16, 5),
        (1324, 93, 51, -9, 15, -39, -19, 8, 14, 6),
        (1328, 87, 51, -12, 28, -47, -8, 2, 14, 8),
        (1332, 79, 44, -8, 24, -41, 8, 1, 13, 12),
    ], active(1280., 1329.))
    r.leg(-1, [
        (1277, 92, 17, 1, 4, 8),
        (1283, 96, 25, 4, 3, 10),
        (1290, 84, 33, 7, 3, 5),
        (1295, 72, 36, 6, 5, 3),
        (1301, 61, 24, 4, 7, 15),
        (1306, 48.0, 11, 2, 6, 21),
        (1312, 47.5, 9, 0, 3, 13),
        (1317, 58, 23, 3, 3, 2),
        (1321, 63, 25, 5, 2, 2),
        (1324, 66, 13, 2, 3, 5),
        (1327, 87, 9, 1, 3, 8),
        (1330, 102, 12, 2, 4, 5),
        (1332, 96, 12, 1, 5, 6),
    ], active(1283., 1329.))
    r.leg(1, [
        (1277, 91, 21, 1, 3, 13),
        (1283, 89, 19, 1, 5, 4),
        (1289, 76, 11, 1, 5, 13),
        (1295, 57.0, 16, 2, 6, 20),
        (1300, 51.1, 16, 2, 3, 9),
        (1306, 60, 25, 3, 3, 1),
        (1311, 65.0, 31, 5, 2, 7),
        (1316, 55, 18, 3, 4, 16),
        (1320, 48.5, 12, 1, 6, 18),
        (1324, 65.5, 20, 4, 3, 6),
        (1327, 95, 36, 6, 4, 3),
        (1330, 119, 44, 3, 5, 4),
        (1332, 116, 41, 3, 5, 6),
    ], active(1283., 1329.))


def pose(k, frames, local, sk):
    r = Rider(frames, local, sk)
    {79: _north, 83: _warm, 449: _brass}[k](r)
    return r.q


# Labels and inclusive boundaries of the unaltered performance.
_CAST = {
    79: ('Bather   79', 'Toboggan • hair and beads', 665., 724.5),
    83: ('Bather   83', 'Warm plunge • hair and beads', 1076., 1134.),
    449: ('Brass toboggan 3  ·  449', 'Sea bathing • 449', 1275., 1332.),
}
_BONES = ('Pelvis', 'Lumbar', 'Ribs', 'Chest', 'Neck', 'Head',
          *(x+y for y in ('.L', '.R')
            for x in ('Collar', 'Upper arm', 'Forearm', 'Hand', 'Thigh', 'Shin', 'Foot')),
          'Jaw', 'Lids upper', 'Lids lower', 'Eye.L', 'Eye.R')

# Additional grip relative to the existing hand pose, timed independently.
_GRIP = {
    83: (
        [(1087, 0.), (1094, .81), (1103, -.31), (1111, -.88),
         (1118, .93), (1123, .45), (1129, -.59), (1134, 0.)],
        [(1085, 0.), (1092, -.35), (1102, .45), (1110, -.66),
         (1115, .27), (1121, .62), (1128, -.89), (1134, 0.)],
    ),
    449: (
        [(1284, 0.), (1293, 1.12), (1303, .51), (1312, -.73),
         (1318, -.48), (1325, .73), (1329, -.63), (1332, 0.)],
        [(1286, 0.), (1293, .61), (1301, -.44), (1308, .37),
         (1315, -.52), (1321, -.87), (1327, .24), (1332, 0.)],
    ),
    79: (
        [(674, 0.), (679, .91), (686, -.71), (694, -.39), (702, .87),
         (708, .38), (715, -1.07), (719.5, -.49), (724, 0.)],
        [(676, 0.), (681, .63), (689, -.63), (696, -.07), (703, -.81),
         (710, .67), (715, .37), (720, -1.23), (724, 0.)],
    ),
}


def _grip(k, body, details):
    # Both pieces use the same deformation before armature evaluation. Use
    # their existing finger offsets, including those on beads on the hands.
    g = body.modifiers['Expression'].node_group
    assert g == details.modifiers['Expression'].node_group
    label = 'Palms '+str(k)
    assert all(label in ob.data.attributes for ob in (body, details))
    palm = next(n for n in g.nodes if n.bl_idname == 'GeometryNodeInputNamedAttribute'
                and n.inputs['Name'].default_value == label)
    target = next(link.to_node for link in g.links if link.from_node == palm)
    assert target.operation == 'SCALE'
    socket = target.inputs['Scale']
    previous = socket.links[0].from_socket

    def node(kind, x, y, name):
        n = g.nodes.new(kind)
        n.location = x, y
        n.label = name
        return n

    def control(sequence, x, y, title):
        q = node('ShaderNodeValue', x, y, title).outputs[0]
        path = q.path_from_id('default_value')
        for f, value in sequence:
            q.default_value = value
            q.keyframe_insert(data_path='default_value', frame=f, group=title)
        curve = g.animation_data.action.fcurves.find(path)
        for p in curve.keyframe_points:
            p.interpolation = 'BEZIER'
            p.handle_left_type = p.handle_right_type = 'AUTO_CLAMPED'
        curve.update()
        return q

    def math(operation, x, y, title, *items):
        n = node('ShaderNodeMath', x, y, title)
        n.operation = operation
        for i, value in enumerate(items):
            if isinstance(value, float):
                n.inputs[i].default_value = value
            else:
                g.links.new(value, n.inputs[i])
        return n.outputs[0]

    right, left = _GRIP[k]
    R = control(right, -2320, -1130, 'Right fingers')
    L = control(left, -2320, -955, 'Left fingers')
    p = node('GeometryNodeInputPosition', -2780, -730, 'Binding position')
    sep = node('ShaderNodeSeparateXYZ', -2570, -730, 'Across the hands')
    g.links.new(p.outputs[0], sep.inputs[0])
    side = math('GREATER_THAN', -2320, -650, 'Left side', sep.outputs['X'], 0.)
    delta = math('SUBTRACT', -2090, -1060, 'Independent fingers', L, R)
    local = math('MULTIPLY_ADD', -1840, -853, 'Pressure', side, delta, R)
    grip = math('ADD', -1170, -755, 'Hold and release', previous, local)
    g.links.new(grip, socket)
    g.animation_data.action.update_tag()
    g.update_tag()


def _rows(curve):
    x = np.empty((len(curve.keyframe_points), 2), dtype=np.float32)
    curve.keyframe_points.foreach_get('co', x.ravel())
    return x


def _timeline(curves, a, b):
    # Each nonconstant curve has linear quaternion samples. Keep the
    # fractional frame stamps and use at most 0.40 frame between samples.
    times = [a, b]
    for channel in curves:
        if channel:
            v = _rows(channel[0])[:, 0]
            times.extend(v[(v >= a-.02) & (v <= b+.02)])
    f = np.unique(np.asarray(times, float))
    f = np.r_[f[0], f[1:][np.diff(f) > .011]]
    f[-1] = max(f[-1], b)
    dense = [np.linspace(x, y, int(np.ceil((y-x)/.40)), endpoint=False)
             for x, y in pairwise(f)]
    return np.concatenate([*dense, f[-1:]]).astype(np.float32).astype(float)


def _replace(action, channel, path, frames, samples):
    import bpy
    linear = bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    for axis in range(4):
        c = channel[axis] if channel else action.fcurves.new(path, index=axis)
        old = _rows(c)
        inside = np.column_stack([frames, samples[:, axis]])
        rows = np.concatenate([old[old[:, 0] < frames[0]-.011], inside,
                               old[old[:, 0] > frames[-1]+.011]]).astype(np.float32)
        # A few untouched recovery keys are only .008 frame apart.
        assert np.all(np.diff(rows[:, 0]) > 0.)
        points = c.keyframe_points
        points.clear()
        points.add(len(rows))
        points.foreach_set('co', rows.ravel())
        points.foreach_set('interpolation', np.full(len(rows), linear, dtype=np.int32))
        c.update()
        assert len(c.keyframe_points) == len(rows)


def _performance(k, rig):
    action = rig.animation_data.action
    assert action.users == 1
    a, b = _CAST[k][-2:]
    channels = {}
    for c in action.fcurves:
        channels.setdefault(c.data_path, []).append(c)
    poses = [rig.pose.bones[name] for name in _BONES]
    paths = [pb.path_from_id('rotation_quaternion') for pb in poses]
    lookup = [sorted(channels.get(path, ()), key=lambda c: c.array_index) for path in paths]
    frames = _timeline(lookup, a, b)
    base = np.empty((len(frames), len(poses), 4))
    rest = np.empty((len(poses), 3, 3))
    sk = np.empty((len(poses), 2, 3))
    for j, (pb, curves) in enumerate(zip(poses, lookup)):
        assert pb.rotation_mode == 'QUATERNION'
        bone = pb.bone
        sk[j] = np.array([tuple(bone.head_local), tuple(bone.tail_local)])
        rest[j] = np.array(bone.matrix_local.to_3x3())
        if curves:
            assert len(curves) == 4 and all(not c.modifiers for c in curves)
            base[:, j] = np.array([[c.evaluate(float(f)) for c in curves] for f in frames])
        else:
            base[:, j] = tuple(pb.rotation_quaternion)

    # The anatomical axes and Blender's local bone axes are related by
    # quaternion conjugation, a rotation of just the vector part.
    local = base.copy()
    local[:, :, 1:] = np.einsum('fji,jki->fjk', base[:, :, 1:], rest)
    edited = pose(k, frames, local, sk)
    changed = []
    for j, (path, curves) in enumerate(zip(paths, lookup)):
        delta = edited[:, j]-local[:, j]
        if np.max(np.abs(delta)) < 1.e-6:
            continue
        assert j != 0 and np.max(np.abs(delta[[0, -1]])) < 1.e-8
        delta[:, 1:] = delta[:, 1:] @ rest[j]
        data = base[:, j] + delta
        assert np.isfinite(data).all()
        assert np.min(np.sum(data[:-1]*data[1:], axis=-1)) > .85, (k, _BONES[j])
        _replace(action, curves, path, frames, data)
        changed.append(_BONES[j])
    action.update_tag()
    rig.update_tag()
    return changed


def apply(sc, riders=(79, 83, 449)):
    """Author the requested riders once on the source scene."""
    result = {}
    for k in riders:
        owner, extra, _, _ = _CAST[k]
        body, details = sc.objects[owner], sc.objects[extra]
        rig = body.parent
        assert rig == details.parent
        for ob in (body, details):
            assert next(m for m in ob.modifiers if m.type == 'ARMATURE').object == rig
        result[k] = _performance(k, rig)
        _grip(k, body, details)
    return result
