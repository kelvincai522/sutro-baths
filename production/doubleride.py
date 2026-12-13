"""The warm pool and west pool toboggans. Two takes in the original rigs.

Times in the gestures are 24 fps frames relative to the start of each
water pass. Local X is the rider's left, Y is uphill and Z is up.
Positions in solve(), including the returned pelvis, are in world metres.

The warm rider opens both arms, drops the right arm by the walnut
and tucks his right knee. The west rider takes a last look over the
right shoulder, brushes the upper edge with the right fingertips
and draws the opposite knee in the lower bend. Each pose meets
the original armature before the first heel reaches the water.
"""

import numpy as np

from riderweight import ROOT, average, contact_points, weight
from slowpull import X, Y, Z, basis, inverse, matrix, move, quaternion, unit, xyz
from spec import SLIDES, bed
from swanfall import (
    blend,
    mass,
    pose,
    rotation,
    skew_vector,
    step_rotation,
    write_curve,
)
from toboggan import _BONES, _CAST, _rot, _rows
from toboggan import _ease as ease
from toboggan import _through as key

# actor, chute, body, reference, lip, last untouched fraction before entry
CAST = {
    83: (5, "bm04", 1074.0, 1131.592, 1135.5),
    449: (3, "bm06", 1273.0, 1329.952, 1333.5),
}
YAW = Z(90.0)
WIDTH = 0.826
EDGE = -0.0545


# Tilt, heading and cant of the hips. Absolute pitch for lumbar, ribs
# and chest, then the twist and side bend across the trunk. The high
# part of the spine rises later than the hips in the lower bend.
WARM_SPINE = [
    (-62, 0, 0, 0, 1, 3, 5, 2, 1),
    (-50, 1, 1, -0.5, 2, 5, 8, 4, -1),
    (-41, 4, 1, -1, 9, 13, 16, 3, -2),
    (-33, 9, 0, -0.5, 16, 24, 31, -1, -3),
    (-28, 0, 1, 1, 4, 12, 24, -3, 2),
    (-23, -14, 1, 1.1, -12, -3, 10, -2, 4),
    (-18, -19, 2, 1.5, -16, -6, 9, 1, 4),
    (-13, -20, 1, 0.5, -15, -4, 10, 4, 1),
    (-9, -13, -1, -1, -8, 1, 12, 4, -2),
    (-4, -13, -2, -1.5, -8, -2, 7, 1, -3),
    (2, -11, 0, -0.4, -5, 1, 9, -4, -1),
    (8, -5, 2, 0.8, 4, 11, 19, -6, 3),
    (12, -10, 2, 1.6, -2, 6, 14, -2, 4),
    (17, -20, 0, 0.4, -15, -7, 3, 5, -1),
    (22, -30, -2, -1, -27, -19, -9, 6, -4),
    (27, -38, -3, -1.6, -36, -31, -23, -2, -5),
    (32, -41, -2, -0.7, -40, -36, -30, -9, -2),
    (38, -35, 1, 1, -32, -26, -18, -5, 5),
    (42, -34, 3, 1.7, -30, -24, -15, 3, 6),
    (47, -40, 2, 0.5, -38, -33, -25, 8, 0),
    (50, -42, 0, -0.6, -40, -36, -29, 5, -3),
    (52, -39, -1, -1.1, -36, -33, -27, 1, -5),
    (54, -31, -2, -0.7, -27, -22, -17, -3, -3),
    (56, -19, -1, 0.5, -13, -7, 0, -4, 0),
    (58, -10, 0.5, 2.4, -2, 9, 17, -1, 4),
    (60, -6, 0, 0.4, 2, 11, 20, 2, 4),
    (62, 0, 0, 0, 3, 7, 11, 4, 4),
]
WEST_SPINE = [
    (-62, 0, 0, 0, 1, 3, 5, -2, 1),
    (-49, 3, -1, 1, 5, 8, 12, -5, 3),
    (-39, 8, -1, 0.5, 13, 18, 24, -1, -1),
    (-32, 10, 1, -1, 16, 23, 30, 4, -3),
    (-27, 3, 2, -1.3, 8, 13, 23, 3, -1),
    (-23, -6, 2, -1.2, -3, 4, 15, 1, 1),
    (-19, -12, 1, -0.3, -9, -1, 11, -3, 2),
    (-14, -12, -1, 1.2, -8, 2, 14, -7, 5),
    (-10, -8, -2, 1.8, -4, 5, 14, -3, 1),
    (-6, -11, -1, 0.6, -7, 1, 9, 3, -3),
    (-2, -9, 1, -1, -4, 6, 16, 5, -2),
    (4, -7, 0, -1.4, 2, 10, 18, -3, 1),
    (9, -13, -3, 0, -8, -1, 7, -9, 4),
    (13, -14, -2, 1.2, -8, -1, 8, -5, 2),
    (18, -23, 0, 0.4, -19, -10, 1, 3, -4),
    (24, -35, 3, -1.2, -33, -27, -18, 8, -6),
    (29, -38, 2, -2, -36, -31, -23, 4, -2),
    (34, -34, -1, -0.2, -30, -23, -15, -6, 6),
    (39, -39, -3, 1.7, -38, -33, -26, -9, 5),
    (43, -42, -1, 2, -41, -36, -30, -6, 0),
    (48, -38, 2, 0.7, -36, -31, -23, 2, -5),
    (51, -36, 3, -1, -32, -28, -21, 7, -6),
    (53, -32, 2, -1.2, -25, -23, -17, 7, -3),
    (55, -20, 1, 0.0, -13, -8, -4, 5, 1),
    (57, -10, 0, 1.2, -1, 10, 13, 2, 4),
    (59, -5, 0, 0.4, 1, 10, 18, 1, 4),
    (61, 0, 0, 0, 3, 7, 12, 4, 4),
]

# The first man watches his footing, takes in the water and tucks his chin.
# The second turns to his right just before releasing the plate.
WARM_HEAD = [
    (-61, 20, 2, 1),
    (-46, 26, 12, -3),
    (-36, 37, 7, -2),
    (-27, 43, -6, 4),
    (-20, 39, -2, 2),
    (-13, 33, 6, -2),
    (-6, 23, 4, -4),
    (-1, 17, -4, 0),
    (6, 26, -9, 2),
    (12, 27, -5, 3),
    (19, 19, 5, -2),
    (25, 12, 11, -4),
    (31, 2, 6, -2),
    (36, 4, -7, 3),
    (41, 11, -12, 4),
    (46, 9, -3, 1),
    (50, 4, 7, -4),
    (54, 9, 8, -3),
    (57, 22, 4, 0),
    (60, 36, 2, 3),
    (62, 35, 1, 4),
]
WEST_HEAD = [
    (-61, 19, 3, 0),
    (-48, 24, -8, 3),
    (-39, 29, -10, 2),
    (-31, 39, 2, -3),
    (-24, 42, 5, -3),
    (-17, 36, -4, 1),
    (-10, 28, -7, 4),
    (-5, 14, 1, 3),
    (1, 19, 3, -1),
    (5, 13, -12, -3),
    (9, -2, -27, -3),
    (12, 3, -21, -1),
    (18, 22, 0, 3),
    (24, 13, 8, 2),
    (29, 8, -5, -4),
    (35, 7, -13, -5),
    (41, 1, -6, -1),
    (46, 7, 10, 3),
    (50, 12, 5, 2),
    (54, 15, -6, -2),
    (57, 28, -3, 0),
    (60, 37, 1, 2),
]


def trunk(t, root0, local, active, warm):
    tilt, turn, cant, lower, middle, high, twist, roll = key(t, WARM_SPINE if warm else WEST_SPINE)
    target = X(tilt) @ Y(cant) @ Z(turn)
    root = blend(root0, quaternion(target), active)
    q = local.copy()
    for j, angle, b, c in [
        (1, lower - tilt, 0.24, 0.41),
        (2, middle - lower, 0.37, 0.34),
        (3, high - middle, 0.39, 0.25),
    ]:
        target = X(angle) @ Z(b * twist) @ Y(c * roll)
        q[:, j] = blend(local[:, j], quaternion(target), active)
    down, yaw, side = key(t, WARM_HEAD if warm else WEST_HEAD)
    for j, a in [(4, 0.46), (5, 0.54)]:
        target = Z(a * yaw) @ X(a * (down - high)) @ Y(a * side)
        q[:, j] = blend(local[:, j], quaternion(target), active)
    return root, q


# The knees alternate taking up the curve. Flexion, opening, outward
# turn, ankle extension, ankle roll, normal heel clearance in mm.
WARM_LEFT = [
    (-13, 65, 5, 10, 15, 3, 15),
    (-8, 52, 6, 11, 14, 3, 3),
    (-2, 47, 7, 12, 10, 1, 2),
    (5, 50, 5, 9, 5, -2, 4),
    (11, 55, 5, 8, 12, -2, 26),
    (17, 51, 6, 10, 16, 2, 35),
    (23, 35, 5, 10, 12, 3, 10),
    (29, 20, 3, 7, 5, 1, 3),
    (35, 10, 3, 7, 16, 0, 2),
    (40, 12, 3, 6, 21, 4, 3),
    (45, 24, 5, 8, 10, 5, 16),
    (49, 14, 4, 6, 8, 1, 3),
    (52, 9, 2, 5, 13, -2, 2),
    (54, 10, 2, 4, 9, -2, 5),
    (55, 13, 1, 4, 5, 0, 20),
    (56, 15, 2, 5, 1, 2, 50),
    (57, 16, 3, 6, 1, 3, 91),
    (58, 15, 3, 6, 6, 3, 123),
    (59, 15, 1, 6, 9, 2, 124),
    (61, 19, 2, 5, 13, 0, -90),
]
WARM_RIGHT = [
    (-13, 59, 6, 12, 13, 3, 5),
    (-7, 46, 4, 8, 20, 2, 3),
    (-1, 53, 6, 8, 14, -1, 18),
    (6, 52, 7, 12, 9, 1, 11),
    (11, 47, 5, 10, 11, 3, 3),
    (16, 43, 4, 7, 17, 4, 2),
    (22, 34, 4, 9, 15, 0, 2),
    (28, 13, 3, 6, 11, -2, 3),
    (33, 21, 4, 6, 6, 1, 16),
    (38, 32, 7, 11, 4, 2, 34),
    (44, 15, 5, 9, 13, 4, 4),
    (48, 10, 3, 7, 19, 3, 2),
    (51, 17, 4, 6, 17, 1, 3),
    (53, 25, 5, 7, 9, -2, 14),
    (55, 31, 7, 9, 4, -2, 65),
    (56, 34, 8, 9, 1, 0, 106),
    (57, 36, 8, 9, 1, 1, 137),
    (58.2, 37, 7, 8, 3, 2, 154),
    (59, 36, 5, 7, 6, 2, 134),
    (61, 32, 3, 4, 11, 0, -130),
]
WEST_LEFT = [
    (-13, 58, 4, 8, 16, 3, 5),
    (-7, 46, 5, 10, 18, 4, 2),
    (-2, 51, 6, 11, 8, 1, 23),
    (4, 48, 6, 12, 4, -2, 16),
    (9, 49, 5, 10, 9, -1, 3),
    (14, 50, 6, 9, 13, 0, 2),
    (19, 44, 6, 10, 12, 1, 3),
    (25, 25, 3, 7, 7, 3, 2),
    (29, 16, 3, 6, 12, 4, 5),
    (35, 32, 6, 11, 7, 0, 32),
    (40, 27, 5, 12, 6, -2, 21),
    (45, 12, 3, 7, 17, 1, 2),
    (49, 9, 2, 6, 21, 4, 2),
    (51, 17, 3, 7, 15, 3, 4),
    (53, 28, 5, 8, 6, -1, 31),
    (55, 35, 8, 10, 1, -3, 95),
    (56, 37, 9, 11, 1, -2, 143),
    (57.4, 38, 9, 9, 3, 0, 172),
    (58.5, 37, 7, 7, 7, 1, 155),
    (60, 36, 3, 5, 11, 2, -75),
]
WEST_RIGHT = [
    (-13, 67, 5, 10, 12, 4, 15),
    (-8, 54, 6, 11, 15, 2, 3),
    (-1, 46, 5, 7, 15, -1, 2),
    (5, 52, 5, 8, 9, -2, 5),
    (11, 54, 6, 10, 7, 1, 30),
    (16, 50, 6, 12, 12, 4, 39),
    (21, 43, 5, 8, 18, 5, 24),
    (26, 30, 4, 8, 18, 1, 7),
    (32, 12, 3, 7, 13, -1, 2),
    (37, 9, 3, 6, 17, 1, 2),
    (43, 21, 4, 9, 11, 4, 17),
    (47, 25, 6, 10, 4, 1, 22),
    (50, 15, 4, 8, 10, -2, 4),
    (53, 9, 2, 6, 15, 1, 2),
    (54, 10, 2, 5, 11, 1, 8),
    (55, 12, 2, 4, 6, 0, 33),
    (56, 14, 1, 5, 4, -1, 90),
    (57, 15, 1, 5, 6, -1, 141),
    (58, 15, 1, 6, 9, 0, 131),
    (59, 14, 2, 6, 12, 2, 39),
    (60, 16, 3, 5, 15, 3, -138),
]


# Plate contact on the fitted hand meshes. Wrist height in millimetres,
# as the hand rolls 18 degrees over the fingers in eight increments.
PUSH_HEIGHT = {
    (83, 1): [87.21, 92.65, 98.92, 105.06, 111.40, 117.93, 124.29, 130.49, 136.51],
    (83, -1): [83.99, 90.59, 97.08, 103.45, 109.75, 116.47, 123.03, 129.42, 135.64],
    (449, 1): [83.76, 88.04, 92.21, 98.02, 104.72, 111.28, 117.69, 123.94, 130.03],
    (449, -1): [80.39, 86.75, 93.01, 99.15, 105.77, 112.55, 119.15, 125.72, 131.93],
}


# Arm sweep, opening, humeral twist, elbow bend, pronation, hand
# deviation and extension, then clavicle lift and reach.
WARM_LEFT_ARM = [
    (-46, -12, 20, -9, 29, -34, 4, -9, 2, 3),
    (-30, -15, 27, -8, 36, -38, 6, -14, -3, 5),
    (-23, -18, 32, -9, 52, -48, 5, -24, 2, 4),
    (-17, -20, 31, -13, 55, -49, 6, -28, 6, 6),
    (-10, -17, 26, -12, 53, -42, 6, -29, 1, 8),
    (-4, -18, 22, -7, 49, -46, 8, -46, -6, 4),
    (4, -23, 24, -9, 51, -50, 11, -57, -8, 1),
    (10, -31, 28, -13, 59, -50, 7, -52, -7, 3),
    (15, -28, 22, -11, 58, -47, 8, -43, 0, 4),
    (19, -8, 17, -14, 52, -41, 6, -22, 3, 3),
    (23, 3, 18, -15, 44, -31, 4, -10, 4, 5),
    (27, 14, 25, -16, 48, -31, -1, -4, 6, 8),
    (31, 37, 40, -15, 56, -47, -5, 1, 9, 12),
    (35, 91, 44, -13, 48, -35, 3, 6, 13, 10),
    (39, 121, 36, -9, 34, -20, 12, -4, 17, 6),
    (42, 112, 39, -13, 30, -18, 5, -8, 15, 7),
    (46, 66, 47, -23, 33, -31, -6, -3, 10, 12),
    (50, 41, 36, -17, 31, -47, -9, 6, 7, 13),
    (53, 66, 32, -12, 43, -32, 5, -12, 9, 14),
    (56, 103, 33, -17, 41, -2, 2, -15, 15, 10),
    (58, 96, 34, -16, 35, -8, -3, -10, 15, 11),
    (60, 68, 38, -8, 37, -35, 7, 1, 12, 12),
    (62, 55, 38, -6, 35, -44, 12, 3, 10, 13),
]
WARM_RIGHT_ARM = [
    (-46, -11, 21, -8, 29, -34, 5, -8, 1, 2),
    (-32, -16, 28, -9, 42, -43, 5, -17, -2, 5),
    (-26, -19, 31, -11, 50, -48, 7, -29, 2, 6),
    (-20, -23, 28, -11, 55, -46, 7, -30, 5, 7),
    (-14, -21, 23, -7, 51, -46, 7, -35, -1, 7),
    (-8, -18, 26, -12, 57, -51, 9, -46, -7, 4),
    (-1, -16, 28, -13, 55, -49, 8, -48, -8, 1),
    (6, -26, 28, -10, 55, -50, 11, -58, -8, 2),
    (10, -30, 28, -8, 58, -47, 9, -52, -4, 4),
    (14, -21, 27, -11, 59, -46, 6, -34, 3, 6),
    (18, 11, 28, -8, 61, -44, 2, -15, 6, 8),
    (23, 29, 28, -20, 67, -38, -4, -6, 10, 11),
    (28, 56, 39, -19, 54, -30, 3, 4, 11, 12),
    (32, 73, 48, -14, 38, -31, 9, 3, 12, 10),
    (36, 51, 55, -12, 27, -40, 6, -5, 9, 6),
    (41, 14, 40, -18, 26, -52, -3, -3, 4, 3),
    (45, -5, 20, -18, 33, -41, 1, -9, 2, 4),
    (48, -1, 20, -14, 36, -28, 6, -12, 4, 7),
    (51, 19, 34, -8, 41, -21, 11, -6, 8, 11),
    (54, 36, 46, -16, 47, -31, 3, -1, 10, 11),
    (57, 69, 54, -19, 38, -57, -9, 7, 12, 8),
    (59, 78, 62, -11, 26, -37, -8, 6, 14, 8),
    (62, 64, 56, -5, 23, -25, 6, 2, 11, 9),
]
WEST_LEFT_ARM = [
    (-46, -11, 20, -8, 30, -42, 4, -12, 1, 3),
    (-33, -16, 29, -9, 37, -41, 5, -17, -3, 5),
    (-28, -19, 32, -8, 49, -42, 5, -22, 2, 6),
    (-22, -20, 29, -9, 56, -49, 5, -29, 5, 6),
    (-16, -18, 24, -9, 52, -47, 9, -38, 1, 7),
    (-8, -17, 25, -13, 52, -48, 6, -45, -7, 3),
    (1, -20, 26, -11, 48, -48, 10, -55, -9, 4),
    (7, -29, 27, -8, 58, -52, 12, -59, -8, 3),
    (11, -32, 26, -13, 61, -50, 7, -51, -3, 4),
    (15, -24, 29, -17, 63, -44, 9, -35, 1, 5),
    (19, 1, 31, -25, 59, -41, 1, -23, 5, 9),
    (23, 32, 31, -28, 51, -34, -6, -6, 9, 12),
    (28, 63, 39, -19, 35, -20, 3, 4, 12, 12),
    (33, 78, 56, -10, 22, -23, 9, 0, 13, 7),
    (38, 41, 51, -15, 22, -34, -4, -5, 9, 3),
    (42, 11, 35, -23, 37, -46, -7, 1, 5, 5),
    (46, -4, 20, -16, 32, -51, 6, -6, 2, 4),
    (49, 4, 19, -18, 33, -43, 10, -4, 4, 4),
    (52, 20, 39, -11, 34, -25, 2, -1, 7, 6),
    (55, 70, 54, -9, 39, -10, 5, -9, 13, 10),
    (57, 93, 47, -11, 36, -9, 9, -11, 15, 11),
    (59, 92, 48, -10, 29, -28, 6, -4, 15, 11),
    (61, 75, 45, -7, 25, -38, 6, -3, 12, 10),
]
WEST_RIGHT_ARM = [
    (-46, -12, 21, -9, 31, -43, 6, -9, 2, 3),
    (-33, -15, 27, -11, 44, -44, 6, -13, -4, 4),
    (-25, -18, 32, -12, 52, -48, 8, -25, 2, 5),
    (-18, -22, 26, -14, 58, -47, 9, -31, 6, 7),
    (-12, -23, 25, -9, 51, -46, 10, -36, -1, 8),
    (-5, -20, 23, -8, 48, -44, 6, -46, -6, 5),
    (3, -22, 22, -8, 51, -51, 9, -56, -8, 3),
    (10, -30, 24, -10, 56, -53, 11, -59, -9, 2),
    (15, -33, 29, -13, 64, -50, 8, -51, -2, 3),
    (19, -1, 27, -10, 57, -45, 5, -22, 3, 6),
    (23, 11, 26, -12, 53, -39, 1, -6, 6, 8),
    (26, 7, 26, -12, 43, -49, 4, -8, 5, 5),
    (29, -1.3, 26, -8, 33, -62, 4, -9, 3, 3),
    (31, -2.75, 27, -3, 31, -69, 3, -7.1, 2, 2),
    (33, 0.95, 26, -3, 32, -69, 3, -7.5, 3, 2),
    (35, 10, 29, -7, 37, -55, -2, -19, 5, 4),
    (38, 35, 59, -6, 39, -40, -8, 2, 10, 7),
    (42, 97, 75, -6, 33, -32, 1, 4, 13, 5),
    (46, 140, 62, -4, 29, -23, 8, 6, 16, 4),
    (49, 126, 45, -9, 35, -25, -3, 4, 16, 6),
    (52, 100, 32, -12, 40, -34, -10, -3, 14, 10),
    (55, 62, 43, -6, 40, -48, 9, 3, 10, 11),
    (57, 80, 49, -7, 34, -49, 14, 3, 12, 8),
    (59, 114, 47, -8, 24, -34, 6, 1, 15, 7),
    (61, 104, 40, -5, 27, -41, -3, 2, 13, 10),
]


def two_links(ray, pole, a, b):
    """Elbow or knee flexion in the plane given by the end point and pole."""
    line = unit(ray)
    tangent = unit(pole - line * (line * pole).sum(1, keepdims=True))
    r = np.minimum(a + b - 0.00035, np.linalg.norm(ray, axis=1))
    c = (r * r + a * a - b * b) / (2.0 * r)
    first = line * c[:, None] + tangent * np.sqrt(np.maximum(a * a - c * c, 0.0))[:, None]
    return first, line * r[:, None] - first


def camber(a):
    return 0.011 * np.clip(np.abs(a) / (0.478 * WIDTH), 0.0, 1.0)


def support(t, base, need, clearance):
    # Carry any high point of a step or facet into neighbouring samples.
    # A smooth upper envelope avoids chatter when contact changes side.
    crown = weight(t, 10.0, 14.0, 18.0, 22.0)
    signal = need + clearance - base
    fitted = base + average(t, signal, 0.42) * (1.0 - crown) + average(t, signal, 0.53) * crown
    miss = np.maximum(0.0, need + 0.00093 - fitted)
    k = np.arange(-14, 15) / 8.0
    width = 0.37 + 0.28 * crown[:, None]
    margin = np.interp(t[:, None] + k, t, miss) * np.exp(-0.5 * (k / width) ** 2)
    return fitted + np.sum(margin**6, 1) ** (1.0 / 6.0)


class Run:
    def __init__(self, rider):
        self.rider = rider
        self.warm = rider == 83
        self.sid, self.body, self.start, launch, self.last = CAST[rider]
        x, y, self.h, azimuth, self.length = SLIDES[self.sid]
        assert azimuth == 0.0
        self.origin = np.array([x, y, 0.0])
        self.launch = float(np.float32(launch))
        self.first = float(np.float32(launch - 120.0))
        self.lip = self.launch - self.start
        self.end = self.last - self.start
        self.begin = self.first - self.start
        self.d, self.z = np.array([bed(self.h, self.length, i / 62.0) for i in range(63)]).T
        self.slope = np.diff(self.z) / np.diff(self.d)

    def timeline(self):
        mid = np.arange(np.ceil(self.first * 8.0) / 8.0, self.last, 0.125)
        return np.sort(np.r_[self.first, mid, self.launch, self.last])

    def plate(self, u):
        height = np.interp(u, self.d, self.z)
        j = np.clip(np.searchsorted(self.d, u, side="right") - 1, 0, len(self.d) - 2)
        slope = np.where((u <= 0.0) | (u >= self.length), 0.0, self.slope[j])
        return height, slope

    def surface(self, u, a):
        bed = np.interp(u, self.d, self.z) + camber(a)
        return np.where(u < EDGE, self.h + 0.021, np.where(u < 0.0, self.h - 0.0025, bed))

    def path(self, t, p):
        # Lower into the arms. The feet take turns leaving the platform
        # before the wet seat takes the full weight of the rider.
        s = 1.0 if self.warm else -1.0
        a, y, z = key(
            t,
            [
                (-63, 0.0, 0.507, 0.917),
                (-53, -0.004, 0.514, 0.918),
                (-46, -0.008, 0.541, 0.903),
                (-41, -0.004, 0.584, 0.860),
                (-35, 0.007, 0.633, 0.704),
                (-30, 0.012, 0.660, 0.515),
                (-25, 0.007, 0.646, 0.365),
                (-20, -0.007, 0.599, 0.276),
                (-16, -0.012, 0.533, 0.202),
                (-13, -0.005, 0.469, 0.151),
                (-10, 0.006, 0.417, 0.112),
                (-6, 0.014, 0.381, 0.084),
                (-2, 0.011, 0.363, 0.074),
                (2, 0.000, 0.345, 0.070),
                (7, -0.013, 0.303, 0.070),
                (11.4, -0.008, 0.214, 0.070),
                (15, 0.003, 0.072, 0.070),
                (18, 0.012, -0.046, 0.070),
                (23, 0.016, -0.271, 0.070),
                (30, 0.001, -0.704, 0.070),
                (36, -0.015, -1.280, 0.070),
                (42, -0.011, -2.170, 0.070),
                (49, 0.014, -3.540, 0.070),
                (54, 0.010, -4.850, 0.070),
                (58, 0.000, -6.280, 0.070),
                (62, 0.007, -7.790, 0.070),
            ],
        )
        if not self.warm:
            z -= 0.011 * ease(t, -13.0, -34.0)
            y += key(
                t,
                [
                    (-61, 0.0),
                    (-39, -0.016),
                    (-23, 0.008),
                    (-15, -0.007),
                    (-6, 0.006),
                    (3, -0.008),
                    (9, -0.014),
                    (14, -0.007),
                    (18, 0.0),
                ],
            )[0]
        p = p.copy()
        p[:, 0] += (s * a - p[:, 0]) * weight(t, self.begin, -54.0, self.lip - 5.7, self.lip)
        p[:, 1] += (y - p[:, 1]) * weight(t, self.begin, -54.0, 14.0, 21.0)
        p[:, 2] += (self.h + z - p[:, 2]) * weight(t, self.begin, -54.0, -7.0, -3.0)
        # As the shoulders come ahead of the hips in the bend the
        # rotating trunk carries part of the forward speed. Spread the
        # change along the wet straight without moving either end mark.
        remaining = self.lip - t
        while_loaded = weight(t, 27.0, 44.0, self.lip, self.end)
        transfer = 0.016 if self.warm else 0.014
        p[:, 1] -= transfer * remaining / (1.0 + (remaining / 5.6) ** 2) * while_loaded
        p[:, 0] += (0.003 if self.warm else -0.002) * weight(t, 49.0, self.lip, self.lip, self.end)
        return p

    def seated(self, t, sk, p, root, q, patch, base):
        # Dual quaternion fit of the garment and the thigh seams. Only
        # the pelvis, lumbar and two thigh bones influence these vertices.
        V, W, edges = patch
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
        d = -p[:, 1, None] - x[..., 1]
        side = p[:, 0, None] + x[..., 0]
        need = np.max(self.surface(d, side) - x[..., 2], axis=1)

        # Include the interiors of edges that straddle either step.
        mask = (t > 7.0) & (t < 24.0)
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
            need[mask] = np.maximum(need[mask], self.h - np.min(np.where(across, low, 10.0), axis=1))

        if base is None:
            return need

        # Keep a thin film under the suit at the peak load on the turn.
        slope = self.plate(-p[:, 1])[1]
        clearance = 0.001 * np.interp(
            t,
            [-10, 0, 11, 18, 28, 37, 47, 52, 55, 58],
            [1.7, 1.5, 1.2, 1.9, 2.0, 1.7, 1.8, 1.25, 1.05, 1.2],
        )
        if not self.warm:
            clearance += 0.00065 * ease(t, self.lip - 2.3, self.lip - 0.7)
        return support(t, base, need, clearance * np.hypot(1.0, slope))

    def stance(self, t, sk, root, v, w, j, s, axes):
        # The ball of the foot stays planted as the heel rises in the
        # squat. Each foot then slides out from under the knees, lifts
        # over the little step and rocks back onto the heel.
        leading = (s < 0) == self.warm
        offset = 1.0 if leading else -1.0
        phase = t + offset * weight(t, -38.0, -30.0, -17.0, -5.0) * 1.08
        reach, pitch, yaw, lift, out = key(
            phase,
            [
                (-64, 0.0, 0.0, 7, 0.8, 7),
                (-43, 0.0, 0.0, 7, 0.8, 10),
                (-36, 0.0, 0.0, 7, 1.0, 11),
                (-32, 0.0, 4.0, 7, 1.0, 12),
                (-28, 0.014, 17.0, 7, 1.0, 16),
                (-25, 0.114, 23.0, 7, 1.2, 19),
                (-21, 0.292, 16.0, 9, 2.0, 18),
                (-18, 0.473, 4.0, 10, 6.0, 15),
                (-15, 0.609, -12.0, 10, 1.7, 13),
                (-12, 0.713, -29.0, 9, 1.8, 11),
                (-9, 0.775, -38.0, 8, 2.1, 9),
                (-5, 0.796, -42.0, 8, 3.0, 8),
            ],
        )
        if not leading:
            out += (5.0 if self.warm else 2.0) * weight(t, -30.0, -25.0, -12.0, -6.0)
        foot = Z(s * yaw) @ X(pitch)
        ball = xyz(s * (0.166 + 0.009 * ease(phase, -22.0, -12.0)), 0.339 - 0.012 * offset - reach, 0.0)
        ankle = ball - move(foot, [0.0, -0.161, -0.061])
        take = (w[:, j + 2] > 100) & (v[:, 2] < -0.868)
        sole = move(foot[:, None], v[take] - sk[j + 2, 0])
        u = -ankle[:, 1, None] - sole[..., 1]
        a = ankle[:, 0, None] + sole[..., 0]
        need = np.max(self.surface(u, a) - sole[..., 2], axis=1)
        ankle[:, 2] = support(t, self.h, need, lift * 0.001)
        angle = np.deg2rad(out)[:, None]
        lengths = np.linalg.norm(sk[j : j + 2, 1] - sk[j : j + 2, 0], axis=-1)

        def crouch(p):
            hip = p + move(root, sk[j, 0])
            line = unit(ankle - hip)
            plane = unit(np.cross(line, [1.0, 0.0, 0.0]))
            pole = plane * np.cos(angle) + s * np.cross(plane, line) * np.sin(angle)
            thigh, shin = two_links(ankle - hip, pole, *lengths)
            A = basis(thigh, -shin) @ axes[0]
            B = basis(shin, thigh) @ axes[1]
            return inverse(root) @ A, inverse(A) @ B, inverse(B) @ foot

        return crouch

    def leg(self, t, sk, root, v, w, s):
        j = 10 if s > 0 else 17
        left, right = (WARM_LEFT, WARM_RIGHT) if self.warm else (WEST_LEFT, WEST_RIGHT)
        bend, out, turn, foot, roll, clear = key(t, left if s > 0 else right)
        U = Y(-s * out) @ Z(s * turn)
        S = U @ X(bend)
        F = S @ X(foot) @ Y(s * roll)
        axes = np.asarray([inverse(basis(a, [0.0, -1.0, 0.0])) for a in sk[j : j + 2, 1] - sk[j : j + 2, 0]])
        U = U @ axes[0]
        S = S @ axes[1]
        ankle = move(U, sk[j + 1, 0] - sk[j, 0]) + move(S, sk[j + 2, 0] - sk[j + 1, 0])
        # Account for the secondary shin binding as the heel rolls.
        take = (v[:, 0] * s > 0.0) & (v[:, 1] > 0.0) & (v[:, 2] < -0.845) & (w[:, j + 2] > 90)
        heel = v[take] - sk[j + 2, 0]
        alpha = w[take, j + 2] / w[take].sum(1)
        q0 = quaternion(S)[:, None]
        q1 = quaternion(F)[:, None]
        q1 *= np.where((q1 * q0).sum(2, keepdims=True) < 0.0, -1.0, 1.0)
        R = matrix(q0 + (q1 - q0) * alpha[None, :, None])
        x = move(R, heel) + ankle[:, None]
        pre = t < -6.0
        crouch = self.stance(t[pre], sk, root[pre], v, w, j, s, axes)
        bearing = ease(t[pre], -6.0, -12.0)
        active = weight(t, self.begin, -56.0, self.lip + 0.11, self.end - 0.37)

        def fit(p, q, base):
            # Pitch the two links until the closest point of the heel has
            # its assigned clearance normal to the plate.
            hip = p + move(root, sk[j, 0])
            slope = self.plate(-hip[:, 1] + 0.4)[1]
            a = np.deg2rad(90.0 + 0.5 * bend) + np.arctan(slope)
            for _ in range(5):
                ca = np.cos(a)[:, None]
                sa = np.sin(a)[:, None]
                y = x[..., 1] * ca + x[..., 2] * sa
                z = x[..., 2] * ca - x[..., 1] * sa
                u = -hip[:, 1, None] - y
                h, hp = self.plate(u)
                h += camber(hip[:, 0, None] + x[..., 0]) * ease(u, self.length + 0.68, self.length)
                gap = (hip[:, 2, None] + z - h) / np.hypot(1.0, hp)
                ij = np.arange(len(t)), np.argmin(gap, axis=1)
                derivative = (-y[ij] + hp[ij] * z[ij]) / np.hypot(1.0, hp[ij])
                a += np.clip((0.001 * clear - gap[ij]) / np.maximum(0.42, derivative), -0.45, 0.45)
            G = X(-np.rad2deg(a))
            slide = (inverse(root) @ G @ U, inverse(U) @ S, inverse(S) @ F)
            for k, (st, dt) in enumerate(zip(crouch(p[pre]), slide)):
                target = quaternion(dt)
                target[pre] = blend(target[pre], quaternion(st), bearing)
                q[:, j + k] = blend(base[:, j + k], target, active)

        return fit

    def regulate(self, f, sk, p, r, q):
        # Match the speed of the whole moving mass. In
        # the bend, straightening the trunk and lifting the knees carry
        # part of the speed. Integrate the time along the posed path
        # using a gradual loss of mechanical energy on the wet brass.
        begin, lip, end = np.searchsorted(f, [self.start + 23.0, self.launch, self.last])
        which = slice(begin, lip + 1)
        G = matrix(r[which])
        points, axes = pose(sk, q[which])
        offset = mass(sk, points, axes)[0]
        c = p[which] + move(G, offset)
        points, axes = pose(sk, q[end : end + 1])
        touch = p[end] + move(matrix(r[end]), mass(sk, points, axes)[0][0])
        duration = (f[end] - f[lip]) / 24.0
        exit_velocity = (touch - c[-1]) / duration + [0.0, 0.0, 4.905 * duration]
        mid = 0.5 * (c[:-1] + c[1:])
        loss = 0.074 if self.warm else 0.089
        drop = c[-1, 2] - mid[:, 2] + loss * (c[-1, 0] - mid[:, 0])
        speed = np.sqrt(np.maximum(0.35, exit_velocity @ exit_velocity + 19.62 * drop))
        actual = np.linalg.norm(c[1:] - c[:-1], axis=-1)
        frames = f[which]
        interval = 24.0 * actual / speed
        shift = np.r_[np.cumsum((np.diff(frames) - interval)[::-1])[::-1], 0.0]
        sample = frames + ease(frames - self.start, 31.0, 44.0) * shift
        assert np.all(np.diff(sample) > 0.0)
        i = np.clip(np.searchsorted(sample, frames), 1, len(frames) - 1)
        a = (frames - sample[i - 1]) / (sample[i] - sample[i - 1])
        for array in (p, r, q[:, 1:20]):
            x = array[which]
            x[:] = x[i - 1] + (x[i] - x[i - 1]) * a.reshape((-1,) + (1,) * (x.ndim - 1))

    def clear_lip(self, f, sk, p, root, q, patch):
        # The small rotational correction into free flight can tip a
        # thigh seam towards the brass. Carry it only as high as needed,
        # tapering the adjustment to zero at the exact launch position.
        sel = (f > self.launch - 3.1) & (f < self.launch)
        t = f[sel] - self.launch
        local = (p[sel] - self.origin) @ YAW
        axes = quaternion(YAW.T @ matrix(root[sel]))
        required = self.seated(t, sk, local, axes, q[sel], patch, None)
        taper = ease(t, 0.0, -0.54)
        lift = np.maximum(0.0, required + 0.00094 - local[:, 2]) / taper
        distance = t[:, None] - t[None, :]
        spread = lift * np.exp(-0.5 * (distance / 0.34) ** 2)
        p[sel, 2] += taper * np.sum(spread**6, axis=1) ** (1.0 / 6.0)

    def arms(self, t, sk, p, root, q, old):
        C = matrix(root) @ matrix(q[:, 0])
        chest = p.copy()
        for j in range(1, 4):
            chest += move(C, sk[j, 0] - sk[j - 1, 0])
            C = C @ matrix(q[:, j])
        gestures = (
            [(1, 7, WARM_LEFT_ARM, 13.0), (-1, 14, WARM_RIGHT_ARM, 10.1)]
            if self.warm
            else [(1, 7, WEST_LEFT_ARM, 10.6), (-1, 14, WEST_RIGHT_ARM, 13.5)]
        )
        for s, j, keys, release in gestures:
            swing, out, roll, bend, spin, tip, ext, lift, reach = key(t, keys)
            delay = weight(t, release + 0.8, release + 4.0, self.lip - 1.0, self.end - 0.7)
            bend, spin = key(t - 0.49 * delay, keys)[3:5]
            tip, ext = key(t - 1.03 * delay, keys)[5:7]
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

            def links(U, V, W, axial, upper=upper, lower=lower, hand=hand):
                fore = V @ Z(0.38 * axial) @ lower
                return U @ upper, inverse(U @ upper) @ fore, inverse(fore) @ W @ hand

            free = links(A, B, P, s * spin)

            # Each hand first supports the squat on the high rail. It
            # then clears the inside edge and presses on the plate.
            early = (s < 0) == self.warm
            offset = -5.6 if early else -7.9
            time = t + offset * ease(t, -26.0, -10.0)
            rail = (0.6325 if s > 0 else 0.6315) if self.warm else (0.6296 if s > 0 else 0.6304)
            pitch0 = -105 if self.warm else -104
            axial0 = (79 if s > 0 else 81) if self.warm else (81 if s > 0 else 83)
            heights = PUSH_HEIGHT[self.rider, s]
            floor = heights[0] * 0.001
            outside = 0.307 if s > 0 else 0.293
            forward = 0.286 if early else 0.263
            high_grip = 0.642 if early else 0.679
            a, y, z, yaw, pitch, axial, swivel = key(
                time,
                [
                    (-45, 0.342, 0.508, 0.845, 22, -63, 61, 13),
                    (-36, 0.361, 0.536, 0.766, 43, -73, 74, 15),
                    (-30.5, 0.426, 0.613 if early else 0.629, rail, 32, pitch0, axial0, 14),
                    (-27, 0.426, high_grip, rail, 32, pitch0, axial0, 14),
                    (-23, 0.426, high_grip, rail, 32, pitch0, axial0, 14),
                    (-19, 0.426, 0.529 if early else 0.478, rail, 32, pitch0, axial0, 15),
                    (-16, 0.377, 0.432, 0.691, 18, -86, 76, 9),
                    (-13, 0.343, 0.344, 0.612, 11, -75, 69, 7),
                    (-10, 0.343, 0.284, 0.458, 18, -68, 68, 0),
                    (-7, 0.345, 0.253, 0.276, 25, -59, 72, 8),
                    (-3, outside, forward, floor, 6, -91, 75, 22),
                    (12, outside, forward, floor, 6, -91, 75, 21),
                ],
            )
            d = t - release
            # Roll off the loaded palm onto the fingertips. Lift the
            # wrist about the fingertips instead of sliding the hand.
            push = ease(d, -4.9, 0.7)
            pitch += 18.0 * push
            axial += 5.0 * push
            y -= 0.026 * push
            z += 0.001 * np.interp(8.0 * push, np.arange(9.0), heights) - floor
            near = move(collar_axes @ A, upper @ u)
            away = move(collar_axes @ B, lower @ v)
            open_wrist = shoulder + near + away
            along = ease(d, -0.35, 8.9)
            sideways = ease(d, 2.3, 8.9)
            above = 0.298 if early else 0.265
            z += (above - z) * ease(d, -0.45, 4.4)
            z += (open_wrist[:, 2] - self.h - z) * ease(d, 4.4, 8.9)
            goal = xyz(
                s * a + (open_wrist[:, 0] - s * a) * sideways, y + (open_wrist[:, 1] - y) * along, self.h + z
            )
            line = unit(goal - shoulder)
            tangent = unit(xyz(0.0, 1.0, 0.0) - line * line[:, 1, None])
            angle = np.deg2rad(swivel)[:, None]
            pole = np.cos(angle) * tangent + s * np.sin(angle) * np.cross(line, tangent)
            lead = unit(near + away)
            released = unit(near - lead * np.sum(near * lead, 1)[:, None])
            pole += (released - pole) * along[:, None]
            humerus, forearm = two_links(goal - shoulder, pole, np.linalg.norm(u), np.linalg.norm(v))
            M = basis(humerus, forearm)
            N = basis(forearm, -humerus)
            palm = Z(s * yaw) @ X(pitch) @ Z(-s * axial)
            palm = matrix(blend(quaternion(palm), quaternion(collar_axes @ P), ease(d, 0.55, 8.9)))
            rel = inverse(N) @ palm
            pronation = np.rad2deg(np.arctan2(-rel[:, 0, 1], rel[:, 1, 1]))
            press = links(
                inverse(collar_axes) @ M, inverse(collar_axes) @ N, inverse(collar_axes) @ palm, pronation
            )
            w = weight(t, self.begin, -55.0, self.lip - 0.92, self.end - 0.16)
            a = weight(t, -43.0, -34.0, release + 8.85, release + 9.3)
            q[:, j - 1] = blend(old[:, j - 1], quaternion(collar), w)
            for k, (open_pose, closed_pose) in enumerate(zip(free, press)):
                target = blend(quaternion(open_pose), quaternion(closed_pose), a)
                q[:, j + k] = blend(old[:, j + k], target, w)

        # Temper the reversal as the bend sends the shoulders forward.
        # The hands follow a slightly broader arc than the upper arms.
        use = t > self.lip - 11.0
        tempo = t[use]
        smooth = weight(tempo, self.lip - 9.0, self.lip - 5.0, self.end - 1.63, self.end - 0.06)
        for j in (7, 14):
            for k, radius in enumerate((0.48, 0.65, 0.83)):
                raw = q[use, j + k]
                mean = np.stack([average(tempo, c, radius) for c in raw.T], axis=-1)
                q[use, j + k] = blend(raw, unit(mean), smooth)

    def flight(self, f, sk, p, root, q, info=None):
        # Solve a constant angular momentum for the measured limb motion.
        # The centre of mass follows the ballistic arc, so opening the legs
        # and bringing the shoulders forward moves the hips in response.
        i, j = np.searchsorted(f, [self.launch, self.last])
        assert abs(f[i] - self.launch) < 1.0e-4 and abs(f[j] - self.last) < 1.0e-4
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

    def solve(self, f, sk, p, r, local, pattern=None, info=None):
        """Fit the whole timeline in one pass, conserving free-flight momentum."""
        with np.load(ROOT / "geometry" / "people" / (self.body + ".npz")) as src:
            assert np.max(abs(src["sk"] - sk)) < 1.0e-4
            V, W, F = src["v"].astype(float), src["w"], src["f"]
        # The west rider has a separate, fitted costume. Its persistent
        # offset affects the depth of the seat by several millimetres.
        if pattern is not None:
            V += pattern
        t = f - self.start
        base = (p - self.origin) @ YAW
        raw = quaternion(YAW.T @ matrix(r))
        active = weight(t, self.begin, -54.0, self.lip + 0.08, self.end - 0.31)
        root, q = trunk(t, raw, local, active, self.warm)
        body = matrix(root) @ matrix(q[:, 0])
        out = self.path(t, base)
        smooth = weight(t, self.begin, -54.0, self.lip - 1.31, self.lip)
        out[:, 1] += (average(t, out[:, 1], 0.36, True) - out[:, 1]) * smooth
        z0 = base[:, 2] + (average(t, base[:, 2], 0.36, True) - base[:, 2]) * smooth
        patch = contact_points(V, F, W)
        legs = [self.leg(t, sk, body, V, W, s) for s in (1, -1)]
        use = t > -20.0
        original = out[use, 2].copy()
        ready = weight(t[use], -19.0, -15.0, self.lip + 0.02, self.end - 0.5)
        # Alternate the two constraints, ending on the heels. The soft
        # positive part eases the last centimetre into contact.
        for j in range(4):
            for fit in legs:
                fit(out, q, local)
            if j < 3:
                need = self.seated(t[use], sk, out[use], root[use], q[use], patch, z0[use])
                delta = original - need
                free = np.where(abs(delta) < 0.016, (delta + 0.016) ** 2 / 0.064, np.maximum(0.0, delta))
                out[use, 2] = original + ready * (need + free * ease(t[use], -4.0, -9.0) - original)
        self.arms(t, sk, out, root, q, local)
        out = out @ YAW.T + self.origin
        out[[0, -1]] = p[[0, -1]]
        root = blend(r, quaternion(YAW @ matrix(root)), ((f > self.first) & (f < self.last)).astype(float))
        self.regulate(f, sk, out, root, q)
        out, root, q = self.flight(f, sk, out, root, q, info)
        self.clear_lip(f, sk, out, root, q, patch)
        return out, root, q


def _bake(sc, run):
    body, rig = _objects(sc, run.rider)
    action = rig.animation_data.action
    f = run.timeline()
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
    info = {"actor": run.rider, "frames": (run.first, run.last), "samples": len(f), "exit": run.launch}
    pattern = None
    if run.rider == 449:
        pattern = np.empty((len(body.data.vertices), 3), "f")
        body.data.attributes["Pattern 449"].data.foreach_get("vector", pattern.ravel())
    new, root, q = run.solve(f, sk, p, r, local, pattern, info)
    release = np.searchsorted(f, run.launch)
    assert abs(new[release, 0] - p[release, 0]) < 1.0e-7
    changed = write("location", p, new) + write("rotation_quaternion", r, root)
    for j, path in enumerate(paths):
        diff = q[:, j] - local[:, j]
        diff[:, 1:] = diff[:, 1:] @ rest[j]
        changed += write(path, raw[:, j], raw[:, j] + diff)
    _fit_cloth(body, run)
    action[STAMP] = changed
    action.update_tag()
    rig.update_tag()
    info["channels"] = changed
    return info


# Absolute frames for the upper leg against the fitted waist.
TUCK = {
    83: [
        (1131.45, 0.0),
        (1132.0, 0.14),
        (1132.5, 0.41),
        (1133.0, 0.71),
        (1133.5, 0.88),
        (1134.25, 0.966),
        (1134.65, 0.95),
        (1135.0, 0.87),
        (1135.5, 0.68),
        (1136.0, 0.45),
        (1136.5, 0.19),
        (1136.875, 0.0),
    ],
    449: [
        (1329.915, 0.0),
        (1330.5, 0.15),
        (1331.0, 0.374),
        (1331.5, 0.652),
        (1332.0, 0.832),
        (1332.5, 0.962),
        (1332.95, 1.02),
        (1333.5, 0.85),
        (1334.0, 0.578),
        (1334.5, 0.256),
        (1335.11, 0.0),
    ],
}


def fold_jersey(v, rider):
    s = -1.0 if rider == 83 else 1.0
    x, y, z = v.T
    x = x * s
    # The upper thigh folds against the shirt. The soft fabric and
    # the abdomen compress both sides of their shared crease.
    mid = np.exp(-((x / 0.064) ** 4))
    waist = ease(z, 0.085 - 0.034 * mid, 0.149 - 0.019 * mid) * ease(z, 0.365, 0.206) * ease(y, -0.041, -0.116)
    waist *= np.exp(-(((x - 0.047) / 0.170) ** 4))
    outer = np.exp(-(((x - 0.075) / 0.147) ** 4)) * ease(x, 0.011, 0.032)
    thigh = outer * ease(z, -0.119, -0.192) * ease(z, -0.365, -0.218) * ease(y, -0.032, -0.126)
    return waist[:, None] * np.array([-0.003 * s, 0.035, 0.006]) + thigh[:, None] * np.array(
        [0.003 * s, 0.020, -0.014]
    )


STAMP = "Toboggan • posed channels"


def _fit_tag(rider):
    return f"Waist under load • {rider}"


def _fit_moments(rider):
    knots = TUCK[rider]
    first, last = knots[0][0], knots[-1][0]
    ticks = np.arange(np.floor(first * 8.0) / 8.0, last + 0.125, 0.125)
    gain = key(ticks, knots)[0]
    return [(float(t), float(v)) for t, v in zip(ticks, gain)]


def _fit_cloth(body, run):
    # This small, local compression continues as the torso opens on
    # entry. No wet vertices, joints, trim objects or topology change.
    from handles import morph

    tag = _fit_tag(run.rider)
    mesh = body.data
    assert mesh.users == 1 and tag not in mesh.attributes
    with np.load(ROOT / "geometry" / "people" / (run.body + ".npz")) as data:
        delta = fold_jersey(data["v"].astype(float), run.rider)
    group = morph(body, delta, tag, tag, _fit_moments(run.rider))
    for curve in group.animation_data.action.fcurves:
        for point in curve.keyframe_points:
            point.interpolation = "LINEAR"
        curve.update()


def _objects(sc, rider):
    name, trim = _CAST[rider][:2]
    body, detail = sc.objects[name], sc.objects[trim]
    rig = body.parent
    assert detail.parent == rig and rig.rotation_mode == "QUATERNION"
    assert body.data.users == 1 and rig.animation_data.action.users == 1
    return body, rig


def verify(sc):
    """Check the two private actions and cloth controls without advancing the scene."""
    summary = {}
    for rider in CAST:
        run = Run(rider)
        body, rig = _objects(sc, rider)
        action = rig.animation_data.action
        expected = run.timeline().astype("f")
        channels = {(c.data_path, c.array_index): c for c in action.fcurves}
        paths = [("location", 3), ("rotation_quaternion", 4)]
        for name in _BONES[1:20]:
            bone = rig.pose.bones[name]
            paths.append((bone.path_from_id("rotation_quaternion"), 4))
        count = 0
        for path, n in paths:
            values = []
            for j in range(n):
                c = channels[path, j]
                rows = _rows(c)
                m = (rows[:, 0] >= run.first) & (rows[:, 0] <= run.last)
                assert np.array_equal(rows[m, 0], expected), (rider, path, j)
                values.append(rows[m, 1])
                count += 1
            v = np.stack(values, axis=-1)
            assert np.isfinite(v).all()
            if n == 4:
                assert np.min(np.sum(v[1:] * v[:-1], axis=-1)) > 0.90
            else:
                lip_x = v[np.searchsorted(expected, run.launch), 0]
                # The source curves pass the timber edge within 0.11 mm.
                assert abs(lip_x - run.origin[0] - run.length) < 0.00016
        assert count == int(action[STAMP]) == 83
        tag = _fit_tag(rider)
        attr = body.data.attributes[tag]
        assert attr.domain == "POINT" and attr.data_type == "FLOAT_VECTOR"
        assert len(attr.data) == len(body.data.vertices)
        names = [m.name for m in body.modifiers]
        armature = next(i for i, m in enumerate(body.modifiers) if m.type == "ARMATURE")
        mod = body.modifiers[tag]
        assert names.index(tag) < armature and mod.show_render
        gain = mod.node_group.animation_data.action.fcurves
        assert len(gain) == 1
        actual = _rows(gain[0])
        assert np.allclose(actual, _fit_moments(rider), rtol=0.0, atol=1.0e-6)
        summary[rider] = {
            "channels": count,
            "samples": len(expected),
            "frames": (run.first, run.last),
            "release": run.launch,
            "cloth": (float(actual[0, 0]), float(actual[-1, 0])),
        }
    return summary


def apply(sc):
    """Fit both existing riders and their costumes once."""
    for rider in CAST:
        body = sc.objects[_CAST[rider][0]]
        motion = body.parent.animation_data
        print('Chute source',body.name,body.data.name,body.data.users,motion.action.name,motion.action.users,flush=True)
        if body.data.users > 1:
            # This version shares base bodies between wearers. Only the
            # rider needs a rest-shape delta for the compression under load.
            body.data = body.data.copy()
            body.data.use_fake_user = False
        if motion.action.users > 1:
            motion.action = motion.action.copy()
            motion.action.use_fake_user = False
        _, rig = _objects(sc, rider)
        if STAMP in rig.animation_data.action:
            continue
        run = Run(rider)
        info = _bake(sc, run)
        print("Toboggan", info, flush=True)
    return verify(sc)
