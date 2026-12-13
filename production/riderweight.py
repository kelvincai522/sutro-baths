"""The north chute, rider 79.

The original take supplies the path down the brass and the entry pose.
The hips roll from the starting plate onto the curved bed. Each heel
follows a separate line on the sheet, and the two hands take turns
supporting the push. The short free flight ends just before the right
heel first reaches the pool. All timings are in frames at 24 fps.
"""

from pathlib import Path

import numpy as np

from slowpull import X, Y, Z, basis, inverse, matrix, move, quaternion, unit, xyz
from spec import SLIDES, bed
from swanfall import blend, mass, pose, rotation, skew_vector, step_rotation, write_curve
from toboggan import _BONES, _rot, _rows
from toboggan import _ease as ease
from toboggan import _through as key

BODY = "Bather   79"
DETAIL = "Toboggan • hair and beads"
FIRST = float(np.float32(654.152))
LAST = 725.625
RELAXED = float(np.float32(725.332))
LAUNCH = float(np.float32(1.0 + 24.0 * 30.048))
ROOT = Path(__file__).resolve().parent
# The chute points along -Y. Its plate has 62 straight facets and an
# 11 mm transverse rise from the centre to the two inner seams.
X0, Y0, H, _, L = SLIDES[1]
D, Z0 = np.asarray([bed(H, L, i / 62.0) for i in range(63)]).T
EDGE = -0.0545
HALF_WIDTH = 0.478 * 0.984
SLOPE = np.diff(Z0) / np.diff(D)


def timeline():
    # The exact lip stamp is an extra sample between two eighth frames.
    return np.sort(np.r_[FIRST, np.arange(654.25, LAST, 0.125), LAUNCH, LAST])


def weight(f, a, b, c, d):
    return ease(f, a, b) * ease(f, d, c)


def spine(f, old, local):
    # Pelvis pitch, axial rotation and cant, followed by the world
    # pitches of lumbar, ribs and chest. Absolute pitch keeps the back
    # close to the bed while still allowing the ribs to breathe.
    tilt, turn, cant, low, middle, high, twist, roll = key(
        f,
        [
            (654, 0, 0, 0, 7, 12, 14, -3, 1),
            (660, -7, -1, -0.8, -4, 1, 7, -5, -1),
            (666, -10, -2, -1.4, -6, -1, 8, -3, -4),
            (671, -8, 1, -0.8, 2, 7, 15, 1, 1),
            (675, -12, 3, 0.6, -3, 2, 10, 4, 3),
            (679, -19, 0.5, 1.4, -12, -5, 4, 7, 1),
            (685, -26, -2, 0.5, -23, -15, -7, 7, -3),
            (691, -35, -3, -1.1, -34, -30, -21, -3, -6),
            (696, -39, -1, -1.7, -37, -34, -25, -7, -3),
            (702, -34, 2, -0.4, -32, -26, -16, -4, 3),
            (708, -35, 3, 1.2, -34, -28, -19, 4, 4),
            (713, -39, 1, 0.7, -38, -34, -25, 8, 0),
            (715, -37, 0, 0.2, -35, -32, -26, 6, -3),
            (717, -31, -1, -0.3, -27, -25, -21, 4, -5),
            (719, -21, -2, -0.8, -15, -13, -10, 1, -6),
            (721, -9, -1, -0.6, -5, -3, 0, -3, -3),
            (723, -2, 0, -0.1, 2, 4, 9, -2, 1),
            (724, -1, 0, 0, 3, 6, 12, -1, 2),
            (726, 0, 0, 0, 1, 5, 10, 2, 2),
        ],
    )
    full = weight(f, FIRST, 662.0, 722.0, RELAXED)
    root = blend(old, quaternion(X(tilt) @ Y(cant) @ Z(turn)), full)
    q = local.copy()
    for j, a, b, c in [
        (1, low - tilt, 0.24, 0.4),
        (2, middle - low, 0.38, 0.35),
        (3, high - middle, 0.38, 0.25),
    ]:
        target = X(a) @ Z(b * twist) @ Y(c * roll)
        q[:, j] = blend(local[:, j], quaternion(target), full)
    # Looking ahead of the feet. As the spine relaxes, the neck flexes
    # to leave the rider looking down the chute.
    pitch, yaw, side = key(
        f,
        [
            (654, 28, 0, 1),
            (661, 15, -4, -1),
            (665, 11, -4, 0),
            (672, 25, 2, -3),
            (678, 22, -5, -2),
            (683, 17, -10, 3),
            (689, 12, -7, 4),
            (694, 6, -2, 2),
            (700, 3, 9, -1),
            (706, 10, 5, -3),
            (712, 11, -8, 0),
            (717, 13, -12, 3),
            (721, 24, -7, 4),
            (724, 37, 3, 0),
            (726, 35, 4, 0),
        ],
    )
    for j, a in [(4, 0.49), (5, 0.51)]:
        target = Z(a * yaw) @ X(a * (pitch - high)) @ Y(a * side)
        q[:, j] = blend(local[:, j], quaternion(target), full)
    return root, q


def path(f, p):
    # Replace the sudden speed change at frame 674 by one continuous
    # effort through the planted hands. Meet the existing line at the crest.
    d, dx = key(
        f,
        [
            (654, -0.382, -0.007),
            (660, -0.367, 0.011),
            (665, -0.346, 0.009),
            (669, -0.303, -0.002),
            (672, -0.266, -0.009),
            (675, -0.187, -0.005),
            (678, -0.069, 0.003),
            (681, 0.050, 0.010),
            (685, 0.216, 0.018),
            (690, 0.481, 0.013),
            (697, 1.05, -0.006),
            (704, 2.00, -0.015),
            (712, 3.51, 0.004),
            (718, 5.05, 0.015),
            (722, 6.46, 0.000),
            (725, 7.60, 0.012),
        ],
    )
    p = p.copy()
    p[:, 0] += (X0 + dx - p[:, 0]) * weight(f, FIRST, 660.0, 716.0, LAUNCH)
    p[:, 1] += (Y0 - d - p[:, 1]) * weight(f, FIRST, 661.0, 677.0, 683.0)
    return p


# The left knee draws up over the crown. The right heel takes the
# straight and the low part of the turn. Both legs clear the lip before
# the hips arrive. Distances in the last column are in millimetres.
LEFT = [
    # flexion, abduction, outward turn, plantar flexion, slight roll, heel separation mm
    (654, 48, 1, 3, 13, 0, 17),
    (660, 46, 3, 6, 23, 3, 12),
    (666, 43, 4, 9, 19, 5, 2),
    (672, 44, 6, 11, 9, 6, 2),
    (678, 51, 7, 13, 15, 4, 4),
    (683, 47, 6, 12, 19, 1, 2),
    (690, 25, 4, 10, 8, -2, 3),
    (694, 18, 4, 10, 5, -3, 10),
    (699, 35, 7, 14, 11, 0, 32),
    (705, 18, 3, 8, 16, 5, 3),
    (710, 10, 2, 5, 24, 6, 2),
    (714, 19, 4, 8, 15, 5, 2),
    (717, 31, 6, 12, 6, 0, 12),
    (719, 37, 7, 10, 1, -3, 65),
    (721, 42, 7, 8, -1, -1, 174),
    (722.2, 40, 6, 7, 2, 0, 202),
    (723, 37, 4, 6, 4, 0, 182),
    (724, 31, 3, 5, 8, 0, 144),
    (726, 22, 3, 4, 13, 0, -100),
]
RIGHT = [
    (654, 46, 2, 5, 12, -1, 45),
    (660, 48, 6, 9, 13, 2, 3),
    (666, 50, 7, 12, 8, 6, 3),
    (673, 53, 6, 9, 2, 1, 25),
    (678, 50, 5, 7, 11, -3, 36),
    (684, 39, 5, 10, 18, 0, 16),
    (689, 28, 4, 9, 19, 4, 3),
    (696, 11, 3, 7, 11, 5, 2),
    (701, 14, 3, 5, 3, 3, 3),
    (706, 26, 6, 9, 5, 0, 29),
    (710, 17, 6, 9, 13, -3, 21),
    (714, 8, 4, 6, 19, -1, 3),
    (717, 8, 3, 6, 11, 2, 2),
    (718, 13, 2, 6, 6, 2, 4),
    (719, 15, 2, 4, 2, 3, 22),
    (720, 17, 1, 3, -2, 1, 75),
    (721, 16, 1, 4, -1, 0, 134),
    (722, 17, 1, 5, 1, 0, 159),
    (723, 19, 2, 5, 2, 0, 119),
    (724, 19, 2, 4, 3, 0, 40),
    (726, 21, 2, 3, 8, 0, -180),
]


def plate(u):
    z = np.interp(u, D, Z0)
    j = np.clip(np.searchsorted(D, u, side="right") - 1, 0, len(D) - 2)
    tangent = np.where((u <= 0.0) | (u >= L), 0.0, SLOPE[j])
    return z, tangent


def camber(x):
    return 0.011 * np.clip(np.abs(x) / HALF_WIDTH, 0.0, 1.0)


def contact_points(V, F, W):
    mask = (V[:, 1] > 0.043) & (V[:, 2] > -0.166) & (V[:, 2] < 0.095) & (np.abs(V[:, 0]) < 0.195)
    # The contact patch lies entirely on the back of the jersey, where
    # the front-only folds and the expression offsets are zero.
    labels = np.array([0, 1, 10, 17])
    mask &= W[:, labels].sum(1) == W.sum(1)
    idx = np.flatnonzero(mask)
    edges = F[mask[F].all(1)]
    edges = np.concatenate([edges[:, [0, 1]], edges[:, [1, 2]], edges[:, [2, 0]]])
    edges = np.unique(np.sort(edges, axis=1), axis=0)
    return V[idx], W[idx][:, labels] / 255.0, np.searchsorted(idx, edges)


def average(f, v, width, keep_curve=False):
    # Round the corners of the sampled path. In the lower bend a
    # zero second moment retains the original curved trajectory.
    k = np.arange(-12, 13) / 8.0
    w = np.exp(-0.5 * (k / width) ** 2)
    if keep_curve:
        w *= 1.0 - k * k * ((w @ (k * k)) / (w @ (k * k * k * k)))
    return np.interp(f[:, None] + k, f, v) @ (w / w.sum())


def support_height(f, base, contact, clearance):
    # Smooth the normal correction and carry any remaining high point
    # of the metal into nearby samples. The sixth-power norm stays
    # above every individual height requirement.
    target = contact + clearance
    crown = weight(f, 673.0, 677.0, 681.0, 685.0)
    signal = target - base
    smoothed = base + average(f, signal, 0.41) * (1.0 - crown) + average(f, signal, 0.52) * crown
    short = np.maximum(0.0, contact + 0.00091 - smoothed)
    k = np.arange(-14, 15) / 8.0
    margin = np.interp(f[:, None] + k, f, short) * np.exp(-0.5 * (k / (0.38 + 0.24 * crown[:, None])) ** 2)
    return smoothed + np.sum(margin**6, axis=1) ** (1.0 / 6.0)


def seated(f, sk, p, root, q, support, base):
    # Skin the seat exactly as the preserve-volume armature does. The
    # selected vertices depend only on the two thighs, waist and pelvis.
    V, W, edges = support
    a, b = edges.T
    j = np.array([0, 1, 10, 17])
    R = matrix(root) @ matrix(q[:, 0])
    Q = R[:, None] @ matrix(q[:, j])
    Q[:, 0] = R
    rot = quaternion(Q)
    rot *= np.where((rot * rot[:, 0:1]).sum(2, keepdims=True) < 0, -1.0, 1.0)
    shift = move(R[:, None], sk[j, 0]) - move(Q, sk[j, 0])
    twin = _rot(np.concatenate([np.zeros_like(shift[:, :, :1]), shift], axis=-1), rot)
    avg = W @ rot
    dual = W @ twin
    v = np.concatenate([np.zeros_like(V[:, :1]), V], axis=-1)
    x = _rot(_rot(avg, v) + dual, avg * [1.0, -1.0, -1.0, -1.0])[..., 1:] / np.sum(
        avg * avg, axis=-1, keepdims=True
    )

    d = Y0 - p[:, 1, None] - x[..., 1]
    side = p[:, 0, None] - X0 + x[..., 0]
    bottom = np.where(
        d <= EDGE, H + 0.021, np.where(d < 0.0, H - 0.0025, np.interp(d, D, Z0) + camber(side))
    )
    need = np.max(bottom - x[..., 2], axis=1)

    # Include points on cloth edges that straddle either step. A face can
    # touch the corner of the raised deck even when its vertices clear it.
    mask = (f > 670.0) & (f < 686.0)
    for edge in (EDGE, 0.0):
        da = d[mask][:, a] - edge
        db = d[mask][:, b] - edge
        across = da * db <= 0.0
        r = np.divide(da, da - db, where=across & (da != db), out=np.zeros_like(da))
        low = x[mask][:, a, 2] * (1.0 - r) + x[mask][:, b, 2] * r
        if edge == EDGE:
            low -= 0.021
        else:
            low -= camber(side[mask][:, a] * (1.0 - r) + side[mask][:, b] * r)
        need[mask] = np.maximum(need[mask], H - np.min(np.where(across, low, 10.0), axis=1))

    # Allow a thin film of water to remain under the shorts even at the
    # peak load in the toe of the chute.
    _, slope = plate(Y0 - p[:, 1])
    clearance = np.interp(
        f,
        [654, 667, 675, 681, 692, 704, 713, 718, 721, 724],
        [0.003, 0.0018, 0.0012, 0.0018, 0.002, 0.0015, 0.0018, 0.0011, 0.001, 0.0015],
    )
    return support_height(f, base, need, clearance * np.hypot(1.0, slope))


def leg(f, sk, root, v, w, s):
    j = 10 if s > 0 else 17
    bend, out, turn, foot, roll, clear = key(f, LEFT if s > 0 else RIGHT)
    U = Y(-s * out) @ Z(s * turn)
    S = U @ X(bend)
    F = S @ X(foot) @ Y(s * roll)
    M = np.asarray([inverse(basis(a, [0.0, -1.0, 0.0])) for a in sk[j : j + 2, 1] - sk[j : j + 2, 0]])
    U = U @ M[0]
    S = S @ M[1]
    # In the neutral bending plane, find the centres of both links.
    knee = move(U, sk[j + 1, 0] - sk[j, 0])
    ankle = knee + move(S, sk[j + 2, 0] - sk[j + 1, 0])
    # The lower heel is bound mostly to the foot. Include the small
    # secondary binding to the shin in its roll over the lower turn.
    take = (v[:, 0] * s > 0.0) & (v[:, 1] > 0.0) & (v[:, 2] < -0.845) & (w[:, j + 2] > 90)
    heel = v[take] - sk[j + 2, 0]
    alpha = w[take, j + 2] / 255.0
    q0 = quaternion(S)[:, None]
    q1 = quaternion(F)[:, None]
    q1 *= np.where((q1 * q0).sum(2, keepdims=True) < 0.0, -1.0, 1.0)
    R = matrix(q0 + (q1 - q0) * alpha[None, :, None])
    x = move(R, heel) + ankle[:, None]
    above = clear * 0.001

    def fit(p, q, base):
        # Rotate the full two-link chain about the hip until the nearest
        # deformed heel vertex has its assigned normal clearance.
        hip = p + move(root, sk[j, 0])
        _, t = plate(Y0 - hip[:, 1] + 0.4)
        a = np.deg2rad(90.0 + 0.5 * bend) + np.arctan(t)
        for _ in range(5):
            ca = np.cos(a)[:, None]
            sa = np.sin(a)[:, None]
            y = x[..., 1] * ca + x[..., 2] * sa
            z = x[..., 2] * ca - x[..., 1] * sa
            u = Y0 - hip[:, 1, None] - y
            h, hp = plate(u)
            # The end tangent continues virtually after the heel leaves
            # the bed, so the same angle solve can lift it clear.
            h += camber(hip[:, 0, None] - X0 + x[..., 0]) * ease(u, L + 0.68, L)
            gap = (hip[:, 2, None] + z - h) / np.hypot(1.0, hp)
            ij = np.arange(len(f)), np.argmin(gap, axis=1)
            derivative = (-y[ij] + hp[ij] * z[ij]) / np.hypot(1.0, hp[ij])
            a += np.clip((above - gap[ij]) / np.maximum(0.42, derivative), -0.45, 0.45)
        G = X(-np.rad2deg(a))
        W = weight(f, FIRST, 661.0, 721.5, 724.5)
        for k, target in enumerate((inverse(root) @ G @ U, inverse(U) @ S, inverse(S) @ F)):
            q[:, j + k] = blend(base[:, j + k], quaternion(target), W)

    return fit


# Elbow and wrist. The two arms take different impulses, the right
# clearing the rim first and the left settling lower in the straight.
NEAR = [
    # swing, open, humeral twist, bend, pronation, deviation, extension, lift, reach
    (654, -21, 45, -33, 53, -57, 15, -9, 4, 3),
    (660, -10, 38, -18, 54, -49, 11, -18, -3, 2),
    (664, -10, 35, -16, 53, -46, 4, -28, -7, 3),
    (669, -20, 31, -9, 62, -48, 5, -46, -9, 2),
    (673, -27, 26, -5, 50, -52, 12, -59, -8, 2),
    (676, -29, 22, -14, 57, -46, 7, -43, 1, 3),
    (680, -16, 32, -23, 55, -36, 4, -15, 3, 5),
    (685, 13, 41, -25, 48, -39, 3, -1, 6, 7),
    (691, 32, 37, -19, 44, -28, 4, -11, 8, 9),
    (697, 5, 31, -17, 43, -21, 8, -14, 3, 6),
    (704, -14.8, 21, -13, 32, -19, 5, -9, 1, 3),
    (708, 9, 34, -11, 41, -24, 7, -3, 4, 5),
    (711, 33, 49, -10, 47, -35, 8, -6, 7, 9),
    (714, 70, 57, -12, 50, -27, -1, -13, 11, 9),
    (717, 105, 51, -16, 41, -14, -6, -5, 14, 6),
    (719, 111, 52, -12, 32, -21, 1, 3, 15, 7),
    (721, 103, 51, -10, 34, -39, 6, 4, 14, 8),
    (723, 91, 49, -9, 33, -44, -1, -2, 13, 7),
    (726, 74, 52, -4, 29, -43, -2, 2, 12, 8),
]
FAR = [
    (654, -19, 45, -31, 51, -55, 13, -8, 3, 3),
    (660, -12, 31, -14, 49, -45, 7, -23, -3, 2),
    (664, -11, 27, -9, 47, -48, 11, -43, -9, 2),
    (671, -24, 34, -9, 61, -51, 9, -54, -9, 2),
    (676, -38, 35, -8, 64, -53, 5, -61, -8, 3),
    (679, -38, 37, -13, 65, -51, 7, -50, 0, 3),
    (683, -24, 33, -24, 60, -43, 8, -27, 4, 4),
    (688, -10, 27, -25, 43, -47, -1, -6, 3, 5),
    (691, -12, 29, -21, 36, -43, 3, -9, 4, 5),
    (694, -15.7, 33, -18, 31, -44, 4, -7, 4, 6),
    (697, -2, 39, -15, 34, -50, 6, -2, 6, 8),
    (701, 29, 43, -17, 39, -60, 5, -10, 8, 10),
    (707, 12, 32, -17, 42, -45, 1, -3, 5, 7),
    (712, -10, 24, -15, 39, -32, 2, -5, 3, 4),
    (716, 4, 25, -12, 34, -28, 4, -12, 5, 7),
    (720, 43, 39, -6, 31, -37, 7, -7, 10, 10),
    (723, 68, 37, -8, 32, -39, 10, 1, 13, 11),
    (726, 55, 39, -3, 26, -35, 9, -1, 12, 12),
]


def arms(f, sk, p, root, q, old):
    Q = matrix(root) @ matrix(q[:, 0])
    chest = p.copy()
    for j in range(1, 4):
        chest += move(Q, sk[j, 0] - sk[j - 1, 0])
        Q = Q @ matrix(q[:, j])
    C = Q
    for s, j, keys, release in ((-1, 14, NEAR, 673.6), (1, 7, FAR, 676.35)):
        swing, out, roll, bend, spin, tip, ext, lift, reach = key(f, keys)
        # The elbow follows the shoulder, with the hand a little later.
        delay = ease(f, release + 1.0, release + 5.0) * ease(f, 724.0, 720.0)
        bend, spin = key(f - 0.47 * delay, keys)[3:5]
        tip, ext = key(f - 0.93 * delay, keys)[5:7]
        u, v, h = sk[j : j + 3, 1] - sk[j : j + 3, 0]
        upper = inverse(basis(u, v))
        lower = X(np.rad2deg(np.arccos(unit(u) @ unit(v)))) @ upper
        hand = inverse(basis(h, -upper[1]))
        collar = Z(-s * reach) @ Y(-s * lift)
        collar_axes = C @ collar
        shoulder = chest + move(C, sk[j - 1, 0] - sk[3, 0]) + move(collar_axes, sk[j, 0] - sk[j - 1, 0])
        A = X(-swing) @ Y(-s * out) @ Z(s * roll)
        B = A @ X(-bend)
        P = B @ Z(s * spin) @ X(-tip) @ Y(s * ext)

        # Share pronation between the forearm and the hand.
        def links(U, V, W, axial, upper=upper, lower=lower, hand=hand):
            fore = V @ Z(0.38 * axial) @ lower
            return (U @ upper, inverse(U @ upper) @ fore, inverse(fore) @ W @ hand)

        free = links(A, B, P, s * spin)
        # Fingertips stay on the top plate through the push and roll off
        # one hand at a time. The elbow points back and slightly outward.
        approach = ease(f, 664.0, 657.0)
        height = 0.1388 if s > 0 else 0.1375
        rise = 0.126 * approach + 0.008 * ease(f, release - 0.5, release + 2.6)
        goal = xyz(X0 + s * (0.314 + 0.109 * approach), Y0 + 0.249 + 0.047 * approach, H + height + rise)
        ray = goal - shoulder
        line = unit(ray)
        pole = xyz(s * 0.48, 1.0, 0.0)
        tangent = unit(pole - line * (line * pole).sum(1, keepdims=True))
        a, b = np.linalg.norm(u), np.linalg.norm(v)
        r = np.minimum(a + b - 0.0003, np.linalg.norm(ray, axis=1))
        c = (r * r + a * a - b * b) / (2.0 * r)
        humerus = line * c[:, None] + tangent * np.sqrt(np.maximum(a * a - c * c, 0.0))[:, None]
        forearm = line * r[:, None] - humerus
        M = basis(humerus, forearm)
        N = basis(forearm, -humerus)
        palm = Z(s * 6.0) @ X(-73.0) @ Z(-s * 80.0)
        rel = inverse(N) @ palm
        pronation = np.rad2deg(np.arctan2(-rel[:, 0, 1], rel[:, 1, 1]))
        press = links(
            inverse(collar_axes) @ M, inverse(collar_axes) @ N, inverse(collar_axes) @ palm, pronation
        )
        w = weight(f, FIRST, 662.0, 722.0, RELAXED)
        t = weight(f, FIRST, 657.75, release, release + 5.0)
        q[:, j - 1] = blend(old[:, j - 1], quaternion(collar), w)
        for k, (a, b) in enumerate(zip(free, press)):
            q[:, j + k] = blend(old[:, j + k], blend(quaternion(a), quaternion(b), t), w)


def flight(f, sk, p, root, q, info=None):
    # Solve a constant angular momentum for the measured limb motion.
    # The centre of mass follows the ballistic arc, so opening the legs
    # and bringing the shoulders forward moves the hips in response.
    i, j = np.searchsorted(f, [LAUNCH, LAST])
    assert abs(f[i] - LAUNCH) < 1.0e-4 and abs(f[j] - LAST) < 1.0e-4
    sel = slice(i, j + 1)
    G = matrix(root[sel])
    points, axes = pose(sk, q[sel])
    c, cloud, m = mass(sk, points, axes)
    x = p[sel] + move(G, c)
    R, angular = rotation(f[sel], cloud, m, G[0], G[-1])
    dt = (f[sel] - f[i]) / 24.0
    g = np.array([0.0, 0.0, -9.81])
    velocity = (x[-1] - x[0]) / dt[-1] - 0.5 * dt[-1] * g
    center = x[0] + dt[:, None] * (velocity + 0.5 * dt[:, None] * g)
    new = center - move(R, c)

    # Lead smoothly into the free rotation during the last loaded frame.
    # The pre-correction is zero at the takeoff mark.
    def starting(a):
        t, u = dt[1:3]
        return ((a[1] - a[0]) * (u / t) - (a[2] - a[0]) * (t / u)) / ((u - t) * 24.0)

    def rotate(axes):
        return -0.5 * skew_vector(axes @ inverse(G[0]))

    interval = f[i] - f[i - 1]
    vp = starting(new) - (p[i] - p[i - 1]) / interval
    vr = starting(rotate(R)) + rotate(matrix(root[i - 1])) / interval
    z = f[:i] - f[i]
    amt = z * ease(z, -1.45, 0.0)
    pos = p.copy()
    ori = root.copy()
    pos[:i] += amt[:, None] * vp
    changed = step_rotation(amt[:, None] * vr) @ matrix(root[:i])
    ori[:i] = blend(root[:i], quaternion(changed), (amt != 0.0).astype(float))
    pos[i + 1 : j] = new[1:-1]
    ori[i + 1 : j] = blend(root[i + 1 : j], quaternion(R[1:-1]), np.ones(j - i - 1))
    if info is not None:
        info.update(velocity=velocity.tolist(), momentum_per_kg=angular.tolist())
    return pos, ori, q


def solve(f, sk, p, r, local, info=None):
    """Fit all poses on timeline(), using quaternions in the bather's axes."""
    with np.load(ROOT / "geometry/people/bm09.npz") as src:
        assert np.max(abs(src["sk"] - sk)) < 1.0e-4
        V = src["v"].astype(float)
        W = src["w"]
        F = src["f"]
    root, q = spine(f, r, local)
    body = matrix(root) @ matrix(q[:, 0])
    out = path(f, p)
    smooth = weight(f, 655.0, 661.0, 720.9, LAUNCH)
    out[:, 1] += (average(f, out[:, 1], 0.36, True) - out[:, 1]) * smooth
    base = p[:, 2] + (average(f, p[:, 2], 0.36, True) - p[:, 2]) * smooth
    support = contact_points(V, F, W)
    legs = [leg(f, sk, body, V, W, s) for s in (1, -1)]
    w = weight(f, FIRST, 660.0, 722.25, 724.96)
    # Alternating the heel and shorts constraints resolves their shared
    # thigh rotation. Finish on the heels for an accurate contact patch.
    for j in range(4):
        for fit in legs:
            fit(out, q, local)
        if j < 3:
            need = seated(f, sk, out, root, q, support, base)
            out[:, 2] = p[:, 2] + w * (need - p[:, 2])
    arms(f, sk, out, root, q, local)
    return flight(f, sk, out, root, q, info)


def apply(sc):
    """Update only the original armature channels shared by both parts of rider 79."""
    body = sc.objects[BODY]
    detail = sc.objects[DETAIL]
    rig = body.parent
    assert detail.parent == rig and rig.rotation_mode == "QUATERNION"
    action = rig.animation_data.action
    assert action.users == 1
    f = timeline()
    groups = {}
    for c in action.fcurves:
        groups.setdefault(c.data_path, []).append(c)

    def read(path, prop):
        if path not in groups:
            return np.broadcast_to(np.asarray(prop), (len(f), len(prop))).copy()
        channels = sorted(groups[path], key=lambda c: c.array_index)
        assert len(channels) == len(prop) and all(not c.modifiers for c in channels)
        return np.stack([np.interp(f, *_rows(c).T) for c in channels], axis=1)

    def write(path, old, value):
        if np.max(abs(value - old)) < 1.0e-7:
            return 0
        assert np.max(abs(value[[0, -1]] - old[[0, -1]])) < 1.0e-8
        if value.shape[1] == 4:
            assert np.min(np.sum(value[1:] * value[:-1], axis=1)) > 0.90, path
        for c in groups[path]:
            write_curve(c, f, value[:, c.array_index])
        return len(groups[path])

    p = read("location", rig.location)
    r = read("rotation_quaternion", rig.rotation_quaternion)
    bones = [rig.pose.bones[name] for name in _BONES]
    paths = [pb.path_from_id("rotation_quaternion") for pb in bones]
    sk = np.array([[tuple(pb.bone.head_local), tuple(pb.bone.tail_local)] for pb in bones])
    rest = np.stack([np.array(pb.bone.matrix_local.to_3x3()) for pb in bones])
    raw = np.stack([read(path, pb.rotation_quaternion) for path, pb in zip(paths, bones)], axis=1)
    # Convert from Blender bone axes by conjugating the quaternions.
    # Convert just the change back so untouched keys remain bit exact.
    local = raw.copy()
    local[:, :, 1:] = np.einsum("tjk,jik->tji", raw[:, :, 1:], rest)
    info = {"actor": 79, "frames": (FIRST, LAST), "samples": len(f), "exit": LAUNCH}
    new, root, q = solve(f, sk, p, r, local, info)
    changed = write("location", p, new) + write("rotation_quaternion", r, root)
    for j, path in enumerate(paths):
        diff = q[:, j] - local[:, j]
        diff[:, 1:] = diff[:, 1:] @ rest[j]
        changed += write(path, raw[:, j], raw[:, j] + diff)
    action.update_tag()
    rig.update_tag()
    info["channels"] = changed
    return info
