"""Three bathers at the south end in the opening of the tour.

The first turns up toward the jumping bather, then ducks as he lands.
Across the water a second man checks over his shoulder at his companion.
Their sculling strokes, gaze and kick have separate timings. All lengths
in metres except the marked tables, rotation in degrees, frames at 24 fps.
Apply once to WEIR before sampling the surface. Playback uses native keys.
"""
import numpy as np

from slowpull import X, Y, Z, basis, inverse, matrix, move, quaternion, unit, xyz
from toboggan import _BONES, _rows, _through

ACTORS = {288: 'overarm  ·  288', 293: 'Treading water  ·  293', 294: 'Treading water  ·  294'}
ORIGIN = {288: (35.66, 15.84), 293: (37.729, 17.987), 294: (38.946, 16.779)}
WINDOW = {288: (71., 105.), 293: (84., 117.), 294: (72., 106.)}


def ease(t, a, b):
    u = np.clip((t-a)/(b-a), 0., 1.)
    return u**3*(10.-15.*u+6.*u**2)


def path(t, rows, width=1.):
    # Round the corners of the separate beats. The softening is in
    # frame units and is independent of the sampling rate.
    return (_through(t, rows)*6. + 4.*(_through(t-width, rows)+_through(t+width, rows))
            + _through(t-2.*width, rows)+_through(t+2.*width, rows))/16.


def share(rotation, fraction):
    q = quaternion(rotation)
    q *= np.where(q[:, :1] < 0., -1., 1.)
    h = np.arccos(q[:, :1].clip(-1., 1.))
    scale = fraction*np.sinc(h*fraction/np.pi)/np.sinc(h/np.pi)
    return matrix(np.column_stack([np.cos(h*fraction), q[:, 1:]*scale]))


def join(before, new, factor):
    norm = np.linalg.norm(before, axis=1, keepdims=True)
    target = quaternion(new)
    sign = np.where((before*target).sum(1, keepdims=True) < 0., -1., 1.)
    w = factor[:, None]
    result = unit(before/norm*(1.-w)+target*sign*w)*norm
    return np.where(w > 0., result, before)


# Hip track relative to the original mark in world centimetres. The
# second triple is the rib cage. Positive pitch leans into the stroke.
# frame, x, y, hip bearing / pitch / bank, chest bearing / pitch / bank
TRUNK = {
    288: [
        (-9,   9, -3,  -83, 19,  9,  -76,  10,   8),
        ( 2,   4,  1,  -87, 23,  2,  -87,  15,  -4),
        ( 11,  -2,   4,  -89, 21, -8,  -97, 14,-14),
        ( 21,  -7,   6,  -96, 13, -5, -111, -2, -6),
        ( 31,  -7,   8, -102,  3,  5, -120, -9, 10),
        (39,  -3,  7, -108, 11,  9, -119,   1,  13),
        (46,   2,  4, -108, 19,  4, -110,  10,   5),
        ( 53,   8,   1, -103, 15, -6,  -92,  0,-16),
        (61,  13, -3,  -98, 13, -8,  -93,   4, -10),
        (73,  12, -6, -101, 25,  2, -104,  18,   6),
        (83,   5, -4,  -98, 19,  6, -101,   9,  10),
        (95,  -1,  2,  -92, 12, -3,  -90,   4,  -7),
        (109, -5,  4,  -94, 14, -2,  -95,   6,  -4),
    ],
    293: [
        (-8,   3, -13, 145, 22,  -5, 151, 15,  -8),
        ( 4,  -2,  -9, 148, 13,   6, 159,  4,  12),
        ( 14,  -5,  -7,  155, 19,  9,  164, 13, 15),
        ( 25,  -6,  -2,  159, 34,  1,  158, 31,  2),
        ( 34,  -4,   4,  157, 39, -7,  151, 31,-11),
        ( 44,   1,   9,  148, 26, -8,  131, 13, -9),
        ( 54,   7,  11,  136, 10,  1,  110, -1,  6),
        ( 63,  11,   7,  130, 12, 10,  108,  4, 15),
        ( 75,  10,   2,  133, 23,  6,  119, 14,  7),
        (86,   7,  -5, 144, 24,  -6, 148, 14, -12),
        (97,   1,  -8, 154, 16,  -3, 160,  5,  -4),
        (110, -5,  -4, 159, 17,   7, 157, 12,   9),
        (119, -4,  -2, 156, 13,   2, 156,  5,   3),
    ],
    294: [
        ( -8,  11,  -4, -164,  4,  8, -169, -9, 12),
        (  3,   8,  -2, -162, -9, -6, -158,-22,-13),
        ( 12,   5,  -1, -157,-13,-11, -147,-24,-17),
        ( 23,   3,  -1, -153,  3, -8, -143, -7,-12),
        ( 32,  -1,   4, -148, 16,  3, -145, 10,  4),
        ( 42,  -6,   6, -148, 18,  7, -137,  9, 15),
        (52, -11,  7, -142, 15,  3, -125,  4,   5),
        (60, -13,  7, -138, 22, -6, -128, 17, -11),
        (71, -10,  5, -145, 25, -6, -140, 16,  -9),
        (83,  -6,  1, -155, 16,  8, -155,  6,  11),
        (94,  -1, -3, -162, 10,  4, -166,  1,   4),
        (109,  2, -6, -161, 14, -5, -159,  7,  -8),
    ],
}

# Frame, face bearing, chin lift, ear tilt, lip height (cm), eye turn and
# elevation. The eyes pick up the board before the shoulders come round.
HEAD = {
    288: [
        (-9,  -83,   2,  3,  8,   0, -2),
        ( 1,  -91,   4, -3,  6,  -6,  3),
        ( 6, -101,   8, -5,  7, -18, 16),
        (12, -126,  18, -6, 11, -13, 17),
        (18, -139,  24, -3, 14,  -7, 12),
        ( 24,-143, 28,  3, 13, -4, 13),
        ( 31,-137, 31,  6, 10, -5, 13),
        ( 37,-130, 28,  5, 12, -4, 14),
        ( 41,-124, 23,  2, 14, -3, 14),
        ( 45,-116, 16, -3, 13,  1,  5),
        ( 49,-102,  5, -8,  9, -4, -8),
        (54,  -81,  -5,-10,  4, -11,  2),
        (58,  -84,  -2, -6,  5, -14,  4),
        (65,  -99,   2,  1, 11,  -3, -3),
        (74, -102,  -4,  6,  8,  -1,  2),
        (84,  -98,   4,  5,  5,   4,  0),
        (97,  -91,   2, -3, 10,  -1, -4),
        (108, -92,   0, -2,  7,  -2, -1),
    ],
    293: [
        (-8, 145,  1, -6,  5,  7,  0),
        (  3, 159,  2,  4, 11,  1, -1),
        ( 11, 160,  3,  8, 12, -8, -4),
        ( 16, 158, -4,  6,  9, -9,  3),
        ( 23, 157,  1,  1,  6, -5, -1),
        ( 31, 160,  2, -6,  4,  0, -1),
        ( 36, 155, -2, -8,  6,-18, -5),
        ( 43, 116, -3, -7, 10,-23,  3),
        ( 51,  72,  2, -1, 13,-23, -4),
        ( 56,  58,  3,  4, 12,-20, -4),
        ( 62,  54,  0,  8,  7,-17, -2),
        ( 69,  60,  4,  6,  5,-16, -4),
        ( 76,  83,  0,  2,  8, 12,  0),
        (86, 137, -1, -7, 11, 17,  1),
        (94, 161,  1, -4,  9,  2, -2),
        (105,164, -2,  5,  5, -2,  0),
        (118,156,  1,  2,  8,  3, -1),
    ],
    294: [
        (-9,-164,  2,  3, 10, 8, -4),
        (  1,-151,  6, -7,  7, 13, -4),
        (  9,-141,  8, -9,  5,  8, -7),
        (16,-136,  2, -8,  7, 1, -3),
        (22,-135, -3, -4, 10, 1,  4),
        ( 28,-136,  3,  2, 12, -5, -4),
        ( 34,-140,  1,  5,  9, -8, -2),
        ( 39,-134,  3,  6,  7, 17, 10),
        ( 46,-106,  6,  4,  6, 17,  3),
        ( 53, -93,  1, -1, 12, 10, -2),
        ( 62, -98, -1, -8, 11, 14,  0),
        (71,-114,  1, -6,  5,-8, -2),
        (83,-149,  5,  7, 10,-9, -4),
        (95,-163,  3,  3,  8, 2, -1),
        (110,-153, 1, -4,  5, 2, -2),
    ],
}


# A breath, a quiet reply over the shoulder, and the recoil from
# the jump. Jaw angles in degrees at the hinge behind the cheeks.
BREATH = {
    288: [(0, .7), (9, 1.1), (16, 2.6), (26, 1.6), (34, .8), (42, 2.6),
          (46, 1.3), (50, .2), (54, .3), (59, 3.1), (63, 1.7), (70, .6), (85, 1.1)],
    293: [(0, 1.), (6, 2.7), (11, 1.2), (14, 2.1), (18, .3), (27, .6),
          (38, .25), (49, 1.3), (53, .8), (57, 3.5), (61, .9), (65, 2.3),
          (69, 1.5), (73, .45), (81, 1.1), (94, .7)],
    294: [(0, 1.1), (11, .45), (18, 1.9), (23, .8), (28, 2.8), (34, 1.2),
          (44, .7), (54, 2.3), (59, 1.1), (66, .3), (79, 1.3)],
}


def body_line(n, f, sk, q):
    x, y, hip, fore, side, turn, lean, roll = path(f, TRUNK[n], 1.34)
    yaw, lift, tilt, height, eye, up = path(f, HEAD[n], 1.06)
    hips = Z(hip) @ X(fore) @ Y(side)
    chest = Z(turn) @ X(lean) @ Y(roll)
    head = Z(yaw) @ X(-lift) @ Y(tilt)
    waist = inverse(hips) @ chest
    neck = inverse(chest) @ head
    a = matrix(q)
    for j, share_amount in ((1, .38), (2, .35), (3, .27)):
        a[:, j] = share(waist, share_amount)
    a[:, 4] = share(neck, .46)
    a[:, 5] = share(neck, .54)
    a[:, 20] = X(path(f, BREATH[n], .76)[0])
    if n == 288:
        # Look into the roof light. Squint as the splash comes up.
        lid = path(f, [(-3, .26), (9, .15), (23, .28), (33, .34), (43, .20),
                       (46, .31), (49, 1.), (51, 1.), (55, .56), (60, .29),
                       (68, .22), (81, .26)], .58)[0]
        a[:, 21] = X(24.7*lid)
        a[:, 22] = X(-8.9*lid)
    a[:, 23] = a[:, 24] = Z(eye) @ X(-up)
    base = sk[:, 0]
    pt = xyz(0.*f, 0., 0.)
    m = hips
    for j in range(1, 6):
        pt += move(m, base[j]-base[j-1])
        m = m @ a[:, j]
    lips = pt + move(head, np.array([0., -.124, .013])*(base[5, 2]/.632))
    xx, yy = ORIGIN[n]
    loc = xyz(xx+.01*x, yy+.01*y, .01*height-lips[:, 2])
    joint = pt - move(chest @ a[:, 4], base[5]-base[4])
    return loc, hips, chest, turn, loc+joint, a


# The bind hands are mirror images except for the pose of the thumb.
# Axes along the long finger, toward the little finger, and into the palm.
PALM = {
    1: np.array([[.32509309, .34302907, -.88127495],
                 [-.64566830, .76139783, .05818762],
                 [-.69096088, -.55009491, -.46900817]]),
    -1: np.array([[-.32509309, -.33948101, .88264780],
                  [-.64566830, .76162575, .05512411],
                  [-.69096088, -.55197723, -.46679139]]),
}

# Frame, wrist outside and forward from shoulder (cm on a 50 cm arm),
# wrist elevation relative to water (cm), elbow drop, rotation of the
# palm's leading edge, finger pitch, outward deviation, closing of fingers.
WRIST = {
    (288, 1): [
        (-8, 34, 19,-12, 25, 21,-22, -8,.73),
        (  1,  23, 34, -4, 30,-16,-10,  8,0.48),
        (  8,   3, 38,-10, 48,-34,-16, 10,0.69),
        ( 14,  -6, 30,-18, 58,-17,-30,  4,0.91),
        ( 20,   5, 23,-22, 53, 18,-25,-11,0.80),
        ( 29,  36, 25,-12, 34, 28, -5,-12,0.62),
        ( 35,  44, 17, -3, 22,  9,  1, -3,0.39),
        ( 42,  28, 33, -8, 32,-24,-16, 11,0.70),
        ( 47,   8, 39, -4, 42,-34, -3, 13,0.75),
        ( 51,  -3, 32,  3, 44,-26, 11, 11,0.54),
        ( 55,  -5, 29, -2, 58, 16,-15, -4,0.81),
        ( 61,  14, 24,-18, 53, 31,-27,-11,0.93),
        ( 69,  33, 21,-15, 42,  9,-14, -2,0.71),
        (76, 27, 32, -6, 25,-23, -5, 13,.47),
        (85,  7, 36,-12, 37,-16,-18,  8,.81),
        (94, 18, 22,-25, 35, 18,-21, -6,.79),
        (106,32, 15,-15, 19, 16, -8, -7,.44),
    ],
    (288,-1): [
        ( -7,   8, 21,-21, 59,-21,-18,  4,0.72),
        (  3,  13, 12,-36, 48, 15,-33, -5,0.87),
        ( 10,  26, 10,-24, 43, 21,-11, -7,0.71),
        ( 17,  37, 13,-15, 33,  8, -6, -4,0.59),
        ( 25,  28, 20,-19, 41,-24,-13,  8,0.77),
        ( 31,  15, 25,-22, 51,-26,-19, 11,0.88),
        ( 38,   9, 19,-31, 55, -8,-31,  2,0.97),
        ( 45,  18, 13,-33, 46, 29,-28, -9,0.92),
        ( 53,  36, 12,-24, 32, 24, -9, -8,0.73),
        ( 60,  41,  1,-16, 26,  2, -4,  2,0.62),
        ( 68,  25, 19,-15, 44,-25,-17,  9,0.73),
        (77, 10, 38,-20, 34,-21,-27,  6,.89),
        (87, 15, 23,-19, 31, 17, -7, -8,.73),
        (98, 31, 14,-11, 22, 12,  2, -4,.54),
        (108,26, 25,-15, 20,-18,-16,  6,.66),
    ],
    (293, 1): [
        ( -9,  22, 23,-18, 36, 17,-16, -8,0.78),
        (  1,  14, 14,-21, 51, -3,-16, -1,0.76),
        ( 12,  -5, 22,-33, 72,-22,-33,  7,0.95),
        ( 19,   1, 29,-26, 65,-11,-20,  4,0.88),
        ( 26,  17, 27,-16, 48, 18, -8, -9,0.71),
        ( 34,  35, 20,-10, 27, 38,-13,-15,0.75),
        ( 41,  31, 12,-24, 37, 15,-21, -4,0.92),
        ( 50,  17, 12,-37, 48,-21,-31,  8,0.91),
        ( 59,   0, 24,-35, 63,-21,-27,  7,0.75),
        ( 65, -11, 21,-36, 59,  8,-21, -3,0.68),
        ( 73,  -4, 19,-32, 55, 31,-17,-10,0.81),
        ( 80,  19, 17,-27, 41, 16,-22, -6,0.94),
        (90, 24, 31,-14, 19,-24, -4,  7,.62),
        (99,  5, 34, -6, 31,-19,  2,  5,.46),
        (108,16, 27,-14, 30, 23,-12,-10,.76),
        (119,32, 19,-18, 21, 16,-19, -5,.71),
    ],
    (293,-1): [
        ( -8,  24, 23,-25, 44, 21,-11, -7,0.77),
        (  2,  19, 30,-11, 39,-22,-17, 12,0.76),
        ( 10,   6, 42, -3, 31,-28,  7, 10,0.53),
        ( 15,   2, 47,  1, 22,-24, -3, 11,0.44),
        ( 21,   9, 46, -7, 27, 17,-21, -6,0.66),
        ( 30,  32, 34,-14, 24, 22,-11, -9,0.79),
        ( 37,  38, 16,-25, 40, 27,-33,-12,0.96),
        ( 44,  16, 12,-31, 63,  5,-38, -4,0.85),
        ( 52,   4, 23,-16, 59,-27,-13,  9,0.72),
        ( 58,   2, 34, -5, 41,-11,  5,  1,0.48),
        ( 66,  20, 34,-11, 28, 20,-19, -9,0.79),
        ( 74,  22, 20,-23, 47, 29,-26,-12,0.91),
        (85, 31, 12,-12, 19, -3, -2,  1,.54),
        (94, 13, 29,-17, 31,-24,-14,  9,.81),
        (103, 7, 37,-18, 36, -3,-21,  3,.86),
        (113,29, 22,-11, 21, 19, -7,-10,.62),
        (121,33, 14, -8, 17,  1, -2, -2,.53),
    ],
    (294, 1): [
        ( -6,  22, 27,-22, 40,-22,-21,  9,0.81),
        (  2,  12,  5,-45, 42, -9,-35,  2,0.87),
        ( 10,  18, 15,-25, 43, 21,-12, -8,0.68),
        ( 15,  24, 26, -8, 32,  4,  1, -3,0.40),
        ( 23,  14, 37,  0, 36,-34,  0, 12,0.49),
        ( 28,   5, 45,  4, 47,-39, 15, 14,0.36),
        ( 32,   1, 46,  0, 44,-18, -1,  3,0.60),
        ( 39,  13, 35,-17, 53, 18,-25, -7,0.89),
        ( 47,  29, 23,-24, 47, 31,-22,-10,0.93),
        ( 54,  25, 16,-16, 52,  9,-11, -4,0.77),
        ( 62,   5, 23,-12, 66,-23,-19,  8,0.75),
        ( 70,   1, 35,-18, 51,-21,-23,  9,0.81),
        (79, 20, 25,-20, 29, 18,-18, -6,.86),
        (88, 35, 16,-13, 24, 12, -7, -9,.63),
        (98, 20, 28,-12, 31,-17,-12,  5,.77),
        (109, 7, 36,-14, 32, -6,-12,  3,.72),
    ],
    (294,-1): [
        ( -8,  36, 15,-24, 35, 23,-12, -7,0.75),
        (  2,  44,  1,-23, 30, 11,-13, -5,0.64),
        (  9,  31,  7,-15, 41,-12, -4,  4,0.52),
        ( 19,   9, 18,-25, 64,-24,-23,  5,0.86),
        ( 25,   2, 24,-31, 69,-21,-32,  8,0.95),
        ( 32,   8, 32,-21, 61, 14,-14,  3,0.79),
        ( 39,  14, 33,-13, 42, 21,  0, -7,0.63),
        ( 45,  32, 23, -5, 27, 32, -4,-10,0.53),
        ( 53,  39, 17,-13, 34, 19,-21, -7,0.83),
        ( 60,  26, 26,-20, 43,-16,-19,  7,0.87),
        ( 68,   5, 32,-18, 59,-29,-13,  8,0.77),
        (77, 12, 29,-11, 28, 17,-11, -5,.71),
        (87, 31, 14,-24, 31, 22,-18, -8,.90),
        (99, 29, 24,-13, 23,-14, -9,  6,.64),
        (110,10, 33,-15, 34,-24,-18,  7,.74),
    ],
}


def limit(u, lo, hi, width=3.):
    return u+width*(np.logaddexp((lo-u)/width, 0.)-np.logaddexp((u-hi)/width, 0.))


def arm(n, f, s, sk, chest, bearing, neck, q, notes):
    j = 7 if s == 1 else 14
    out, ahead, height, drop, edge, pitch, yaw, amount = path(f, WRIST[n, s], 1.04)
    base = sk[:, 0]
    u, v, h = sk[j:j+3, 1]-base[j:j+3]
    a, b = np.linalg.norm(u), np.linalg.norm(v)
    A = basis(u, v).T
    B = X(np.rad2deg(np.arccos(unit(u) @ unit(v)))) @ A
    H = basis(h, -A[1]).T

    # The collar travels with each reach and comes up as the wrist
    # skims the surface. Measure the reach from its moving shoulder.
    lift = 1.8+.16*(height+17.)+.10*(out-12.)
    advance = 1.+.41*(ahead-15.)
    collar = Z(-s*advance) @ Y(-s*lift)
    start = chest @ collar
    shoulder = neck + move(chest, base[j-1]-base[4]) + move(start, base[j]-base[j-1])
    flat = Z(bearing)
    to = move(flat, xyz(s*out*(a+b)/50., -ahead*(a+b)/50., height*.01-shoulder[:, 2]))
    d = unit(to)
    dr = np.linalg.norm(to, axis=1)
    reach = limit(dr, .18, (a+b)*.991, .004)
    cosine = (a*a-b*b+reach*reach)/(2.*a*reach)
    side = unit(move(flat, xyz(ahead*s, out, 0.)))
    down = unit(d*d[:, 2:]-[0., 0., 1.])
    alpha = np.deg2rad(drop)[:, None]
    pole = side*np.cos(alpha)+down*np.sin(alpha)
    upper = d*cosine[:, None]+pole*np.sqrt(1.-cosine*cosine)[:, None]
    lower = unit(d*reach[:, None]-upper*a)
    U = basis(upper, lower)
    L = basis(lower, -upper)

    # Allow the hand to feather over before the elbow reverses.
    # Start from its pitch relative to the surface and rotate about
    # the long finger. Resolve this into pronation, flexion and
    # deviation in the plane of this particular elbow.
    forward = unit(lower*[1., 1., 0.])
    forward = move(Z(s*yaw), forward)
    axis = forward*np.cos(np.deg2rad(pitch))[:, None]
    axis[:, 2] = np.sin(np.deg2rad(pitch))
    normal = unit(axis*axis[:, 2:]-[0., 0., 1.])
    beta = np.deg2rad(s*edge)[:, None]
    normal = normal*np.cos(beta)+np.cross(axis, normal)*np.sin(beta)
    desired = np.stack([axis, s*np.cross(axis, normal), normal], axis=-1) @ PALM[s].T
    wrist = inverse(L) @ desired @ H.T
    pronate = s*np.rad2deg(np.arctan2(wrist[:, 1, 0], wrist[:, 0, 0]))
    pronate = (pronate+225.) % 360.-225.
    flex = -s*np.rad2deg(np.arcsin(wrist[:, 2, 0].clip(-1., 1.)))
    dev = np.rad2deg(np.arctan2(wrist[:, 2, 1], wrist[:, 2, 2]))
    spin = limit(pronate, -94., 77.)
    bend = limit(flex, -32., 48.)
    tilt = limit(dev, -19., 24.)
    forearm = L @ Z(s*.59*spin) @ B
    hand = L @ Z(s*spin) @ Y(s*bend) @ X(tilt) @ H
    q[:, j-1] = collar
    q[:, j] = inverse(start) @ U @ A
    q[:, j+1] = A.T @ inverse(U) @ forearm
    q[:, j+2] = inverse(forearm) @ hand
    if notes is not None:
        notes[s] = dict(distance=dr, reach=reach, spin=spin, pronate=pronate, flex=flex,
                        dev=dev, turn=tilt, bend=bend, lower=lower, upper=upper,
                        axis=axis, normal=normal, grip=amount, shoulder=shoulder)


# Timing of the alternating kicks. Pitch changes follow the arms with
# a little delay. A short downward beat lifts the mouth for the look up.
# Frame, left cycle (degrees), opposite-leg delay, exertion, lift bias.
KICK = {
    288: [(-14,-209,177, .81, 2), (1,-43,179, .80, 2), (16,148,158,1.02,-3),
          (31,294,183, .74, 5), (44,454,207, .95,-1), (54,575,175, .83, 4),
          (65,726,162,1.01,-4), (81,897,178, .84, 1), (103,1115,186, .89, 1),
          (127,1367,175,.80, 1)],
    293: [(-12,-85,163, .79, 2), (3,92,180, .86,-2), (16,236,202, .87, 0),
          (33,381,182, .68, 5), (44,511,157, .96, 2), (59,684,171,1.03,-4),
          (76,848,193, .74, 1), (92,1045,182,.87,-1), (110,1230,153,.85, 1),
          (131,1462,177,.87, 1)],
    294: [(-19, 23,162, .81, 2), (1,211,192, .72, 8), (16,357,187, .73,11),
          (29,517,157, .94, 1), (42,659,183, .84, 0), (56,844,206,1.02,-3),
          (71,1010,177,.76, 3), (87,1193,169,.89,-1), (108,1390,191,.77, 1),
          (127,1585,173,.81,2)],
}


def legs(n, f, s, sk, q):
    j = 10 if s == 1 else 17
    t, u = sk[j:j+2, 1]-sk[j:j+2, 0]
    T = basis(t, [0., -1., 0.]).T
    S = basis(u, [0., -1., 0.]).T
    phase, gap, strength, bias = path(f, KICK[n], 1.6)
    phi = np.deg2rad(phase if s == 1 else phase+gap)
    # Draw the heel in under the seat, open the knee and press down
    # and out. The foot rolls in as the ankle finishes the circle.
    hip = 42.+bias+19.*strength*np.cos(phi)
    spread = 19.+9.*strength*np.sin(phi-.44)
    knee = 76.+2.*bias+29.*strength*np.cos(phi-.70)
    twist = 12.+8.*strength*np.cos(phi+.36)
    point = 11.-18.*strength*np.cos(phi-.95)
    toe = 13.+9.*strength*np.sin(phi+.40)
    bank = -3.+8.*strength*np.sin(phi-1.23)
    if n == 288:
        # Tuck for the turn under the board. The near heel comes up
        # again as the shoulder braces for the splash.
        gather = (ease(f, 20., 8.) + ease(f, 32., 43.)*ease(f, 58., 46.))
        spread -= gather*(6.+s)
        twist += 5.*gather
        knee += (8.-4.*s)*gather
        hip += 4.*gather
    if n == 293:
        # Follow the long right reach with one short kick and glide.
        t = f-1.25*s
        glide = ease(t, 13., 30.)*ease(t, 49., 34.)
        hip += glide*(15.+2.*s-hip)
        spread += glide*(6.+s-spread)
        knee += glide*(24.+5.*s-knee)
        twist += glide*(4.-twist)
        point += glide*(31.-point)
        toe += glide*(5.-toe)
    if n == 294:
        # Lean back onto the scull, then gather the knees to sit up.
        float_back = ease(f, 33., 11.)
        hip += float_back*(31.+7.*s+8.*np.cos(phi)-hip)
        spread += float_back*(6.+5.*np.cos(phi-.5)-spread)
        knee += float_back*(38.+13.*s+12.*np.cos(phi-.52)-knee)
        twist += float_back*(4.-twist)
        point += float_back*(20.-point)
    q[:, j] = Y(-s*spread) @ X(-hip) @ Z(s*twist) @ T
    q[:, j+1] = T.T @ X(knee) @ S
    q[:, j+2] = S.T @ Z(s*toe) @ X(point) @ Y(s*bank)


def swim(n, f, sk, loc, root, local, notes=None):
    p, r, chest, turn, neck, targets = body_line(n, f, sk, local)
    for s in (1, -1):
        arm(n, f, s, sk, chest, turn, neck, targets, notes)
        legs(n, f, s, sk, targets)
    w = 1.-ease(f, *WINDOW[n])
    q = local.copy()
    for j in range(1, len(_BONES)):
        if j in (21, 22) and n != 288:
            continue
        q[:, j] = join(local[:, j], targets[:, j], w)
    return loc+(p-loc)*w[:, None], join(root, r, w), q


def digits(vertices, sk, s):
    """Four expressions of the hand in the unposed figure.

    Work in a normalized hand frame so that the thumb can swing
    independently of the index and all the wrist weights remain intact.
    """
    j = 9 if s == 1 else 16
    base = sk[j, 0]
    size = np.linalg.norm(sk[j, 1]-base)/.103
    select = (s*vertices[:, 0] > s*base[0]-.062*size) & (vertices[:, 2] > -.13)
    pts = ((vertices[select]-base) @ PALM[s])/size
    x, y, z = pts.T
    field = np.zeros((4, len(vertices), 3), dtype=np.float32)

    # The thumb rolls toward the index as the hand takes the load.
    thumb = ease(.71*z-.70*y-.17*(x-.053), .019, .079)
    thumb *= ease(x, .013, .073)*ease(x, .139, .111)
    pin = np.array([.047, -.042, .011])
    u, v, w = (pts-pin).T
    pitch = np.deg2rad((32. if s == 1 else 37.)*thumb)
    yaw = np.deg2rad((13. if s == 1 else 20.)*thumb)
    u, w = u*np.cos(pitch)+w*np.sin(pitch), w*np.cos(pitch)-u*np.sin(pitch)
    u, v = u*np.cos(yaw)-v*np.sin(yaw), v*np.cos(yaw)+u*np.sin(yaw)
    field[0, select] = ((xyz(u, v, w)+pin-pts)*size) @ PALM[s].T

    index = ease(y, -.029, -.034)
    ring = ease(y, -.007, -.003)
    pinky = ease(y, .013, .027)
    fingers = (1.-thumb)*ease(x, .057, .104)
    root = .103-.004*ring-.010*pinky
    span = 1.-.22*pinky
    closed = (.0084*index-.0039*ring-.0036*pinky+.0009)
    shift = closed*ease(x, root-.017, root+.061*span)*fingers
    field[1, select] = xyz(0., shift*size, 0.) @ PALM[s].T

    # Bend from the distal joint back, keeping the different curl
    # and reach of each fingertip under the water.
    for k, gain in ((2, .93-.26*index+.19*ring+.23*pinky),
                    (3, -.79-.14*index+.16*ring+.29*pinky)):
        u = x.copy()
        w = z.copy()
        for joint, curl, softness in ((.067, 5., .008), (.042, 13., .009), (0., 8.5, .015)):
            a = root + joint*span
            b = -.012+.004*index-.002*ring+.003*pinky+.004*(joint/.067)
            angle = np.deg2rad(curl*gain)
            angle *= ease(x-a, -softness, softness)*fingers
            dx, dz = u-a, w-b
            u = a + dx*np.cos(angle)-dz*np.sin(angle)
            w = b + dz*np.cos(angle)+dx*np.sin(angle)
        field[k, select] = (xyz(u-x, 0., w-z)*size) @ PALM[s].T
    return field


# A brief lift just clear of the water leads with the index and
# middle fingers. Each hand takes its own time loading up again.
RELEASE = {
    (288, 1): (43., 49., 51., 58., .32),
    (293,-1): ( 4., 11., 15., 23., .62),
    (294, 1): (17., 24., 28., 37., .38),
}


def controls(n, f, s):
    keys = WRIST[n, s]
    close = path(f, keys, 1.2)[-1]
    oppose = path(f-.72, keys, 1.25)[-1]
    lag = path(f-1.28, keys, 1.43)[-1]
    # Fingers loosely flexed as the heel of the hand returns. They come
    # together and lengthen again as the forearm presses down.
    u = 1.-ease(f, *WINDOW[n])
    thumb = .33+.66*oppose
    together = .32+.69*close
    curl = 1.-.92*lag
    reach = np.zeros_like(f)
    if (n, s) in RELEASE:
        a, b, c, d, extension = RELEASE[n, s]
        free = ease(f, a, b)*ease(f, d, c)
        reach = extension*free
        curl *= 1.-.96*free
    return u*np.stack([thumb, together, curl, reach])


def linear(curve, keys):
    import bpy
    rows = np.ascontiguousarray(keys, dtype='f')
    assert np.isfinite(rows).all() and np.min(np.diff(rows[:, 0])) > 0.
    points = curve.keyframe_points
    mode = bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    points.clear()
    points.add(len(rows))
    points.foreach_set('co', rows.ravel())
    points.foreach_set('interpolation', np.full(len(rows), mode, dtype=np.int32))
    curve.update()
    assert np.array_equal(_rows(curve), rows)


def continuous(q):
    # Choose quaternion signs backwards from the untouched take.
    v = q.copy()
    dots = np.sum(unit(q[1:])*unit(q[:-1]), axis=-1)
    assert np.min(np.abs(dots)) > .995
    v[:-1] *= np.cumprod(np.sign(dots[::-1]))[::-1, None]
    return v


def write_rig(n, rig, f):
    assert rig.type == 'ARMATURE' and rig.rotation_mode == 'QUATERNION'
    action = rig.animation_data.action
    assert action.users == 1
    groups = {}
    for c in action.fcurves:
        groups.setdefault(c.data_path, {})[c.array_index] = c

    def read(path, prop):
        curves = groups.get(path, {})
        result = np.tile(np.array(prop, dtype=float), (len(f), 1))
        for j, c in curves.items():
            result[:, j] = np.interp(f, *_rows(c).T)
        return result

    def write(path, before, after):
        if np.max(np.abs(after-before)) < 1.e-8:
            return 0
        assert np.max(np.abs(after[-1]-before[-1])) < 1.e-8
        if after.shape[1] == 4:
            after = continuous(after)
        for j in range(after.shape[1]):
            c = groups.get(path, {}).get(j)
            if c is None:
                # Two of the actors have a constant ankle angle in the
                # original take. Carry it unchanged past the last sample.
                c = action.fcurves.new(path, index=j)
                later = np.empty((0, 2))
            else:
                assert not c.modifiers and c.extrapolation == 'CONSTANT'
                assert all(x.interpolation == 'LINEAR' for x in c.keyframe_points)
                old = _rows(c)
                assert old[0, 0] == 1. and np.min(abs(old[:, 0]-f[-1])) < .001
                later = old[old[:, 0] > f[-1]+.001]
            linear(c, np.r_[np.c_[f, after[:, j]], later])
        return after.shape[1]

    bones = [rig.pose.bones[name] for name in _BONES]
    names = [b.path_from_id('rotation_quaternion') for b in bones]
    sk = np.stack([[tuple(b.bone.head_local), tuple(b.bone.tail_local)] for b in bones])
    rest = np.stack([np.array(b.bone.matrix_local.to_3x3()) for b in bones])
    initial = np.stack([read(name, b.rotation_quaternion) for name, b in zip(names, bones)], axis=1)
    local = initial.copy()
    local[..., 1:] = np.einsum('fji,jki->fjk', initial[..., 1:], rest)
    loc = read('location', rig.location)
    root = read('rotation_quaternion', rig.rotation_quaternion)
    p, r, q = swim(n, f, sk, loc, root, local)
    count = write('location', loc, p)+write('rotation_quaternion', root, r)
    for j, name in enumerate(names):
        delta = q[:, j]-local[:, j]
        delta[:, 1:] = delta[:, 1:] @ rest[j]
        count += write(name, initial[:, j], initial[:, j]+delta)
    action.update_tag()
    rig.update_tag()
    return sk, count


def write_hands(n, body, f, sk):
    assert body.data.shape_keys is None
    if body.data.users > 1:
        body.data = body.data.copy()
    assert body.data.users == 1
    vertices = np.empty((len(body.data.vertices), 3), dtype='f')
    body.data.vertices.foreach_get('co', vertices.ravel())
    body.shape_key_add(name='Basis', from_mix=False)
    keys = body.data.shape_keys
    for s, side in ((1, '.L'), (-1, '.R')):
        fields = digits(vertices, sk, s)
        values = controls(n, f, s)
        for kind, field, weights in zip(('Thumb', 'Fingers', 'Cup', 'Reach'), fields, values):
            if np.max(weights) < 1.e-8:
                continue
            key = body.shape_key_add(name=kind+side, from_mix=False)
            key.data.foreach_set('co', (vertices+field).ravel())
            key.keyframe_insert(data_path='value', frame=1.)
            curve = keys.animation_data.action.fcurves.find(key.path_from_id('value'))
            linear(curve, np.c_[f, weights])
    keys.animation_data.action.update_tag()
    keys.update_tag()
    body.data.update()
    body.update_tag()


def apply(sc):
    results = {}
    # End on existing keys before the overarm swimmer leaves his mark.
    for n, last in ((288, 119.), (293, 117.), (294, 109.)):
        body = sc.objects[ACTORS[n]]
        f = np.arange(1., last+.01, .25)
        sk, channels = write_rig(n, body.parent, f)
        write_hands(n, body, f, sk)
        results[n] = dict(samples=len(f), rig_curves=channels, hand_curves=7, end=last)
    return results
