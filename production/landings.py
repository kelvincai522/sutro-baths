"""Two swimmers below the north gallery. Fit once to the packed SURF scene.

The bather behind the west ladder slips to his left to see the slide. Across
the tank another catches a rung for a short rest, then pushes away. All poses
are in metres and the camera's original 24 fps clock. The existing sculling
table carries their moving wakes, without a cache, extra objects or handlers.
"""
import numpy as np

import shallows
from slowpull import PARENTS, X, Y, Z, basis, blend, inverse, line, matrix, move, quaternion, unit, xyz
from toboggan import _BONES, _ease, _rows, _through

FIRST, LAST = 653, 777
NUMBERS = (226, 233)
NAMES = {n: f'Treading water  ·  {n}' for n in NUMBERS}


def _ray(m, p):
    v = move(inverse(m), p)
    x, y, z = v.T
    return np.rad2deg(np.arctan2(x, -y)), np.rad2deg(np.arctan2(z, np.hypot(x, y)))


def _pose(sk, pos, root, q):
    """Absolute joint origins and frame rotations in tank coordinates."""
    r = matrix(q)
    p = np.zeros((*r.shape[:2], 3))
    p[:, 0] = pos
    r[:, 0] = matrix(root) @ r[:, 0]
    for j, i in enumerate(PARENTS[1:], 1):
        p[:, j] = p[:, i] + move(r[:, i], sk[j, 0] - sk[i, 0])
        r[:, j] = r[:, i] @ r[:, j]
    return p, r


def _watermarks(sk, p, r):
    """Same landmarks as shallows.contact, also used for the original wake."""
    out = np.zeros((len(p), 16, 3))
    out[:, 0] = p[:, 0]
    out[:, 1] = p[:, 3] + move(r[:, 3], [0., -.066, .089])
    size = sk[5, 0, 2] / .632
    out[:, 2] = p[:, 5] + move(r[:, 5], np.array([0., -.037, .009]) * size)
    out[:, 13] = p[:, 4]
    for i, j in enumerate((7, 14)):
        for a, b in ((3, j), (5, j+1), (9, j+4), (14, j+2)):
            out[:, a+i] = p[:, b]
        for a, b, length in ((7, j+2, .84), (11, j+5, 1.02)):
            out[:, a+i] = p[:, b] + move(r[:, b], (sk[b, 1]-sk[b, 0])*length)
    return out


def _west(f):
    # Back off first. Kick sideways as the other bather takes the rung,
    # letting the submerged fingers clear the rail before drifting back.
    x, y, yaw, pitch, bank, lean, twist, tilt = _through(f, [
        (653, 4.815, 81.937,    7, 20,  2, -4, -2,   1),
        (660, 4.864, 82.009,   13, 14,  5, -6,  4,  -2),
        (666, 4.869, 82.094,   22, 10,  2, -6,  9,  -4),
        (675, 4.902, 82.081,   31, 12, -3, -5, 11,   1),
        (683, 5.021, 81.989,   34, 15, -4, -8, 12,   2),
        (690, 5.189, 81.877,   38, 12, -1, -9, 16,   5),
        (698, 5.313, 81.796,   41,  8,  3, -8,  9,   4),
        (708, 5.363, 81.753,   36, 11,  5, -8,  8,  -4),
        (718, 5.325, 81.771,   29, 14, -1, -6,  4,   2),
        (731, 5.253, 81.865,   13, 13, -4, -7, -4,   4),
        (744, 5.117, 81.974,   -8,  8, -2, -5, -7,   2),
        (757, 4.930, 82.014,  -12, 16,  1, -7, -2,   1),
        (768, 4.795, 81.967,   -8, 11,  4, -4,  2,  -2),
        (777, 4.745, 81.934,   -4, 15, -2, -5,  3,   0),
    ])
    # Intake follows the downward drive of the palms. The mouth skims low
    # twice between breaths and never opens on the downbeat.
    mouth, jaw, cant = _through(f, [
        (653, .113, 1.3,  1.2), (662, .054, .5, -2.1), (668, .098, 2.4, -4.3),
        (673, .137, 5.3, -3.4), (677, .117, 3.4, -2.1), (684, .065, .8, 2.4),
        (689, .077,  .4,  4.1), (695, .106, 1.1, 2.5), (701, .145, 5.1, -2.2),
        (706, .123, 2.7, -3.9), (713, .075,  .3,-1.6), (719, .064, .4, 1.2),
        (729, .119, 4.0,  4.2), (738, .072, 1.3, 1.5),
        (747, .051,  .4, -2.3), (754, .089, .9, -3.6), (761, .108, 3.1, -.3),
        (769, .066,  .4,  1.2), (777, .077, .5,  .0),
    ])
    # Keep an eye on the closer pair, then pick up the descending rider.
    gaze = [
        (653,  7.43, 74.7, .18), (662, 6.53, 78.8, .19), (671, 6.53, 78.8, .16),
        (680, 11.73, 81.1, 5.75), (689, 11.74, 80.8, 5.57),
        (699, 11.75, 79.9, 4.84), (710, 11.73, 78.1, 3.03),
        (719, 11.71, 75.8, 1.16), (729, 11.81, 72.1, .52),
        (735, 11.76, 70.8, .22), (749, 4.55, 77.2, .18),
        (763,  3.51, 74.5, .11), (777, 3.44, 74.0, .25)
    ]
    phase = _through(f, [(641, -.55), (654, -.16), (667, .32), (681, .69),
                          (691, 1.06), (709, 1.53), (729, 2.01), (745, 2.52),
                          (760, 2.94), (778, 3.48), (789, 3.84)])[0]
    return (x, y, yaw, pitch, bank, lean, twist, tilt, mouth, jaw, cant, gaze, phase)


def _east(f):
    # Scull back in an arc and catch the first rung above the water.
    # With the weight on the right palm the free arm can work more slowly.
    x, y, yaw, pitch, bank, lean, twist, tilt = _through(f, [
        (653, 18.526, 80.703, -61, 13, -4, -6, -4,  1),
        (659, 18.596, 80.656, -66, 12, -2, -7, -8,  3),
        (667, 18.804, 80.647, -81,  8,  1, -6,-17,  5),
        (675, 18.975, 80.687, -93,  8,  5, -3,-16,  1),
        (683, 19.085, 80.728, -97, 10,  4, -5,-10, -1),
        (692, 19.123, 80.755, -89, 13,  2, -6, -7,  2),
        (702, 19.137, 80.734, -84, 10,  4, -7, -5,  3),
        (713, 19.109, 80.707, -81, 11,  7, -6, -2,  1),
        (725, 19.084, 80.714, -80, 13,  5, -6,  4,  1),
        (736, 19.068, 80.708, -78, 14,  2, -6,  7,  2),
        (744, 18.989, 80.643, -76, 19, -2, -9, 10,  4),
        (752, 18.835, 80.606, -70, 21, -4, -9, 13,  0),
        (760, 18.695, 80.616, -64, 17, -1, -7,  5, -3),
        (768, 18.609, 80.677, -57, 10,  3, -6,  3, -4),
        (777, 18.546, 80.737, -63, 13,  4, -7,  4, -2),
    ])
    mouth, jaw, cant = _through(f, [
        (653, .045, .7,  3.1), (658, .062, .5,  2.1), (663, .091, 3.7, -.1),
        (669, .064, .7, -2.4), (677, .118, .4, -4.7), (683, .186, 1.4, -3.6),
        (691, .197, 4.7,  2.8), (697, .182, 2.4,  4.1), (706, .169, 1.4,  1.9),
        (716, .151, 2.7, -.3), (728, .131, 1.6, -3.1), (736, .156, 3.2, -2.6),
        (742, .129, 1.1, -.5), (748, .058, .3,  2.5), (756, .089, 1.2,  4.6),
        (763, .118, 3.9,  1.6), (770, .062, .6, -.7), (777, .081,  .9,  1.2),
    ])
    gaze = [
        (653, 14.3, 74.5, .2), (659, 15.2, 77.9, .2),
        (670, 18.61, 81.22, .24), (679, 18.67, 81.22, .28),
        (688, 11.68, 80.8, 5.72), (697, 11.74, 80.1, 5.08),
        (706, 11.77, 78.9, 3.92), (714, 11.7, 77.2, 2.29),
        (722, 11.73, 74.43, .9), (732, 11.76, 71.3, .32),
        (742, 11.58, 69.81, .2), (750, 11.52, 69.66, .2),
        (761, 15.71, 73.42, .19), (777, 14.1, 76.8, .26)
    ]
    phase = _through(f, [(642, -.39), (654, .04), (665, .48), (678, .98),
                          (693, 1.34), (709, 1.64), (728, 2.01), (742, 2.39),
                          (756, 2.91), (769, 3.28), (790, 3.9)])[0]
    return (x, y, yaw, pitch, bank, lean, twist, tilt, mouth, jaw, cant, gaze, phase)


def _gaze(f, pose, point, gaze, cant, jaw, size, mouth, k):
    """Track in chest coordinates, with a shorter lead for the eyes."""
    joint = point(4)
    estimated_eye = joint + move(pose[:, 3], [0., -.106*size, .134*size])
    # Interpolate a direction for the gaze transfer, since a line between
    # the rung and the rider passes very close to the swimmer's face.
    if k == 233:
        cues = [(653, -61, 4), (659, -55, 2), (665, -108, 1), (673, -174, 15),
                (678, -165, 11), (688, -95, 34), (693, -90, 36)]
        follow = _ease(f, 687., 693.)
    else:
        cues = [(653, 12, 1), (664, 25, .5), (669, 26, 1),
                (676, 58, 27), (681, 84, 39), (687, 82, 40)]
        follow = _ease(f, 681., 687.)
    def focus(at):
        az, pitch = _through(at, cues)
        ray = move(Z(az) @ X(-pitch), [0., -1., 0.])
        far = unit(np.column_stack(_through(at, gaze)) - estimated_eye)
        return estimated_eye + 6. * (ray+(far-ray)*follow[:, None])
    goal = focus(f-1.75)
    eyes = focus(f+.25)
    if k == 233:
        # A brief near fixation as the fingers come over the crossbar.
        w = line(f, 670., 674., 678., 682.)[:, None]
        near = RUNG-estimated_eye
        far = eyes-estimated_eye
        scale = (1.-w)/6.+w/np.linalg.norm(near, axis=1)[:, None]
        eyes = estimated_eye+unit((1.-w)*unit(far)+w*unit(near))/scale
    turn, rise = _ray(pose[:, 3], goal-estimated_eye)
    # The thorax and neck share the upward sightline. Don't rotate the
    # chin all the way up with the eyes as the swimmer goes over the lip.
    turn = np.clip(turn*.798, -53., 53.)
    rise = np.clip(rise*.809 + 2.2, -29., 36.)
    for j, a, b in ((4, .43, .46), (5, .57, .54)):
        pose[:, j] = pose[:, j-1] @ Z(a*turn) @ X(-a*rise) @ Y(b*cant)
    head = point(5)
    change = mouth-(head+move(pose[:, 5], np.array([0., -.124, .013])*size))[:, 2]
    if k == 233:
        # The rung stays at the same height as the shoulders come up.
        eyes[:, 2] -= w[:, 0]*change
    pose[:, 20] = pose[:, 5] @ X(jaw)
    for j in (23, 24):
        h, v = _ray(pose[:, 5], eyes-point(j))
        pose[:, j] = pose[:, 5] @ Z(np.clip(h, -18., 18.)) @ X(-np.clip(v, -14., 14.))
    when = (674.5, 711.5, 740.7) if k==226 else (657.3, 683.1, 734.6)
    lid = np.maximum.reduce([line(f, t-1.95, t, t+.42, t+3.16) for t in when])
    squeeze = .15 + .16*_ease(rise, 12., 34.)
    for j, a in ((21, 24.7), (22, -8.9)):
        pose[:, j] = pose[:, 5] @ X(a*np.maximum(lid, squeeze))
    return change


def _legs(pose, sk, phase, k, f):
    for j, s in ((10, 1.), (17, -1.)):
        u, v = sk[j:j+2, 1] - sk[j:j+2, 0]
        a = inverse(basis(u, [0., -1., 0.]))
        b = inverse(basis(v, [0., -1., 0.]))
        rest = line(f, 677., 693., 728., 745.) if k==233 else 0.
        drive = 1.-.56*rest
        w = (phase + (.016 if s > 0. else .481)) * 2.*np.pi
        lift = 39. + (21.*np.cos(w-.61) + 3.*np.cos(2.*w))*drive - 14.*rest
        flex = 71. + 32.*np.sin(w-.47)*drive - 24.*rest
        spread = 17. + 9.*np.sin(w+.21)*drive - 4.*rest
        twist = 17. + 7.*np.sin(w-.45)*drive
        thigh = pose[:, 0] @ Y(-s*spread) @ X(-lift) @ Z(s*twist)
        pose[:, j] = thigh @ a
        pose[:, j+1] = thigh @ X(flex) @ b
        # Retain the existing anatomical ankle flexion under the water.


def _arm_axes(sk, j):
    u, v, hand = sk[j:j+3, 1] - sk[j:j+3, 0]
    a = inverse(basis(u, v))
    b = X(np.rad2deg(np.arccos(unit(u) @ unit(v)))) @ a
    h = inverse(basis(hand, -a[1]))
    return np.linalg.norm(u), np.linalg.norm(v), a, b, h


def _arm(sk, j, s, shoulder, wrist, pole, spin, flex, tilt):
    upper, fore, a, b, h = _arm_axes(sk, j)
    d = wrist-shoulder
    axis = unit(d)
    out = unit(pole-axis*np.sum(pole*axis, axis=1)[:, None])
    length = np.clip(np.linalg.norm(d, axis=1), .12, upper+fore-.0027)
    x = (length**2 + upper**2 - fore**2)/(2.*length)
    e = axis*x[:, None] + out*np.sqrt(upper**2-x**2)[:, None]
    v = axis*length[:, None] - e
    base = basis(v, -e)
    return (basis(e, v) @ a, base @ Z(.38*s*spin) @ b,
            base @ Z(s*spin) @ X(-flex) @ Y(s*tilt) @ h)


def _scull(f, k, s, phase, heading):
    rest = line(f, 681., 694., 728., 744.) if k==233 else 0.
    w = 2.*np.pi*phase + (.41 if s>0. else -.71)
    if k==226:
        # Push to the side early, then close up for the turn toward the slide.
        w += .28*np.sin((f-653.)*.124 + s)
        drive = line(f, 655., 663., 674., 689.) if s<0. else line(f, 665., 671., 683., 697.)
    else:
        w += .49*np.sin((f-661.)*.097 - s)
        drive = line(f, 654., 661., 673., 684.) + line(f, 731., 740., 750., 764.)
    q, c = np.sin(w), np.cos(w)
    lift = 3.7 + 2.6*c + 2.7*drive
    shrug = 5.3 - 2.4*q + 4.8*drive
    side = .164 + .127*q + .032*drive - .044*rest
    push = .25 - .117*q + .055*drive + .013*np.cos(2.*w)
    if k == 226 and s < 0.:
        # Fold the submerged hand back as it passes the far upright.
        push -= .062*line(f, 661., 669., 673., 682.)
    height = -.067 + .052*np.cos(2.*w-.83) + .054*drive*c - .054*rest
    offset = move(heading, xyz(s*side, -push, height))
    pole = move(heading, xyz(.816*s, .64+.12*q, -.53-.28*drive))
    return lift, shrug, offset, pole, -68.+27.*q, -10.+15.*c, 4.*q


def _target(k, f, sk):
    x, y, yaw, pitch, bank, lean, twist, tilt, mouth, jaw, cant, gaze, phase = (
        _west(f) if k==226 else _east(f))
    size = sk[5, 0, 2]/.632
    pos = xyz(x, y, mouth - .635*size)
    origins = np.zeros((len(f), len(sk), 3))
    origins[:, 0] = pos
    pose = np.broadcast_to(np.eye(3), (*origins.shape[:2], 3, 3)).copy()
    pose[:, 0] = Z(yaw) @ X(pitch) @ Y(bank)
    def point(j):
        i = PARENTS[j]
        origins[:, j] = origins[:, i] + move(pose[:, i], sk[j, 0]-sk[i, 0])
        return origins[:, j]
    for j, a, b in ((1, .37, .23), (2, .36, .39), (3, .27, .38)):
        pose[:, j] = pose[:, j-1] @ X(a*lean) @ Z(b*twist) @ Y(a*tilt)
        point(j)
    change = _gaze(f, pose, point, gaze, cant, jaw, size, mouth, k)
    pos[:, 2] += change
    origins[:, :, 2] += change[:, None]
    _legs(pose, sk, phase, k, f)
    heading = Z(yaw + twist)
    for j, s in ((7, 1.), (14, -1.)):
        lift, shrug, offset, pole, spin, flex, tip = _scull(f, k, s, phase, heading)
        catch = line(f, 657., 671., 741., 757.) if (k==233 and s<0.) else np.zeros_like(f)
        lift += (19.1-lift)*catch
        shrug += (10.7-shrug)*catch
        pose[:, j-1] = pose[:, 3] @ Z(-s*shrug) @ Y(-s*lift)
        point(j-1)
        shoulder = point(j)
        wrist = shoulder+offset
        if catch.any():
            wrist, pole, spin, flex, tip = _reach(f, catch, wrist, pole, spin, flex, tip)
        U, B, H = _arm(sk, j, s, shoulder, wrist, pole, spin, flex, tip)
        if catch.any():
            H = _plant(f, H, B)
        pose[:, j:j+3] = np.stack((U, B, H), axis=1)
    local = inverse(pose[:, PARENTS]) @ pose
    return pos, pose[:, 0], local


def swim(k, f, sk, p, root, q):
    new, r, target = _target(k, f, sk)
    weight = line(f, FIRST, 664., 760., LAST)
    part = np.broadcast_to(weight[:, None], q.shape[:2]).copy()
    part[:, (0, 12, 19)] = 0.
    part[:, (4, 5, 23, 24)] = line(f, FIRST, 662., 763., LAST)[:, None]
    part[:, 10:12] = part[:, 17:19] = line(f, FIRST, 670., 758., LAST)[:, None]
    loc = p + (new-p)*weight[:, None]
    local = blend(q, target, part)
    if k == 226:
        # Swing the left hand wide of the second upright while returning.
        a = line(f, 760., 767., 772., LAST)
        d = np.maximum(0., LAST-f)
        brush = d*np.maximum(0., 1.-d/8.)**2
        lift = Z(14.*a+3.4*brush) @ matrix(local[:, 7])
        turn = X(5.*brush) @ Z(5.5*brush) @ matrix(local[:, 9])
        local[:, 7] = blend(local[:, 7], lift, (a > 0.).astype(float))
        local[:, 9] = blend(local[:, 9], turn, (brush > 0.).astype(float))
    return loc, blend(root, r, weight), local


# The fitted right hand of 233 in bind-space coordinates. Columns point
# toward the middle fingertip, toward the little finger and into the palm.
PALM = np.array([[-.30701071, -.63814667, .70605470],
                 [-.67641838,  .66819235, .30980183],
                 [-.66947935, -.38247590,-.63679634]])
RUNG = np.array([18.717, 81.204, .282])
FLAT = X(46.) @ np.array([[0., 1., 0.], [1., 0., 0.], [0., 0., -1.]])
BEND = .097
RADIUS = .035
GRIP = RUNG - BEND*FLAT[:, 0] - RADIUS*FLAT[:, 2]


def _reach(f, w, wrist, pole, spin, flex, tip):
    # The fingers clear the rail before the elbow drops and the bather
    # settles. Lift the hand once more before turning away from the ladder.
    reach = np.column_stack(_through(f, [
        (657, 18.022, 80.811, -.204),
        (664, 18.219, 80.907, -.154),
        (670, 18.405, 80.984,  .012),
        (675, 18.593, 80.986,  .182),
        (680, 18.694, 81.037,  .273),
        (685, *GRIP),
        (733, *GRIP),
        (737, 18.657, 81.027,  .289),
        (742, 18.482, 80.955,  .173),
        (747, 18.316, 80.916,  .036),
        (753, 18.193, 80.860, -.149),
    ]))
    guide = np.array([.075, .278, -1.])
    return (wrist + w[:, None]*(reach-wrist), pole+w[:, None]*(guide-pole),
            spin+w*(-89.-spin), flex+w*(-7.-flex), tip*(1.-w))


def _plant(f, H, B):
    # Preserve a continuous twist in the forearm as the wrist comes to
    # rest. During the hold the wrist and palm are fixed in world space.
    amount = line(f, 670., 682., 735., 746.)
    unit_hand = quaternion(inverse(B) @ H)
    goal = inverse(B) @ FLAT @ PALM.T
    return B @ matrix(blend(unit_hand, goal, amount))


def _finger_fit(v, sk):
    """Three bind-space corrections for the one-bone right hand of 233."""
    s, u, n = ((v-sk[16, 0]) @ PALM).T
    mask = _ease(s, .019, .060) * _ease(s, .216, .207)
    mask *= _ease(abs(n), .052, .043) * _ease(abs(u), .131, .116)
    thumb = _ease(-u, .048, .082)

    # The four pads of this hand sit at different heights in its relaxed
    # pose. Take out some of that curvature before bending around the rail.
    pads = _through(s, [
        (.061, .017, .010, .015, .017), (.077, .002, .005, .011, .015),
        (.095,-.002, .002, .009, .011), (.108,-.005, .000, .005, .007),
        (.122,-.009,-.003, .000, .010), (.136,-.008,-.005, .000, .017),
        (.149,-.005,-.003, .003, .021), (.162,-.002, .000, .007, .021),
        (.175, .001, .003, .011, .021), (.189, .003, .005, .012, .021),
        (.200, .003, .007, .012, .021)])
    surface = pads[0]
    for i, (a, b) in enumerate(((-.031, -.018), (-.002, .009), (.019, .035))):
        surface = surface + _ease(u, a, b)*(pads[i+1]-surface)
    flat = .0125 + .875*(n-surface)
    limit = RADIUS-.02315
    flat = limit-.0012*np.logaddexp(0., (limit-flat)/.0012)
    flatten = (flat-n)*_ease(s, .052, .089)

    def oppose(angle):
        a = angle*_ease(s, .016, .065)
        return xyz((np.cos(a)*s-np.sin(a)*n-s)*thumb,
                   .030*_ease(-u, .030, .096), (np.sin(a)*s+np.cos(a)*n-n)*thumb)

    def curl(amount):
        centre = RADIUS+.038*(1.-amount)/amount
        radius = centre-n-flatten*amount
        arc = np.maximum(0., s-BEND)*amount/.038
        dx = radius*np.sin(arc)-np.maximum(0., s-BEND)
        dz = centre-radius*np.cos(arc)-n
        return xyz(dx, 0., dz)*(1.-thumb)[:, None]

    # The thumb passes underneath first. The fingers curl over the top,
    # retaining their length at half flexion, then the thumb squeezes in.
    first = oppose(.63)
    last = curl(1.)+oppose(.49)-first
    half = curl(.5)+oppose(.56)-first-.5*last
    return (np.stack([first, last, half])*mask[:, None]) @ PALM.T


def _shoulder_fit(body, rest, sk, q):
    """Ease the underarm fold where the hand takes weight on the rung."""
    from swanfall import deltoid, jersey, nearby, pose, shoulder_mask, skin_transforms

    me = body.data
    tri = np.empty((len(me.polygons), 3), 'i')
    mat = np.empty(len(tri), 'i')
    me.polygons.foreach_get('vertices', tri.ravel())
    me.polygons.foreach_get('material_index', mat)
    assert tuple(g.name for g in body.vertex_groups) == _BONES
    weights = np.zeros((len(rest), len(_BONES)))
    for i, vertex in enumerate(me.vertices):
        for group in vertex.groups:
            weights[i, group.group] = group.weight

    # The same relaxed shoulder used on the high dive. Project the shirt,
    # braid and transfer from the skin, keeping the two sides of a seam
    # together. Only the right side needs help for this short hold.
    skin = tri[mat == 0]
    cloth = np.unique(tri[mat >= 6])
    mask = shoulder_mask(rest)
    cloth = cloth[mask[cloth] > .0001]
    ids = np.unique(skin)
    ids = ids[mask[ids] > .0001]
    index, w = nearby(rest[ids], rest[cloth])
    anchors = ids[index]
    points, axes = pose(sk, q[None])
    points, axes = points[0], axes[0]
    r, t = skin_transforms(sk, points, axes, weights)
    v = move(r, rest)+t
    correction = deltoid(sk, v, rest, skin, mask)
    relax = (correction[anchors]*w[..., None]).sum(1)
    follow = move(r[anchors], rest[cloth, None])+t[anchors]+correction[anchors]
    fit = ((follow-v[cloth, None])*w[..., None]).sum(1)
    correction[cloth] = (.70*relax+.18*fit)*mask[cloth, None]
    correction += jersey(rest, cloth, skin, v+correction, axes[3])
    correction[rest[:, 0] >= 0.] = 0.
    assert np.max(abs(correction)) < .055
    return move(inverse(r), correction)


HOLD = 'Landing • right arm 233'
FIELDS = ('Thumb 233', 'Grip 233', 'Finger arc 233', 'Deltoid 233')


def _fingers(body, sk, hold):
    """Only this body reads the corrections on its shared study."""
    me = body.data
    v = np.empty((len(me.vertices), 3), 'f')
    me.vertices.foreach_get('co', v.ravel())
    shoulder = _shoulder_fit(body, v.astype(float), sk, hold)
    for name, delta in zip(FIELDS, (*_finger_fit(v, sk), shoulder)):
        assert name not in me.attributes
        field = me.attributes.new(name, 'FLOAT_VECTOR', 'POINT')
        field.data.foreach_set('vector', delta.astype('f').ravel())
    me.update()

    g = shallows.Graph()
    g.tree.name = HOLD
    geo = g.node('NodeGroupInput', -930, 418).outputs[0]
    frame = g.node('GeometryNodeInputSceneTime', -935, -47).outputs['Frame']

    def press(y, a, b, c, d):
        def ramp(lo, hi, z):
            return g.call('ShaderNodeMapRange', -728, z, {0: frame, 1: lo, 2: hi},
                          interpolation_type='SMOOTHSTEP', clamp=True)
        return g.math('MULTIPLY', -467, y, ramp(a, b, y), ramp(d, c, y-298))

    thumb = press(106, 677., 682., 736., 741.)
    close = press(-511, 682., 687., 731., 735.)
    arch = g.math('MULTIPLY_ADD', -242, -550, close, -4., 4.)
    arc = g.math('MULTIPLY', -7, -574, close, arch)
    load = press(-1124, 661., 673., 742., 755.)
    for i, (name, weight) in enumerate(zip(FIELDS, (thumb, close, arc, load))):
        y = 111-298*i
        vector = g.attr(name, 204, y, 'FLOAT_VECTOR')
        part = g.vec('SCALE', 411, y, vector, weight)
        offset = part if i == 0 else g.vec('ADD', 457+202*i, y+203, offset, part)
    moved = g.call('GeometryNodeSetPosition', 1092, 281, {'Geometry': geo, 'Offset': offset},
                   'Close around the first exposed rung')
    active = g.math('GREATER_THAN', 1090, 583, load, 0.)
    result = g.switch(1310, 421, active, moved, geo, 'GEOMETRY')
    g.set(g.node('NodeGroupOutput', 1522, 421), 0, result)
    assert all(link.is_valid for link in g.tree.links)
    mod = body.modifiers.new(HOLD, 'NODES')
    mod.node_group = g.tree
    body.modifiers.move(len(body.modifiers)-1, 0)
    assert body.modifiers[0] == mod


def _replace(curve, frames, value):
    import bpy
    old = _rows(curve)
    rows = np.vstack([old[old[:, 0] < FIRST], np.column_stack([frames, value]),
                      old[old[:, 0] > LAST]]).astype('f')
    assert np.all(np.isfinite(rows)) and (np.diff(rows[:, 0]) > .011).all()
    linear = bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    keys = curve.keyframe_points
    keys.clear()
    keys.add(len(rows))
    keys.foreach_set('co', rows.ravel())
    keys.foreach_set('interpolation', np.full(len(keys), linear, 'i'))
    curve.update()
    assert len(keys) == len(rows)


LEAD = 620


def _cushion(f, values):
    """Round the linear four-frame corners under the two transitions."""
    out = values.copy()
    cuts = np.r_[FIRST+np.arange(0, 20, 4), LAST-np.arange(0, 24, 4)]
    times = cuts[:, None]+[-1., 0., 1.]
    idx = np.searchsorted(f, times)
    assert np.array_equal(f[idx], times)
    bends = np.diff(values[idx], n=2, axis=1)[:, 0]
    for t, bend in zip(cuts, bends):
        if t in (FIRST, LAST):
            # Match the entering or departing velocity on the protected
            # side. Keep the actual position of the boundary key unchanged.
            dt = np.maximum(0., f-FIRST if t == FIRST else LAST-f)
            weight = -dt*np.maximum(0., 1.-dt/4.8)**2
        else:
            weight = .5*np.maximum(0., 1.-abs(f-t)*.5)**2
        out += weight.reshape((-1,)+(1,)*(values.ndim-1))*bend
    return out


def _swimmer(body, k):
    rig = body.parent
    assert rig.rotation_mode == 'QUATERNION'
    action = rig.animation_data.action
    assert action.users == 1
    channels = {}
    for c in action.fcurves:
        channels.setdefault(c.data_path, []).append(c)
    # Keep a short unedited lead-in to build the incoming water state.
    f = np.r_[np.arange(LEAD+1, FIRST), np.arange(FIRST, LAST+.01, .25), LAST+1., LAST+2.]
    inside = (f >= FIRST) & (f <= LAST)
    whole = f == np.floor(f)

    def read(path, prop):
        if path not in channels:
            return np.tile(np.array(prop), (len(f), 1))
        curves = sorted(channels[path], key=lambda c: c.array_index)
        assert len(curves) == len(prop) and all(not c.modifiers for c in curves)
        return np.stack([np.interp(f, *_rows(c).T) for c in curves], axis=1)

    def write(path, before, after):
        if np.max(abs(after-before)) < 1.e-7:
            return 0
        assert np.array_equal(before[(f <= FIRST) | (f >= LAST)], after[(f <= FIRST) | (f >= LAST)])
        if after.shape[1] == 4:
            assert np.min(np.sum(after[1:]*after[:-1], axis=1)) > .90, path
        # Leave the two dormant eyelid axes alone. Their sparse source
        # keys span the boundaries and already carry the correct rotation.
        changed = np.max(abs(after-before), axis=0) > 1.e-12
        for c in channels[path]:
            if changed[c.array_index]:
                _replace(c, f[inside], after[inside, c.array_index])
        return int(changed.sum())

    p = read('location', rig.location)
    root = read('rotation_quaternion', rig.rotation_quaternion)
    bones = [rig.pose.bones[name] for name in _BONES]
    paths = [b.path_from_id('rotation_quaternion') for b in bones]
    sk = np.array([[tuple(b.bone.head_local), tuple(b.bone.tail_local)] for b in bones])
    rest = np.stack([np.array(b.bone.matrix_local.to_3x3()) for b in bones])
    raw = np.stack([read(path, b.rotation_quaternion) for path, b in zip(paths, bones)], axis=1)
    local = raw.copy()
    local[:, :, 1:] = np.einsum('tjk,jik->tji', raw[:, :, 1:], rest)
    loc, r, q = swim(k, f, sk, _cushion(f, p), _cushion(f, root), _cushion(f, local))
    n = write('location', p, loc)+write('rotation_quaternion', root, r)
    for j, path in enumerate(paths):
        delta = q[:, j]-local[:, j]
        delta[:, 1:] = delta[:, 1:] @ rest[j]
        n += write(path, raw[:, j], raw[:, j]+delta)
    if k == 233:
        _fingers(body, sk, q[np.searchsorted(f, 710.)])
    action.update_tag()
    rig.update_tag()
    before = _watermarks(sk, *_pose(sk, p[whole], root[whole], local[whole]))
    after = _watermarks(sk, *_pose(sk, loc[whole], r[whole], q[whole]))
    return n, before, after


class _Releases(shallows.ShortWaves):
    def lift(self, f, source, hand, side, p, v, effort, energy):
        # A resting hand and a clear shoulder no longer seed wavelets.
        wet = _ease(p[2], .077 if source else .101, .020)
        if wet > .02:
            super().lift(f, source, hand, side, p, v, effort*wet, energy*wet)


class _Landing(shallows.Patch):
    def __init__(self, number, before, after, x, y):
        self.old = .55*before[:, 1, :2]+.45*before[:, 13, :2]
        window = (FIRST-LEAD, 665-LEAD, 760-LEAD, LAST-LEAD)
        # The extra rows are only the margin of the FFT. The entire active
        # footprint is on the original upper surface inside the north wall.
        yy = np.r_[y, y[-1]+np.arange(1, 50)*(y[-1]-y[0])/(len(y)-1)]
        super().__init__(number, window, {number: after, 252: None}, x, yy)
        self.stride = 1
        self.shear = _Releases(number)

    def screen(self, f, p):
        # Suppress the original wake where each bather used to be as well
        # as generating the new wake under the advancing shoulders.
        a = super().screen(f, p)
        x, y = self.old[f-1]
        r2 = ((self.x-x)/.786)**2 + ((self.y[:, None]-y)/.756)**2
        old = _ease(r2, 1., .38)*line(f, self.start, self.full, self.fade, self.stop)
        return np.maximum(a, old)


def _grid(vertices):
    nx = int(np.flatnonzero(vertices[:, 1] != vertices[0, 1])[0])
    ny = int(np.flatnonzero(vertices[::nx, 0] != vertices[0, 0])[0])
    return vertices[:nx, 0].astype(float), vertices[:nx*ny:nx, 1].astype(float)


def _wet(me, x, y, tracks, buf):
    """Measure immersion against the actual long-wave triangles."""
    samples = np.concatenate([tracks[k][1] for k in NUMBERS], axis=1)
    nx, ny = len(x), len(y)
    pitch = [(x[-1]-x[0])/(nx-1), (y[-1]-y[0])/(ny-1)]
    uv = (samples[:, :, :2]-[x[0], y[0]])/pitch
    ij = np.floor(uv).astype('i')
    s, t = np.moveaxis(uv-ij, -1, 0)
    j = ij[:, :, 0]+nx*ij[:, :, 1]
    assert j.min() > 0 and j.max()+1+nx < nx*ny
    weights = (1.-np.maximum(s, t), np.minimum(s, t),
               np.maximum(s-t, 0.), np.maximum(t-s, 0.))
    keys = me.shape_keys
    times = range(LEAD+1, LEAD+len(samples)+1)
    assert len(keys.key_blocks) == 19
    for key in keys.key_blocks[1:]:
        key.data.foreach_get('co', buf.ravel())
        c = keys.animation_data.action.fcurves.find(key.path_from_id('value'))
        z = sum(w*buf[j+d, 2] for w, d in zip(weights, (0, nx+1, 1, nx)))
        samples[:, :, 2] -= z*np.array([c.evaluate(f) for f in times])[:, None]
    for k, wet in zip(NUMBERS, np.split(samples, len(NUMBERS), axis=1)):
        tracks[k] = (tracks[k][0], wet)


def _bake(x, y, tracks):
    records = []
    for k in NUMBERS:
        patch = _Landing(k, *tracks[k], x, y)
        records.extend(patch.run())
    rows = np.unique(np.concatenate([r for r, _, _ in records]))
    assert rows.max() < len(x)*len(y)
    wave = np.zeros((LAST-FIRST+1, len(rows), 3), 'f')
    for idx, t, fields in records:
        wave[t+LEAD+1-FIRST, np.searchsorted(rows, idx)] = fields
    use = (wave[::2, :, 1] > 0.).any(axis=0)
    return rows[use], wave[:, use]


def _compact(wave, capacity):
    """Use 24 samples/s at the sharpest crests, 12 in quieter water."""
    # Measure the error of the existing Shallows interpolation at each
    # unstored frame. Tiny edge ripples need far fewer keys than a wet hand.
    half = wave[::2]
    mid = .5*(half[:-1]+half[1:])
    h = half[:, :, 0]
    bend = h[:-1]+h[1:]-np.r_[h[:1], h[:-2]]-np.r_[h[2:], h[-1:]]
    mid[:, :, 0] += .09875*bend*np.minimum(1., 3.42*mid[:, :, 1])
    err = (mid-wave[1::2])*[1., .023, .057]

    # An explicit neutral sample at each end keeps the two appearances
    # of the modifier independent when the animated time is clamped.
    def span(fields):
        mask = fields[:, :, 1] > 0.
        begin = np.argmax(mask, axis=0)-1
        end = len(fields)-np.argmax(mask[::-1], axis=0)
        assert begin.min() >= 0 and end.max() < len(fields)
        return begin, end-begin+1

    slow, a = span(half)
    full, b = span(wave)
    cost = b-a
    benefit = (err**2).sum(axis=(0, 2))/np.maximum(1, cost)
    priority = np.argsort(-benefit, kind='stable')
    fast = np.zeros(wave.shape[1], bool)
    fast[priority] = a.sum()+cost[priority].cumsum() <= capacity
    count = np.where(fast, b, a)
    step = np.where(fast, 1, 2)
    start = np.where(fast, full, slow)
    time = (FIRST-1)//step
    origin = np.cumsum(count)-count-start
    column = np.repeat(np.arange(len(start)), count)
    data = wave[(np.arange(len(column))-origin[column])*step[column], column]
    headers = np.column_stack([origin-time, start+time, start+time+count-1])
    return headers, data, fast


def _pack(lookup, bank, rows, wave):
    """Append sparse records to the untouched tail of the approach table."""
    prior = bank[1:int(lookup.max())+1]
    final = (abs(prior[:, 0])+prior[:, 2]).astype('i')
    assert np.all(bank.ravel()[final] == 512*128*128)
    base = int(final.max())//3+3
    assert not bank[base:].any() and not lookup[rows].any()
    first = 3*(base+len(rows)+1)
    headers, data, fast = _compact(wave, bank.size-first-128)
    last = first+len(data)
    assert last+3 < bank.size, (last, bank.size)
    lookup[rows] = base+np.arange(len(rows))
    headers[:, 0] = (headers[:, 0]+first)*np.where(fast, -1, 1)
    bank[base:base+len(rows)] = headers
    bank.ravel()[first:last] = shallows.encode(data)
    return dict(sites=len(rows), full_rate=int(fast.sum()), samples=len(data), spare=bank.size-last,
                peak_mm=round(float(1000.*abs(data[:, 0]).max()), 2))


def _timing(water):
    """Reuse the original surface field and its two-atlas lookup."""
    import bpy
    g = shallows.Graph.__new__(shallows.Graph)
    g.tree = water.modifiers[shallows.TITLE].node_group
    g.socket = bpy.types.NodeSocket
    nodes = g.tree.nodes
    frame = next(n for n in nodes if n.bl_idname == 'GeometryNodeInputSceneTime').outputs['Frame']
    gate = next(n for n in nodes if n.label == 'Through the approach only')
    early = gate.inputs['Switch'].links[0].from_socket
    start = g.math('GREATER_THAN', -2240, -1851, frame, float(FIRST))
    stop = g.math('LESS_THAN', -2240, -2080, frame, float(LAST))
    late = g.math('MULTIPLY', -2022, -1892, start, stop, label='Only at the two ladders')
    live = g.math('MAXIMUM', 4201, 2298, early, late)
    g.set(gate, 'Switch', live)
    gate.label = 'Approach and ladder wakes'

    # The atlas numbering restarts with map 3 at 481 and map 4 at 721.
    # Remap just the atlas clock. The sparse records keep scene time.
    atlas = next(n for n in nodes if n.label == 'Original wake atlases')
    swap = atlas.inputs['Switch'].links[0].from_node
    epoch = next(link.to_node for link in swap.outputs[0].links if link.to_node != atlas)
    clock = epoch.outputs[0].links[0].to_node
    assert swap.operation == 'GREATER_THAN' and clock.operation == 'SUBTRACT'
    mapped = g.math('MULTIPLY_ADD', -1068, -1599, late, -480., frame, label='Local wake clock')
    g.set(swap, 0, mapped)
    g.set(clock, 0, mapped)
    for i, socket in enumerate(('False', 'True')):
        group = water.modifiers['Surface • Moving wakes '+str(i+3)].node_group
        image = next(n.inputs['Image'].default_value for n in group.nodes
                     if n.bl_idname == 'GeometryNodeImageTexture')
        normal = atlas.inputs[socket].default_value
        pick = g.switch(-1324, -1917-268*i, late, image, normal, 'IMAGE', f'Use map {i+3}')
        g.set(atlas, socket, pick)
    # Nearly remove the previous sculls. Leave the original 18 long-wave
    # shape keys and a hint of the surrounding moving water between strokes.
    level = next(n for n in nodes if n.type == 'MATH' and n.operation == 'MULTIPLY_ADD'
                 and abs(n.inputs[1].default_value+.692) < .0001)
    old = g.switch(2684, 242, late, -.938, level.inputs[1].default_value,
                   label='Vacated footprints')
    g.set(level, 1, old)
    assert all(link.is_valid for link in g.tree.links)


def _surface(water, tracks):
    me = water.data
    buf = np.empty((len(me.vertices), 3), 'f')
    me.vertices.foreach_get('co', buf.ravel())
    x, y = _grid(buf)
    _wet(me, x, y, tracks, buf)
    rows, wave = _bake(x, y, tracks)
    index = me.attributes[shallows.LOOKUP].data
    bank = me.attributes[shallows.BANK].data
    lookup = np.empty(len(buf), 'i')
    index.foreach_get('value', lookup)
    bank.foreach_get('vector', buf.ravel())
    report = _pack(lookup, buf, rows, wave)
    _timing(water)
    index.foreach_set('value', lookup)
    bank.foreach_set('vector', buf.ravel())
    me.update()
    water['Shallows'] = ('Sculling wakes follow the approach through frame 423 and the two '
                         'bathers by the north ladders from frames 653 to 777.')
    return report


def apply(sc):
    """Fit only the two ladder bathers on SURF, once, without changing time."""
    assert sc.render.fps == 24 and abs(sc.render.fps_base-1.) < 1.e-6
    water = sc.objects[shallows.WATER]
    assert water.modifiers.get(shallows.TITLE)
    if sc.objects[NAMES[233]].modifiers.get(HOLD):
        raise RuntimeError('The ladder bathers are already fitted')
    tracks, actors = {}, []
    for number in NUMBERS:
        curves, before, after = _swimmer(sc.objects[NAMES[number]], number)
        tracks[number] = (before, after)
        actors.append(dict(actor=number, curves=curves))
    return dict(frames=(FIRST, LAST), actors=actors, water=_surface(water, tracks))
