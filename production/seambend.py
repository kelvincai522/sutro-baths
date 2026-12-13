"""A reaction on the wet walk, and a change of view behind the palm.

Installation pass for the Blender scene. Frame numbers are at 24 fps. The
diver clears the board at about 813 and enters at 842. The man in blue
checks the first spray at 848. His neighbour stays over the water a little
longer. The couple above them shift before takeoff and are back on their
original marks for the applause. Offsets are zero through 779. The deck
gestures release before the existing clasp reforms and the clothing returns
to its original fit while the lens is travelling past, well before 948.

Playback uses the original armatures and their native shape and material
keys. Installation needs no cache, sample file, scene seek or new object.
"""
import numpy as np
import perch as P
from perch import (_x as X, _y as Y, _z as Z, _mv as move, _transpose as T,
                   _norm as length, _dot as dot, _unit as unit, _basis as basis,
                   _xyz as xyz, _path as path, _ramp as ramp, _arc as arc,
                   _pulse as pulse, _rotation as matrix)

BLUE, RED = 556, 557
DECK = (BLUE, RED)
GALLERY = (129, 130)
ROLES = {BLUE: 'Deck • at_rest  ·  556', RED: 'Deck • bow  ·  557',
         129: 'The north clock • hip  ·  129', 130: 'The north clock • bow  ·  130'}
MARK = 'Watching the high dive'
WINDOW = (779., 948.)


def _tilt(p, rows):
    """The load reaches the pelvis before the breastbone."""
    f = p.f
    for j, delay, turn, fold, roll in ((1, 0., .28, .42, .4),
                                      (2, .61, .37, .34, .37),
                                      (3, 1.23, .35, .24, .23)):
        a, b, c = path(f-delay, rows)
        p.set(j, Z(a*turn) @ X(b*fold) @ Y(c*roll) @ matrix(p.q[:, j]))


def _gaze(p, marks):
    """Counter-rotate through the neck, retaining the original eye timing."""
    _, r = p.pose()
    neck = T(r[:, 3]) @ p.oldr[:, 4]
    p.set(4, neck, .56)
    neck = r[:, 3] @ matrix(p.q[:, 4])
    a, b, c = path(p.f, marks)
    p.set(5, T(neck) @ p.oldr[:, 5] @ Z(a) @ X(b) @ Y(c))


def _sweep(p, s, rows):
    """Carry the sleeve clear of the hip during turns and releases."""
    j = 7 if s == 1 else 14
    _, r = p.pose()
    a, b = path(p.f, rows)
    p.set(j, T(r[:, j-1]) @ X(-a) @ Y(-s*b) @ r[:, j])


def _gallery(p):
    # Keep hands behind the rail and separate the crossed wrists. His
    # sleeves return to the original path for the applause.
    f = p.f
    if p.k == 129:
        _tilt(p, [
            (781, 0, 0, 0), (791, 4.2, 1.2, -2.6), (798, 2.1, .3, -1.2),
            (808, -4.6, 4.1, -5.2), (815, -3.5, 3.7, -4.8),
            (823, .7, 1.6, -1.8), (832, 0, 0, 0)])
        yaw, pitch, cant = path(f, [
            (781, 0, 0, 0), (790, 15, 3.5, 4.), (793, 14., 6.6, 4.6),
            (802, -2.6, 2.4, -2.3), (810, 1., .9, -5.),
            (815, 2.7, -3.6, -3.2), (819, 4.8, -5., -.8),
            (825, 2.1, -3.5, 1.6), (834, 0, 0, 0)])
        turn = 12.*arc(f, 780., 784., 791., 797.) - 6.*arc(f, 792., 796., 799., 805.)
        glance = 0.
        # His hands finish applauding over the rail. Nod as they part.
        echo, nod, settle = path(f, [
            (875, 0., 0., 0.), (880, -2.6, -2.1, .7), (885, -3.8, 3.7, 1.6),
            (890, -1.7, .5, 1.1), (895, .6, -.7, -.5), (905, 0., 0., 0.)])
        blink = arc(f, 882., 883.7, 884.3, 887.6)
        p.set(21, X(23.4*blink) @ matrix(p.q[:, 21]))
        p.set(22, X(-8.1*blink) @ matrix(p.q[:, 22]))
        # The jaw has single long source segments before 810 and after
        # 884. Keep both unbroken, including the end of the shutter.
        opening = 1.73*arc(f, 815., 822., 826., 834.)+.83*arc(f, 872., 877., 879., 884.)
        _sweep(p, 1, [
            (779, 0, 0), (784, 1.5, 9.5), (795, 2., 9.8), (807, 2.4, 11.1),
            (816, 2.6, 10.9), (825, 2., 10.), (833, 1.7, 10.), (839, 0, 0),
            (886, 0, 0), (894, 1.4, 10.), (905, 1.3, 9.4), (922, 0, 0)])
        _sweep(p, -1, [
            (779, 0, 0), (784, -.4, 5.6), (793, -1.3, 7.7), (800, .4, 6.6),
            (810, 2.6, 9.3), (817, 1., 9.4), (827, -.6, 7.8), (833, -.4, 6.6),
            # Fan the sleeve past the inner corner of the banister on
            # both crossings. Release for the complete run of handclaps.
            (840.5, 0, 9.1), (846, 0, 0), (881, 0, 0), (886.5, 0, 6.8),
            (894, -.3, 5.5), (910, -.5, 7.), (922, 0, 0)])
    else:
        _tilt(p, [
            (782, 0, 0, 0), (789, -3., 1.6, -2.2), (796, -1., 1.1, 1.7),
            (805, 2.6, 2.7, 4.7), (812, 4.1, 3.9, 4.3),
            (820, 5., .4, 2.), (827, 2.1, 2.5, -.8), (838, 0, 0, 0)])
        yaw, pitch, cant = path(f, [
            (782, 0, 0, 0), (789, -13.6, -4.3, -4.8), (792, -14.4, -3., -4.7),
            (799, -2.1, 4.6, 3.2), (804, -.2, 3.8, 4.4),
            (811, -1.3, 1.3, 3.2), (817, -2., -6.7, -2.),
            (823, .8, -5.6, -3.1), (829, .7, -2., -.3), (839, 0, 0, 0)])
        glance = arc(f, 781., 785., 790., 795.)
        turn = -3.*glance + 6.*arc(f, 791., 795., 798., 805.)
        # Her hat comes back into view a few frames before his collar.
        echo, nod, settle = path(f, [
            (873, 0., 0., 0.), (881, 2.6, 1.2, -1.1), (887, -6., -2.7, -2.6),
            (893, -12.4, -7.2, -3.4), (899, -9.5, -5.6, -1.2), (912, 0., 0., 0.)])
        across = arc(f, 882., 886., 893., 900.)
        turn -= 8.2*across
        glance += across
        opening = 1.25*arc(f, 825., 830., 833., 840.)+1.07*arc(f, 868., 875., 880., 886.)
        _sweep(p, 1, [(779, 0, 0), (784, 4.5, 2.9), (810, 6.0, 4.2),
                      (828, 5.5, 3.7), (905, 5.4, 3.9), (921, 0, 0)])
        _sweep(p, -1, [(779, 0, 0), (784, 10.8, 2.6), (810, 11.9, 3.2),
                       (828, 11.6, 2.9), (905, 11.6, 3.1), (921, 0, 0)])
    yaw, pitch, cant = yaw+echo, pitch+nod, cant+settle
    p.set(20, X(opening) @ matrix(p.q[:, 20]))
    for j, share in ((4, .43), (5, .57)):
        p.set(j, Z(yaw*share) @ X(pitch*share) @ Y(cant*share) @ matrix(p.q[:, j]))
    for j in (23, 24):
        p.set(j, Z(turn) @ X(-5.3*glance) @ matrix(p.q[:, j]))


def _heel(f):
    # One short rise on the left forefoot of the dark-suited man.
    return path(f, [(829., 0.), (839., .86), (845., 3.3), (852., 9.7),
                    (856., 10.8), (860., 9.8), (865., 4.1), (870., 0.)])[0]


PIVOT = np.array((0., -.119, -.07118))


def _stance(p, rows):
    """Bend each leg to its existing footprint, retaining the source knee plane."""
    x, y, z, turn, roll = path(p.f, rows)
    shift = xyz(x, y, z)*.001
    p.loc += move(p.root, p.scale*shift)
    pelvis = Z(turn) @ Y(roll) @ p.oldr[:, 0]
    p.set(0, pelvis)
    for j in (10, 17):
        foot = p.oldr[:, j+2]
        ankle = p.oldp[:, j+2]
        if p.k == RED and j == 10:
            # The metatarsal heads are the support. The toes flex in the
            # opposite direction in bind space, so their pads stay still.
            r = X(_heel(p.f))
            ankle = ankle + move(foot, PIVOT-move(r, PIVOT))
            foot = foot @ r
        hip = shift + move(pelvis, p.sk[j, 0])
        a = p.oldp[:, j+1]-p.oldp[:, j]
        b = p.oldp[:, j+2]-p.oldp[:, j+1]
        axis = unit(a+b)
        pole = unit(a-axis*dot(a, axis)[:, None])
        u, v = P._hinge(*p.lengths[j:j+2], ankle-hip, pole)
        upper = basis(u, -v) @ T(basis(a, -b)) @ p.oldr[:, j]
        shin = basis(v, u) @ T(basis(b, a)) @ p.oldr[:, j+1]
        p.set(j, T(pelvis) @ upper)
        p.set(j+1, T(upper) @ shin)
        p.set(j+2, T(shin) @ foot)


def _sleeve(p, s, times, rows):
    """Swing from the shoulder, with the hand following the elbow.

    Rows carry swing, abduction, humeral rotation, elbow flexion, forearm
    roll, wrist flexion and deviation, then clavicle lift and protraction.
    The upper arm hangs in gravity as the trunk turns under it.
    """
    j = 7 if s == 1 else 14
    a, b, c = P._neutral(p.links, j)
    w = arc(p.f, *times)
    swing, spread, twist, bend, roll, flex, dev, lift, reach = path(p.f, rows)
    _, r = p.pose()
    collar = Z(-s*reach) @ Y(-s*lift)
    upper = X(-swing) @ Y(-s*spread) @ Z(s*twist)
    p.set(j-1, collar, w)
    carrier = r[:, 3] @ matrix(p.q[:, j-1])
    p.set(j, T(carrier) @ upper @ a, w)
    p.set(j+1, a.T @ X(-bend) @ Z(.64*s*roll) @ b, w)
    p.set(j+2, b.T @ Z(.36*s*roll) @ X(-flex) @ Y(s*dev) @ c, w)


def _brace(p):
    """Keep one elbow crooked until the last part of the descent."""
    f = p.f
    w = arc(f, 812., 823., 835., 849.)
    shoulder, r = p.pose()
    a, b, c = P._neutral(p.links, 7)
    x, y, z, opening, roll, drop = path(f, [
        (810, .257, -.126, .166, .81, -23., 23.),
        (819, .246, -.125, .132, .89, -23., 24.),
        (828, .249, -.137, .112, 1.15, -23., 26.),
        (835, .265, -.134, .082, 1.26, -25., 26.),
        (844, .279, -.129, -.004, .89, -18., 23.),
        (851, .270, -.096, .017, .81, -9., 13.)])
    goal = xyz(x, y, z)-shoulder[:, 7]
    # Bound only the unused extension of the curve after the hand releases.
    goal = unit(goal)*np.minimum(length(goal), p.lengths[7:9].sum()-.004)[:, None]
    u, v = P._hinge(*p.lengths[7:9], goal, xyz(opening, 1., -.04))
    upper = basis(u, v)
    bend = np.rad2deg(np.arccos(np.clip(dot(unit(u), unit(v)), -1., 1.)))
    fore = upper @ X(-bend) @ Z(roll) @ b
    p.set(7, T(r[:, 6]) @ upper @ a, w)
    p.set(8, a.T @ T(upper) @ fore, w)
    p.set(9, T(fore) @ X(-drop) @ Y(-11.) @ Z(-41.) @ c, w)


def _blue(p):
    # Leave the original visor and its wrist roll untouched. The freed
    # elbow leads the way down, the left arm swings a little behind.
    _stance(p, [
        (814, 0, 0, 0, 0, 0), (826, 8, 5, -3, -1.3, 1.2),
        (836, -11, -5, -6, 1., -1.8), (843, -20, -13, -9, 2.6, -2.),
        (847, -15, -6, -11, 2.2, -.6), (852, 7, 17, -7, -1.4, 1.7),
        (856, 21, 22, -4, -2.6, 2.3), (862, 17, 12, -2, -3.1, 1.),
        (870, -6, -7, -3, -1., -.6), (883, 0, 0, 0, 0, 0)])
    _tilt(p, [
        (816, 0, 0, 0), (828, 2.6, 1.4, 2.), (839, 1.1, 2.7, -1.5),
        (845, 2.9, 2., -1.8), (850, 6.1, -3.1, 1.4),
        (853, 5.2, -4.9, 2.8), (858, 1.4, -2.6, 1.9),
        (865, -3.2, .6, -1.), (875, 1.2, -.9, 1.2), (884, 0, 0, 0)])
    _gaze(p, [
        (818, 0, 0, 0), (833, .7, -.6, 1.1), (845, -.6, .9, -.7),
        (850, 2.6, 3.2, 2.4), (854, 3.6, .9, 3.6), (859, .6, -1., 1.1),
        (865, -1.4, -.1, -.6), (874, 0, 0, 0)])
    _sleeve(p, 1, (814., 828., 872., 886.), [
        (814, -31, 14, -18, 66, -4, -12, -6, -2, -2),
        (821, -23, 14, -17, 54, 2, -5, -2, -1, 1),
        (830, -13, 13, -11, 27, 7, -2, 7, -2, 2),
        (837, -6, 11, -9, 21, 14, -1, 9, -3, 0),
        (843, 1, 10, -6, 24, 12, 2, 6, -3, 1),
        (848, -4, 8, -8, 19, 9, 4, 8, -2, -1),
        (855, -16, 6, -9, 17, 6, -4, 6, -3, -5),
        (861, -17, 7, -11, 22, 11, -8, 9, -2, -4),
        (869, -7, 10, -6, 24, 16, -3, 6, -2, -1),
        (878, -12, 13, -3, 25, 7, -2, 3, -1, -2)])
    _sleeve(p, -1, (815., 829., 874., 887.), [
        (815, 42, 39, -35, 88, -14, 7, -3, 3, 5),
        (821, 17, 26, -32, 62, -7, 8, -1, 1, 4),
        (827, -9, 19, -21, 38, -4, 5, 6, -1, 1),
        (833, -16, 15, -14, 26, 5, 1, 9, -3, -1),
        (840, -9, 12, -9, 29, 8, -6, 5, -2, 1),
        (845, -5, 13, -12, 37, -1, -3, 3, 1, 3),
        (849, 8, 17, -18, 67, -23, 4, -3, 5, 6),
        (853, 17, 18, -14, 103, -39, 11, -6, 9, 10),
        (856, 18, 16, -17, 112, -41, 14, -6, 8, 10),
        (860, 15, 13, -24, 108, -27, 5, -4, 4, 8),
        (866, 16, 15, -39, 88, -14, -9, 0, 1, 4),
        (872, 20, 16, -36, 74, 3, -12, 6, -1, 3),
        (881, 12, 18, -25, 56, 6, -6, 4, -1, 3)])
    _sweep(p, 1, [
        (783, 0, 0), (796, 0., 2.6), (808, -.8, 2.1), (814, -.6, 2.6),
        (821, 2.1, 9.5), (826, 1., 9.8), (831, -2.2, 7.7),
        (836, -2., 7.5), (843, 3.6, 2.3), (848, 1.7, 5.1),
        (855, -1.6, 1.8), (858, -.3, 3.6), (863, 2.4, 10.7),
        (867, 2., 12.4), (873, -1., 10.8), (881, .8, 2.8), (887, 0, 0)])
    _sweep(p, -1, [
        (819, 0, 0), (829, -2.7, 4.7), (834, -1.1, 4.1), (840, .6, -.8),
        (846, 1.1, -.7), (852, 0, 0), (869, 0, 0), (880, 4.8, 3.7),
        (887, 0, 0)])
    _brace(p)


def _red(p):
    # Stay on the entry as the neighbour recoils. One hand checks at
    # the chest, the other opens in reply on the return to the heel.
    _stance(p, [
        (797, 0, 0, 0, 0, 0), (813, -9, 4, -3, -1.4, -1.1),
        (826, 6, -3, -2, .7, 1.3), (837, 12, -4, -4, 2.9, 2.1),
        (846, -5, -11, -5, 1.8, .4), (853, -27, -12, -6, -3., -2.1),
        (859, -26, -9, -4, -4.3, -3.2), (866, -8, -2, -3, .8, -1.3),
        (873, 12, 11, -5, 2.5, 1.9), (885, 0, 0, 0, 0, 0)])
    _tilt(p, [
        (795, 0, 0, 0), (808, -1., -.4, -2.), (818, 2.2, 1.9, .8),
        (830, 1.5, 2.6, 2.7), (840, -.8, 1., 1.8), (846, -1.9, -.8, -.1),
        (855, -4., 3.8, -2.9), (861, -1., 3.4, -3.1),
        (869, 2.8, .3, 1.1), (879, -2., -.9, .7), (887, 0, 0, 0)])
    _gaze(p, [
        (795, 0, 0, 0), (813, -.6, .4, -1.8), (829, 1.2, -.6, 1.7),
        (842, .4, -.7, -.8), (848, -1.1, 1., -1.8),
        (856, -2.9, 2.8, -3.), (862, .7, 2., -1.9),
        (868, 2., -1.3, 1.), (879, 0, 0, 0)])
    _sleeve(p, 1, (796., 808., 869., 883.), [
        (798, 3, 18, -23, 58, 17, -2, 0, 0, 2),
        (806, -13, 11, -14, 31, 4, 3, 5, -1, 0),
        (815, -16, 10, -8, 20, 7, -1, 7, -3, -2),
        (823, -11, 10, -15, 25, 17, -6, 6, -3, 1),
        (831, -9, 11, -15, 31, 12, -3, 5, -2, 3),
        (840, -7, 12, -12, 28, 7, 5, 8, 0, 1),
        (846, -5, 14, -7, 23, 2, 7, 5, -1, -1),
        (853, -4, 13, -16, 24, -3, 3, 4, -3, 1),
        (858, 6, 15, -20, 37, 2, -7, 0, -1, 4),
        (863, 13, 21, -24, 64, 31, -7, -3, 2, 7),
        (868, 19, 20, -24, 79, 63, 4, -6, 5, 10),
        (873, 21, 17, -24, 75, 68, 6, -6, 5, 9),
        (880, 25, 15, -28, 63, 57, 2, -2, 4, 7)])
    _sleeve(p, -1, (824., 840., 875., 887.), [
        (824, -13, 20, -5, 138, -7, 18, 7, 5, 7),
        (835, -8, 15, -18, 126, -11, 11, 4, 3, 5),
        (841, -4, 12, -12, 116, -8, 5, 2, 4, 6),
        (846, -2, 10, -18, 119, -1, 1, 5, 5, 7),
        (851, 1, 9, -30, 112, 6, -6, 8, 4, 6),
        (856, -4, 12, -29, 93, 3, -10, 7, 2, 4),
        (862, -12, 16, -14, 54, 4, -7, 4, 0, 3),
        (868, -10, 17, -7, 33, 17, -2, 8, -3, 1),
        (874, -7, 19, -4, 25, 11, 3, 7, -2, -1),
        (882, -15, 16, -9, 27, 4, 1, 5, -1, 0)])
    _sweep(p, 1, [
        (797, 0, 0), (802, .4, 3.7), (807, 1., 9.7), (811, -1., 9.4),
        (819, -1.4, 7.7), (828, .4, 7.1), (836, -.8, 5.), (844, -3.3, .8),
        (849, -2.2, 4.4), (854, 1.7, 6.1), (862, .5, 0.), (877, 0, 0)])
    _sweep(p, -1, [
        (825, 0, 0), (838, 1.7, 1.6), (846, .5, .8), (854, 0., .5),
        (861, .7, 2.2), (867, 2.1, 4.1), (875, 1.5, 5.3),
        (879, 1., 6.3), (883, -.4, 3.4), (887, 0, 0)])


def _play(p):
    if p.k == BLUE:
        _blue(p)
    elif p.k == RED:
        _red(p)
    else:
        _gallery(p)
    return p


# The original poses have separate knuckle controls, also carried by the
# droplets on the fingers. Curl the last pair before the first, ease out the
# broad spread in the lowered visor hand, and let the smile trail the blink.
NOTES = {
    BLUE: {
        'Gather • left': ((788, 799, 876, 886), [
            (788, .30), (800, .42), (814, .52), (822, .29), (831, .20),
            (839, .26), (846, .49), (854, .27), (859, .48), (868, .69), (879, .56)]),
        'Gather • right': ((809, 820, 877, 885), [
            (809, .19), (816, .50), (825, .66), (831, .72), (837, .53),
            (844, .47), (850, .24), (855, .12), (860, .31), (869, .65), (880, .52)]),
        'Spread • right': ((809, 819, 877, 885), [
            (809, .20), (819, 0.), (846, 0.), (854, .23), (858, .13), (865, 0.)]),
        'Raised brows': ((786, 798, 876, 886), [
            (790, .11), (812, .22), (823, .15), (838, .31), (847, .10),
            (851, .04), (857, .35), (866, .29), (875, .15), (886, 0.)]),
        'Cheeks': ((815, 826, 877, 886), [
            (815, 0.), (828, .11), (839, .04), (850, .35), (855, .25),
            (861, .43), (867, .49), (879, .31), (886, 0.)])},
    RED: {
        'Gather • left': ((796, 807, 878, 887), [
            (796, .29), (806, .60), (811, .77), (819, .68), (827, .41),
            (841, .49), (850, .62), (856, .57), (865, .33), (871, .21), (882, .47)]),
        'Gather • right': ((797, 810, 878, 888), [
            (797, .44), (808, .57), (815, .76), (827, .70), (836, .46),
            (841, .36), (848, .28), (854, .40), (861, .60), (871, .69), (883, .52)]),
        'Spread • right': ((817, 831, 880, 887), [
            (817, 0.), (834, 0.), (845, .14), (851, .06), (859, 0.)]),
        'Raised brows': ((785, 799, 877, 889), [
            (789, .09), (800, .18), (814, .29), (827, .20), (837, .11),
            (845, .20), (854, .39), (866, .23), (877, .33), (889, 0.)]),
        'Cheeks': ((798, 811, 881, 889), [
            (798, 0.), (810, .16), (823, .07), (831, .16), (840, .09),
            (849, .19), (856, .17), (866, .37), (874, .36), (883, .19), (889, 0.)])}}


def _retime(k, f, name, original):
    times, rows = NOTES[k][name]
    return original + arc(f, *times)*(path(f, rows)[0]-original)


def _index(p, raw, w, attrs, axes):
    """Keep the index round when the original thumb crosses the palm.

    The two existing offsets are proportional on the hands. Recover the
    combined displacement from their own tracks. Remove only the squeeze
    across the finger and leave its bend toward the palm intact.
    """
    palm = attrs['Palms '+str(p.k)]
    flex = attrs['Expression '+str(p.k)]
    hand = w[:, 9]+w[:, 16] > .36
    ratio = np.sum(flex[hand]*palm[hand])/np.sum(palm[hand]**2)
    assert np.max(abs(flex[hand]-ratio*palm[hand])) < 1.e-6
    gate = arc(p.f, 779., 785., 885., 899.)
    amount = (p.fingers+ratio*p.expression)*gate
    peak = amount.max()
    out = np.zeros_like(raw)
    for s, j in ((1, 9), (-1, 16)):
        keep = w[:, j] > .27
        t, u, _ = ((raw[keep]-p.sk[j, 0]) @ axes[s]).T
        zone = arc(s*u, .013, .025, .057, .08)*ramp(t, .082, .121)
        zone *= ramp(w[keep, j], .27, .84)
        x, y, _ = (palm[keep] @ axes[s]).T
        out[keep] = xyz(-.58*x, -.96*y, 0.) @ axes[s].T*(peak*zone[:, None])
    return out, amount/peak


# The last two fingers and thumb come in at slightly different times
# from the main grip. Relax on the check, then close during the release.
PRESSURE = {
    (BLUE, 1): [(788, .83), (800, .89), (808, .9), (818, .82), (826, .96),
                (838, 1.), (847, .91), (852, .43), (860, .86), (868, 1.), (878, .72)],
    (BLUE, -1): [(808, .75), (818, .61), (826, .92), (833, 1.), (842, .79),
                 (849, .72), (855, .49), (862, .83), (871, .96), (880, .83)],
    (RED, 1): [(788, .80), (799, .84), (809, .98), (819, .78), (828, .66),
               (840, .88), (847, .94), (855, 1.), (863, .72), (870, .44), (877, .56)],
    (RED, -1): [(788, .75), (797, .69), (809, .95), (817, .99), (826, .87),
                (834, .72), (843, .49), (851, .64), (857, .95), (866, .82), (875, .9)]}


def _knuckles(p, raw, w, sk, axes, s, gather):
    # The principal curl is already a fitted volume-preserving key. Vary
    # the contribution by digit in the original local plane of the hand.
    j = 9 if s == 1 else 16
    keep = w[:, j] > .09
    t, u, h = ((raw[keep]-sk[j, 0]) @ axes).T
    u *= s
    ring = pulse(u, -.014, .015)
    little = ramp(u, -.016, -.038)
    index = ramp(u, .017, .028)
    thumb = ramp(u, .051, .090)*arc(t, .018, .064, .121, .156)
    knuckle = ramp(t, .055, .096)*(1.-thumb)
    if p.k == BLUE:
        bias = (.08*ring + .20*little - .08*index + .05*s)*knuckle
    else:
        bias = (.14*ring + .07*little + .043 - .026*s)*(1.-index)*knuckle
    flex = (s*.013+.043)*thumb + bias
    # Pull the thumb pad in toward the palm without broadening the hand.
    pad = thumb*(.86 if p.k == BLUE else .9)
    offset = xyz(.0006*pad, -.0086*s*pad, .0071*pad + .0014*ring*knuckle)
    out = np.zeros_like(raw)
    out[keep] = flex[:, None]*gather[keep]+offset @ axes.T
    return out


def _feet(p, v, w):
    """Each sole retains its moulding to the individual planks."""
    out = np.zeros_like(v)
    for j, side in ((12, 1), (19, -1)):
        keep = w[:, j] > .45
        x, y, z = (v[keep]-p.sk[j, 0]).T
        x *= side
        weight = ramp(w[keep, j], .45, .94)*ramp(z, -.067, -.055)
        ball = ramp(y, -.025, -.144)
        toe = ramp(y, -.134, -.209)
        medial = ramp(x, .021, -.021)
        if p.k == BLUE:
            dx = (.095*ball+.055*toe)*(x-.003)
            dy = toe*(.0043*medial+.0022*pulse(x, .033, .016))
            dz = .0024*pulse(y, -.138, .043)-.0017*toe
        else:
            dx = -.055*ball*(x-.006)+.0024*toe*(1.-medial)
            dy = -.0058*toe*pulse(x, -.015, .019)
            dz = .0037*pulse(y, -.06, .047)*medial + .0015*toe
        out[keep] = xyz(side*dx, dy, dz)*weight[:, None]
    return out


def _roll(p, sole, w):
    """Counter-flex the planted pads while the heel rises.

    Two linear coordinates of the rotation let the pads stay fixed at
    partial weights as well as at the peak. The short blend lies behind
    the ball of the foot so no moving point is driven into the wood.
    """
    x, y, z = (sole-p.sk[12, 0]-PIVOT).T
    area = ramp(w[:, 12], .68, .94)*ramp(y, .042, .003)
    peak = np.deg2rad(10.8)
    angle = np.deg2rad(_heel(p.f))
    return {
        'Pads • ball of foot': (xyz(0., z, -y)*(np.sin(peak)*area[:, None]),
                                np.sin(angle)/np.sin(peak)),
        'Pads • toe roots': (xyz(0., -y, -z)*((1.-np.cos(peak))*area[:, None]),
                             (1.-np.cos(angle))/(1.-np.cos(peak)))}


def _build(p, v, w, tri, material):
    """Vary the weight of the shoulders, the calf taper and the waist.

    Use the same continuous field on both sides of the straps, the
    thighs inside the shorts and the beads of water on the skin.
    """
    x, y, z = v.T
    blue = p.k == BLUE
    torso = ramp(abs(x), .285, .166)*arc(z, -.19, -.01, .54, .648)
    waist = pulse(z, .143, .143)
    chest = pulse(z, .377, .142)
    back = pulse(z, .464, .115)*ramp(y, -.065, .059)
    broad = (.042*chest+.029*waist) if blue else (-.034*waist+.023*chest)
    deep = (.005*chest+.003*waist) if blue else (.002*chest-.003*waist)
    d = xyz(x*broad, -deep*ramp(y, -.02, -.119)+(.005 if blue else .002)*back,
            (.003 if blue else -.001)*back)*torso[:, None]
    for s, j, leg in ((1, 7, 10), (-1, 14, 17)):
        for i, before, after, gain in (
                (j, -.27, 1.05, .090 if blue else -.039),
                (j+1, -.04, .96, .043 if blue else -.052),
                (leg, .17, 1.12, .052 if blue else -.034),
                (leg+1, -.08, .94, .088 if blue else -.046)):
            a = p.sk[i, 0]
            r = p.links[i]
            q = v-a
            u = q @ r / dot(r, r)
            radial = q-u[:, None]*r
            zone = arc(u, before, before+.41, after-.45, after)
            if i in (j, j+1):
                zone *= ramp(s*x, .121, .256)*ramp(length(radial), .17, .094)
            else:
                zone *= ramp(s*x, -.006, .06)*ramp(length(radial), .177, .100)
            d += radial*(zone*gain)[:, None]
            if i == j:
                # The inner biceps flattens against the edge of the wool.
                # Keep the rounder contour on the outside of the arm.
                inside = ramp(radial[:, 0]*s, 0., -.041)*ramp(w[:, j], .28, .79)
                pad = arc(q @ unit(r), -.034, .043, .163, .257)
                d -= radial*(inside*pad*.205)[:, None]
    if blue:
        under = arc(abs(x), .12, .166, .188, .25)*arc(z, .271, .34, .358, .427)
        under *= ramp(abs(y), .095, .043)*ramp(w[:, 7]+w[:, 14], .64, .26)
        if tri is not None:
            under[np.unique(tri[material >= 6])] = 0.
        d += xyz(-np.sign(x), 0., -.17)*(.008*under[:, None])
    return d


def _press(v, tri, weight):
    """Relax the prior repetitive ridges along the local cloth normal.

    Piping, ink and jersey have split vertices. Work in a welded copy of
    their triangle graph, carrying the identical offset to every copy of
    a seam point. The actual mesh and all texture coordinates stay intact.
    """
    _, take, labels = np.unique(np.rint(v*1.e5).astype('i'), axis=0,
                                return_index=True, return_inverse=True)
    labels = labels.ravel()
    a, b, c = labels[tri].T
    i = np.r_[a, b, c, b, c, a]
    j = np.r_[b, c, a, a, b, c]
    start = v[take]
    x, y, z = start.T
    normal = unit(xyz(.81*(x-.113*np.tanh(30*x)*ramp(z, -.036, -.16)),
                      y+.036, 0.))
    length2 = np.sum((start[i]-start[j])**2, axis=1)
    edge = 1./(1.+length2/.00046)
    div = np.bincount(i, edge, minlength=len(start))
    delta = np.zeros_like(start)
    for _ in range(4):
        moved = start+delta
        mean = np.stack([np.bincount(i, edge*col, minlength=len(start))
                         for col in moved[j].T], axis=1)
        field = mean/np.maximum(div[:, None], 1.e-8)-moved
        delta += (.62*weight[take]*dot(field, normal))[:, None]*normal
    return delta[labels]


def _cut(k, raw, pattern, tension, tri, material):
    """Fit a shorter jersey under tension and a longer, gathered suit."""
    ix, local = np.unique(tri[material >= 6], return_inverse=True)
    v = raw[ix]+pattern[ix]
    x, y, z = v.T
    blue = k == BLUE
    # Finish well below the straps. Above this height the wool rests on
    # the moving pectoral surface and needs the original clearance.
    waist = arc(z, -.163, -.082, .205, .322)
    faded = tension[ix]*(-.71*waist[:, None])
    u = v+tension[ix]+faded
    iron = .80*_press(u, local.reshape(-1, 3), waist)
    front = ramp(y, .025, -.094)
    side = ramp(abs(x), .059, .168)
    direction = unit(xyz(.79*(x-.119*np.tanh(29.*x)*ramp(z, -.064, -.167)),
                         y+.035, -.14*(z-.05)))
    apron = arc(z, -.15, -.094, .232, .33)
    hem = ramp(z, -.048, -.18)
    # A single ridge, the shadow under it and a short secondary roll.
    def fold(height, width):
        t = (z-height)/width
        return np.exp(-t*t)-.49*pulse(t, -1.24, .76)+.18*pulse(t, 1.96, .68)
    if blue:
        # Drag from his raised right arm cuts obliquely across the front.
        oblique = .142-.47*x-.016*np.cos(17.*x)
        lower = .026-.18*x+.017*np.sin(18.*x+.15)
        flank = .088+.47*y+.016*np.sin(20.*y)
        belly = .0049*pulse(z, .092, .146)
        relief = (.0062*fold(oblique, .019)*pulse(x, -.015, .166)
                  +.0052*fold(lower, .021)*pulse(x, .036, .118)
                  +.0037*fold(-.039+.21*x, .014)*pulse(x, .126, .063))*front
        relief += .0058*fold(flank, .021)*ramp(x, .068, .172)
        relief += .0039*fold(.17-.35*y, .017)*ramp(x, -.064, -.164)
        pull = (.0043*fold(oblique+.025, .018)-.0033*fold(oblique, .022)
                -.0018*fold(lower, .021))*front*pulse(x, -.033, .151)
        pull += .0029*fold(flank+.036, .021)*side
        check = .0054*fold(.011+.23*x+.018*np.cos(15*x), .019)*front
        check -= .0029*fold(lower, .021)*front
        depth = .0028*side+.0012*front
        tail = (.009-.026*x+.0029*np.sin(21.*y+.6))*hem
    else:
        # The heavier suit hangs below the hip and bunches on his left.
        basin = .064+2.73*(x+.031)**2+.009*np.sin(19.*x+.2)
        below = -.012+1.38*(x-.052)**2
        flank = .117-.49*y-.024*np.cos(19.*y)
        belly = .0036*pulse(z, .123, .088)
        relief = (.0071*fold(basin, .020)*pulse(x, .065, .137)
                  +.0064*fold(below, .019)*pulse(x, -.064, .133)
                  +.0035*fold(.180+.184*x, .015)*pulse(x, -.118, .051))*front
        relief += .0052*fold(flank, .017)*ramp(x, .093, .154)
        relief += .0049*fold(.037+.32*y, .022)*ramp(x, -.096, -.172)
        pull = (.0045*fold(basin+.023, .017)-.0033*fold(basin, .021))*front
        pull += .0030*fold(.146-.38*y, .021)*ramp(x, .08, .17)
        check = .0041*fold(-.046+.29*x, .021)*front
        check -= .0020*fold(below, .021)*front
        depth = .004*side+.0031*front
        tail = (-.038-.021*x+.0041*np.sin(23.*y-.9))*hem
    center = arc(z, -.194, -.154, -.019, .036)
    hemline = (.0032*np.sin(61*x+13*y)+.0026*np.sin(44.*y-17.*x))*center
    shift = ((relief*1.34+belly*front)*apron+depth*center+hemline)
    base = faded+iron+direction*shift[:, None]+xyz(0., 0., tail)
    flex = direction*(pull*apron)[:, None]+xyz(0., 0., -.016*x*hem)
    settle = direction*(check*apron)[:, None]+xyz(0., 0., .011*x*hem)
    result = []
    for patch in (base, flex, settle):
        field = np.zeros_like(raw)
        field[ix] = patch
        result.append(field)
    return result


def _nearest_skin(v, skin, points):
    from mathutils.bvhtree import BVHTree
    surface = BVHTree.FromPolygons(v, skin, all_triangles=True)
    return np.array([surface.find_nearest(q)[0][:] for q in points])


def _shoulders(k, v, tri, material):
    """Ease the straps onto the shoulders without pinning the armholes.

    Average the pulls in a physical neighbourhood in bind space. This
    keeps the very thin triangles along both sides of the piping together
    when the shoulder turns, including the seam where the UVs split.
    """
    x, y, z = v.T
    ids = np.unique(tri[material >= 6])
    ids = ids[z[ids] > .31]
    skin = tri[material == 0]
    skin = skin[(z[skin].min(1) > .25) & (z[skin].min(1) < .635)
                & (abs(x[skin]).max(1) < .241)]
    q = v[ids]
    diff = _nearest_skin(v, skin, q)-q
    hollow = pulse(abs(x), .085, .035)*pulse(z, .45, .041)*ramp(y, -.068, -.10)
    gap = .0035+.0012*ramp(z, .524, .381)+.0063*hollow
    pull = diff-unit(diff)*gap[ids, None]
    gain = .82*(1.-.58*ramp(y, .001, .049)) if k == BLUE else .89
    amount = ramp(z, .445, .560)*gain
    out = np.zeros_like(v)
    radius2 = dot(q, q)
    for start in range(0, len(ids), 192):
        sel = slice(start, start+192)
        d2 = radius2[None, :]+radius2[sel, None]-2.*q[sel] @ q.T
        weight = np.exp(-d2/.031**2)
        out[ids[sel]] = (weight @ pull)/weight.sum(1, keepdims=True)
    return out*amount[:, None]


def _armholes(p, source, w, tri, material):
    """Fit the binding to the soft crease below each moving shoulder.

    The raised right arm takes the tension off the inside of the biceps
    and pulls the opening wider. Let it close before he lifts the hand at
    the splash. The other arm comes away from his side as he bends the
    elbow. Apply the same pressure to any water beads in the crease.
    """
    f = p.f
    x, y, z = source.T
    fields = {}
    if p.k == BLUE:
        left = arc(f, 779., 785., 817., 831.)+arc(f, 831., 841., 888., 900.)
        right = arc(f, 818., 830., 860., 885.)
        for s, j, label, reach, amount in ((1, 7, 'left', .016, left),
                                            (-1, 14, 'right', .0135, right)):
            patch = arc(s*x, .168, .23, .304, .378)*arc(z, .251, .332, .401, .478)
            patch *= ramp(abs(y+.018), .132, .062)*ramp(w[:, j], .34, .85)
            pad = xyz(s*.87, 0., .48)*(reach*patch)[:, None]
            fields['Upper arm • '+label] = (pad, amount)
    if tri is not None:
        edge = np.zeros(len(x))
        edge[np.unique(tri[material >= 6])] = 1.
        edge *= ramp(abs(x), .128, .17)*arc(z, .251, .316, .396, .463)
        edge *= ramp(abs(y+.014), .158, .087)
        if p.k == BLUE:
            lift = xyz(-.017, 0., -.009)*(edge*(x < 0.))[:, None]
            fields['Armhole • visor'] = (lift, arc(f, 779., 785., 812., 824.))
            width, drop, close = .008, .007, arc(f, 779., 785., 887., 901.)
        else:
            width, drop, close = .006, .003, arc(f, 779., 800., 878., 901.)
        fit = xyz(-np.sign(x)*width, 0., -drop)*edge[:, None]
        fields['Armhole • bias binding'] = (fit, close)
    return fields


def _fit(p, raw, w, tri, material, attrs, shapes, axes, trim=False):
    """New shape displacements in bind coordinates with per-frame influences."""
    k, f = p.k, p.f
    t = str(k)
    pattern = attrs['Pattern '+t]
    source = raw+pattern
    gate = arc(f, 779., 800., 878., 901.)
    static = _build(p, source, w, tri, material)
    out = _armholes(p, source, w, tri, material)
    index, amount = _index(p, raw, w, attrs, axes)
    if np.any(abs(index) > 1.e-7):
        out['Knuckles • index'] = (index, amount)
    for s, label in ((1, 'left'), (-1, 'right')):
        d = _knuckles(p, raw, w, p.sk, axes[s], s, shapes['Gather • '+label])
        start = 808. if k == BLUE and s == -1 else 788.
        pressure = path(f, PRESSURE[k, s])[0]
        out['Knuckles • '+label] = (d, pressure*arc(f, start, start+13., 873., 885.))
    if not trim:
        sole = source+shapes['On the wet boards']
        static += _feet(p, sole, w)
        if k == RED:
            out.update(_roll(p, sole+static, w))
        base, flex, settle = _cut(k, raw, pattern, attrs['Tension '+t], tri, material)
        if k == BLUE:
            take, give = path(f, [
                (779, 0., 0.), (791, .73, .08), (805, 1., .03),
                (816, .71, .14), (827, .12, .37), (835, .03, .68),
                (845, .19, .83), (852, .85, .21), (856, .94, .08),
                (863, .57, .32), (873, .22, .76), (890, 0., 0.)])
        else:
            take, give = path(f, [
                (779, 0., 0.), (792, .46, .32), (804, .24, .48),
                (814, .54, .16), (828, .79, .21), (838, .65, .09),
                (846, .29, .31), (854, .16, .83), (858, .04, .96),
                (865, .36, .57), (872, .82, .16), (892, 0., 0.)])
        static += base
        straps = _shoulders(k, source+attrs['Tension '+t]+static, tri, material)
        static += straps
        if k == BLUE:
            # The raised visor and later flinch draw this shoulder forward.
            flex -= .62*straps*(raw[:, :1] < 0.)
        out['Wet wool • drag'] = (flex, take)
        out['Wet wool • give'] = (settle, give)
    out['Cut and build'] = (static, gate)
    return out


# Installation. Read only the existing private actions. These poses have
# linear keys, including half-frame controls on the gentleman's applause.
def _read(body, k):
    from footboard import _sample
    end = 904. if k in DECK else 925.
    step = .25 if k in DECK else .5
    f = np.arange(WINDOW[0], end+.01, step)
    if k == 129:
        f = np.r_[f, np.arange(835., 846., .25), np.arange(881., 892., .25)]
    extra = []
    for fc in body.parent.animation_data.action.fcurves:
        if fc.array_index != 0:
            continue
        old = P._keys(fc)[:, 0]
        extra.extend(old[(old > f[0]) & (old < end)])
    f = np.unique(np.r_[f, extra])
    assert np.all(np.diff(f) > .0105), k
    p = _sample(body, k, f)
    p._loc = p.loc.copy()
    if k in DECK:
        g = body.modifiers['Expression'].node_group
        def control(label):
            n = next(n for n in g.nodes if n.type == 'VALUE' and n.label == label)
            fc = g.animation_data.action.fcurves.find(n.outputs[0].path_from_id('default_value'))
            return np.array([fc.evaluate(float(t)) for t in f])
        p.fingers = control('Fingers')
        p.expression = control('Expression')
    _play(p)
    # Recomputing a rotation normalizes the sampled quaternion. Preserve
    # the original four components wherever the direction is unchanged.
    keep = length(unit(p.q)-unit(p.orig)) < 1.e-7
    p.q[keep] = p.orig[keep]
    assert np.allclose(p.q[[0, -1]], p.orig[[0, -1]], atol=1.e-6)
    p.q[[0, -1]] = p.orig[[0, -1]]
    return p


def _splice(fc, f, old, new):
    """Replace only the active range, retaining outer source controls."""
    change = np.flatnonzero(np.abs(new-old) > 1.e-8)
    if not len(change):
        return 0
    keys = P._keys(fc)
    a, b = max(0, change[0]-1), min(len(f)-1, change[-1]+1)
    if not len(keys):
        P._insert(fc, f[a:b+1], new[a:b+1])
        return 1
    assert not fc.modifiers and fc.extrapolation == 'CONSTANT'
    # Include the nearest untouched original keys as the two end knots.
    lo = np.searchsorted(keys[:, 0], f[a]+.01, side='right')-1
    hi = np.searchsorted(keys[:, 0], f[b]-.01)
    if lo >= 0 and keys[lo, 0] >= f[0]:
        a = np.searchsorted(f, keys[lo, 0]-.01)
    if hi < len(keys) and keys[hi, 0] <= f[-1]:
        b = np.searchsorted(f, keys[hi, 0]-.01)
    t, values = f[a:b+1], new[a:b+1]
    # Some nearly constant pelvis components span several dozen frames.
    # Keep their bordering source rows verbatim even if the neighbouring
    # row lies beyond the sampled section.
    if lo >= 0 and keys[lo, 0] < t[0]-.01:
        t = np.r_[keys[lo, 0], t]
        values = np.r_[keys[lo, 1], values]
    if hi < len(keys) and keys[hi, 0] > t[-1]+.01:
        t = np.r_[t, keys[hi, 0]]
        values = np.r_[values, keys[hi, 1]]
    P._insert(fc, t, values)
    return 1


def _bake(p):
    action = p.rig.animation_data.action
    def channels(name, src, dst):
        if np.max(abs(dst-src)) < 1.e-7:
            return 0
        if src.shape[1] == 4:
            assert np.min(dot(unit(dst[1:]), unit(dst[:-1]))) > .95, (p.k, name)
        if name not in p.channels:
            p.channels[name] = {i: action.fcurves.new(name, index=i)
                                for i in range(src.shape[1])}
        return sum(_splice(p.channels[name][i], p.f, src[:, i], dst[:, i])
                   for i in range(src.shape[1]))
    n = channels('location', p._loc, p.loc)
    d = p.q-p.orig
    d[:, :, 1:] = np.einsum('bji,tbj->tbi', p.rest, d[:, :, 1:])
    for i, name in enumerate(p.paths):
        n += channels(name, p.raw[:, i], p.raw[:, i]+d[:, i])
    action.update_tag()
    p.rig.update_tag()
    return n


def _vectors(items, field='vector'):
    v = np.empty((len(items), 3), 'f')
    items.foreach_get(field, v.ravel())
    return v.astype(float)


def _geometry(body):
    body.data.calc_loop_triangles()
    tris = body.data.loop_triangles
    tri = np.empty((len(tris), 3), 'i')
    material = np.empty(len(tris), 'i')
    tris.foreach_get('vertices', tri.ravel())
    tris.foreach_get('material_index', material)
    return tri, material


def _private(owner):
    animation = owner.animation_data
    if animation.action.users > 1:
        animation.action = animation.action.copy()
    return animation.action


def _shape(p, obj, axes, trim=False):
    if obj.data.users > 1:
        obj.data = obj.data.copy()
    me = obj.data
    keys = me.shape_keys
    action = _private(keys)
    raw = P._coords(obj)
    attrs = {}
    for key in ['Pattern ', 'Palms ', 'Expression ']+([] if trim else ['Tension ']):
        name = key+str(p.k)
        attrs[name] = _vectors(me.attributes[name].data)
    shapes = {key.name: _vectors(key.data, 'co')-raw for key in keys.key_blocks
              if key.name.startswith(('Gather • ', 'On the wet boards'))}
    w = np.zeros((len(raw), len(P.BONES)))
    for j in ((7, 9, 14, 16) if trim else (7, 9, 12, 14, 16, 19)):
        w[:, j] = P._group(obj, P.BONES[j])
    if not trim:
        for s, j in ((1, 9), (-1, 16)):
            axes[s] = P._hand_axes(p.sk, raw, w[:, j], s)
    tri, mat = (None, None) if trim else _geometry(obj)
    fields = _fit(p, raw, w, tri, mat, attrs, shapes, axes, trim)
    for name, (delta, values) in fields.items():
        assert np.isfinite(delta).all() and np.max(abs(delta)) < .075
        assert values[0] == values[-1] == 0.
        key = obj.shape_key_add(name=name, from_mix=False)
        assert key.name == name and key.relative_key == keys.reference_key
        key.data.foreach_set('co', np.ascontiguousarray(raw+delta, 'f').ravel())
        fc = action.fcurves.new(key.path_from_id('value'), action_group=MARK)
        active = np.flatnonzero(values != 0.)
        sel = slice(active[0]-1, active[-1]+2)
        P._insert(fc, p.f[sel], values[sel])
    for name in NOTES[p.k]:
        key = keys.key_blocks[name]
        fc = action.fcurves.find(key.path_from_id('value'))
        old = np.interp(p.f, *P._keys(fc).T)
        _splice(fc, p.f, old, _retime(p.k, p.f, name, old))
    action.update_tag()
    keys.update_tag()
    me.update()


FADE = [(779., 0.), (799., 1.), (879., 1.), (901., 0.)]
DYE = 'On the wet walk • wool'


def _wool_variant(original):
    # The red edging and the stamped panel must share the same new grain.
    # Copy only the unanimated fabric group, leaving other wearers alone.
    g = original.copy()
    g.name = 'Heavy wool • differently cut'
    assert not g.animation_data
    for n in list(g.nodes):
        if n.type != 'TEX_COORD':
            continue
        tex = n.outputs['Generated']
        sockets = [link.to_socket for link in tex.links]
        transform = P._node(g, 'ShaderNodeVectorMath', (n.location.x+176, n.location.y-345))
        transform.operation = 'MULTIPLY_ADD'
        P._wire(g, transform, 0, tex)
        P._wire(g, transform, 1, (1.143, .927, 1.377))
        P._wire(g, transform, 2, (.716, .258, -.479))
        for socket in sockets:
            g.links.new(transform.outputs[0], socket)
    return g


def _dissolve(t, a, b, gate, where):
    # Crossfade two fixed textile patterns. Animating texture coordinates
    # would make the grain slide across the garment at either end.
    dst = [link.to_socket for link in a.links]
    data, via, index = {'VALUE': ('FLOAT', 2, 0), 'VECTOR': ('VECTOR', 4, 1),
                        'RGBA': ('RGBA', 6, 2)}[a.type]
    n = P._node(t, 'ShaderNodeMix', where)
    n.data_type = data
    P._wire(t, n, 0, gate)
    P._wire(t, n, via, a)
    P._wire(t, n, via+1, b)
    for socket in dst:
        t.links.new(n.outputs[index], socket)


def _jerseys(body):
    return [slot for slot in body.material_slots
            if slot.material and 'jersey' in slot.material.name.lower()]


def _finish_wool(body, k):
    alternate = None
    for slot in _jerseys(body):
        assert slot.link == 'OBJECT'
        if slot.material.users > 1:
            slot.material = slot.material.copy()
        t = slot.material.node_tree
        _private(t)
        old = next(n for n in t.nodes if n.label == 'Light over creased wool')
        x, y = old.location
        gate = P._track(t, DYE, (x-45, y-410), FADE)
        # Reduce the old broad embossing as the visible folds take over.
        # Keep the damp dye, knit and strain-driven highlights underneath.
        dst = [link.to_socket for link in old.outputs[0].links]
        gain = P._math(t, (x+173, y-345), 'MULTIPLY_ADD', gate, -.80 if k == BLUE else -.73, 1.)
        amount = P._math(t, (x+368, y-151), 'MULTIPLY', old.outputs[0], gain)
        for socket in dst:
            t.links.new(amount, socket)
        if k == RED:
            src = next(n for n in t.nodes if n.type == 'GROUP' and
                       n.node_tree.name.startswith('Rental jersey wool'))
            if alternate is None:
                alternate = _wool_variant(src.node_tree)
            x, y = src.location
            other = P._node(t, 'ShaderNodeGroup', (x, y-585), 'Heavier worsted')
            other.node_tree = alternate
            for i, sock in enumerate(src.inputs):
                if sock.is_linked:
                    P._wire(t, other, i, sock.links[0].from_socket)
            for i, output in enumerate(src.outputs):
                if output.is_linked:
                    _dissolve(t, output, other.outputs[i], gate, (x+240, y-i*302))
            cloud = next(n for n in t.nodes if n.type == 'TEX_NOISE' and
                         9. < n.inputs['Scale'].default_value < 11.)
            x, y = cloud.location
            fresh = P._node(t, 'ShaderNodeTexNoise', (x-220, y-470))
            fresh.noise_dimensions = '4D'
            P._wire(t, fresh, 'Vector', cloud.inputs['Vector'].links[0].from_socket)
            P._wire(t, fresh, 'W', 3.71)
            P._wire(t, fresh, 'Scale', 13.04)
            P._wire(t, fresh, 'Detail', 3.3)
            P._wire(t, fresh, 'Roughness', .597)
            _dissolve(t, cloud.outputs['Fac'], fresh.outputs['Fac'], gate, (x+206, y-342))
        assert all(link.is_valid for link in t.links), slot.material.name
        t.update_tag()


def _check_gate(t, label):
    controls = [node for node in t.nodes if node.type == 'VALUE' and node.label == label]
    assert len(controls) == 1, (t.name, label)
    out = controls[0].outputs[0]
    fc = t.animation_data.action.fcurves.find(out.path_from_id('default_value'))
    assert fc and fc.evaluate(847.) == 1. and all(fc.evaluate(f) == 0. for f in WINDOW)


def verify(sc):
    counts = {}
    for k, name in ROLES.items():
        obj = sc.objects[name]
        action = obj.parent.animation_data.action
        counts[k] = int(action.get(MARK, 0))
        assert action.users == 1 and counts[k] >= 12, (k, counts[k])
        if k in GALLERY:
            continue
        for body in (obj, sc.objects['Sea bathing • '+str(k)]):
            keys = body.data.shape_keys
            private = keys.animation_data.action
            assert private.users == 1 and body.data.users == 1
            names = ['Knuckles • left', 'Knuckles • right', 'Cut and build']
            if k == BLUE:
                names.extend(('Upper arm • left', 'Upper arm • right'))
            if body == obj:
                names.extend(('Knuckles • index', 'Wet wool • drag', 'Wet wool • give',
                              'Armhole • bias binding'))
                if k == RED:
                    names.extend(('Pads • ball of foot', 'Pads • toe roots'))
                else:
                    names.append('Armhole • visor')
            for label in names:
                key = keys.key_blocks[label]
                fc = private.fcurves.find(key.path_from_id('value'))
                sample = 797. if label == 'Armhole • visor' else 856.
                assert fc and fc.evaluate(sample) > .001 and all(fc.evaluate(f) == 0. for f in WINDOW)
        assert obj.modifiers.find('Surface stretch') > 0
        slots = _jerseys(obj)
        assert len(slots) == (1 if k == BLUE else 2)
        for slot in slots:
            t = slot.material.node_tree
            assert slot.material.users == 1 and t.animation_data.action.users == 1
            _check_gate(t, DYE)
    return counts


def apply(sc):
    cast = {k: sc.objects[name] for k, name in ROLES.items()}
    if any(o.parent.animation_data.action.get(MARK) for o in cast.values()):
        return verify(sc)
    before = len(sc.objects)
    for k, body in cast.items():
        p = _read(body, k)
        n = _bake(p)
        if k in DECK:
            axes = {}
            _shape(p, body, axes)
            _shape(p, sc.objects['Sea bathing • '+str(k)], axes, trim=True)
            _finish_wool(body, k)
        p.rig.animation_data.action[MARK] = n
    assert len(sc.objects) == before
    return verify(sc)
