"""One tram hand at the open cart along the west wall.

Import just the clothed body and matching armature from TOWER. The actor is
animated in the rest coordinates of the two boards at the south end of the
cart. Local x runs west, y south, z up. No constraints, files or handlers
are needed when the animation plays.
"""
from pathlib import Path
from types import SimpleNamespace
import numpy as np

MAN = 'Service walk • tram hand'
RIG = 'Service walk • tram hand | performance'
ACTION = 'Checking the end boards'
PILES = 'The piles and scarfs • aged timber'
RAILS = 'Track and sleepers • along the seaward footing'
COURSE = 'North from Cliff House • coastal survey'
ORIGIN = np.array([-11.610, 36.480, 5.815])
SIDES = np.array([-1., -1., 1.])
UP = np.array([0., 0., 1.])
JOINTS = ('Pelvis', 'Lumbar', 'Ribs', 'Chest', 'Neck', 'Head',
          'Collar.L', 'Upper arm.L', 'Forearm.L', 'Hand.L', 'Thigh.L',
          'Shin.L', 'Foot.L', 'Collar.R', 'Upper arm.R', 'Forearm.R',
          'Hand.R', 'Thigh.R', 'Shin.R', 'Foot.R', 'Jaw', 'Lids upper',
          'Lids lower', 'Eye.L', 'Eye.R')
PARENT = (-1, 0, 1, 2, 3, 4, 3, 6, 7, 8, 0, 10, 11,
          3, 13, 14, 15, 0, 17, 18, 5, 5, 5, 5, 5)


def xyz(x, y, z):
    return np.stack(np.broadcast_arrays(x, y, z), -1)


def dot(a, b):
    return np.sum(a*b, -1)


def norm(v):
    return np.linalg.norm(v, axis=-1)


def unit(v):
    return v/np.maximum(norm(v), 1.e-12)[..., None]


def mv(a, b):
    return (a @ b[..., None])[..., 0]


def tr(a):
    return np.swapaxes(a, -1, -2)


def frame(a, b):
    x = unit(a)
    z = unit(np.cross(x, b))
    return np.stack([x, np.cross(z, x), z], axis=-1)


def rot(axis, degrees):
    t = np.deg2rad(degrees)
    p, q, r = np.moveaxis(unit(axis), -1, 0)
    s, h = np.sin(t), np.cos(t)
    return np.stack([
        xyz(h+p*p*(1.-h), p*q*(1.-h)-r*s, p*r*(1.-h)+q*s),
        xyz(q*p*(1.-h)+r*s, h+q*q*(1.-h), q*r*(1.-h)-p*s),
        xyz(r*p*(1.-h)-q*s, r*q*(1.-h)+p*s, h+r*r*(1.-h))], axis=-2)


def X(d):
    return rot(np.array([1., 0., 0.]), d)


def Y(d):
    return rot(np.array([0., 1., 0.]), d)


def Z(d):
    return rot(UP, d)


def ramp(x, a, b):
    u = np.clip((x-a)/(b-a), 0., 1.)
    return u*u*(3.-2.*u)


def path(f, knots):
    """Non-overshooting cubic segments at 24 fps."""
    a = np.array(knots, float)
    t, y = a[:, 0], a[:, 1:]
    dt = np.diff(t)[:, None]
    rates = np.diff(y, axis=0)/dt
    m = np.zeros_like(y)
    p, q = rates[:-1], rates[1:]
    k, h = 2.*dt[1:]+dt[:-1], dt[1:]+2.*dt[:-1]
    ok = p*q > 0.
    np.divide((k+h)*p*q, k*q+h*p, out=m[1:-1], where=ok)
    i = np.clip(np.searchsorted(t, f)-1, 0, len(t)-2)
    u = np.clip((f-t[i])[:, None]/dt[i], 0., 1.)
    val = y[i]+(y[i+1]-y[i])*(u*u*(3.-2.*u))
    return (val+u*(1.-u)*dt[i]*((1.-u)*m[i]-u*m[i+1])).T


def hinge(a, b, target, pole):
    """Use the same elbow or knee plane throughout each reach."""
    e = unit(target)
    out = unit(pole-dot(pole, e)[:, None]*e)
    l = np.clip(norm(target), abs(a-b)+.012, a+b-.002)
    along = (a*a-b*b+l*l)/(2.*l)
    v = e*along[:, None]+out*np.sqrt(a*a-along*along)[:, None]
    return v, e*l[:, None]-v


def _cap(v, tri, mat):
    """Reuse the ten hat rings and bindings for a low wool cap with a bill."""
    # Radii, centre height, forward pitch, visor projection and brow fullness.
    rings = [
        (.078, .102, .754, .002, .000, .000),
        (.107, .126, .757, .007, .026, .000),
        (.111, .130, .757, .014, .052, .000),
        (.111, .130, .763, .014, .052, .000),
        (.107, .126, .764, .007, .026, .000),
        (.107, .128, .774, .002, .000, .003),
        (.126, .146, .793, .012, .000, .014),
        (.117, .137, .826, .014, .000, .010),
        (.086, .103, .850, .008, .000, .007),
        (.001, .001, .864, .000, .000, .004)]
    bands = [(.108, .129, .763, .003, .000, .001),
             (.111, .132, .767, .002, .000, .002),
             (.114, .134, .777, .004, .000, .006),
             (.112, .132, .780, .004, .000, .006),
             (.112, .131, .758, .014, .052, .000),
             (.112, .131, .763, .014, .052, .000),
             (.110, .129, .765, .014, .052, .000)]
    for slot, rows in ((12, rings), (13, bands)):
        ids = np.unique(tri[mat == slot]).reshape(len(rows), 40)
        for idx, (rx, ry, h, lean, bill, peak) in zip(ids, rows):
            q = v[idx, :2]-v[idx, :2].mean(0)
            a, b = unit(q/np.ptp(q, axis=0)).T
            front = ramp(-b, .19, 1.)
            x = rx*a-.002
            y = -.055+ry*b-bill*front-peak
            z = h+lean*b-.0032*a+.0022*a*b
            v[idx] = xyz(x, y, z)
    # The day shirt's silk knot becomes a short neckcloth.
    ids = np.unique(tri[mat == 10])
    pivot = v[ids].mean(0)
    v[ids] = (v[ids]-pivot)*[.68, .56, 1.12]+pivot+[0., .009, -.002]


def _palm(m, s, j):
    """Fit a frame from this actor's palm, thumb and distal fingers."""
    q = m.v-m.sk[j, 0]
    near = q[m.w[:, j] > .7]
    d = norm(near)
    e = unit(near[d > np.percentile(d, 94.)].mean(0))
    n = np.linalg.svd(near-near.mean(0), full_matrices=False)[2][-1]
    if n[0]*s > 0.:
        n = -n
    h = frame(e, np.cross(n, e))
    ids = m.w[:, j] > .3
    x, u, z = (q[ids] @ h).T
    side = u*s
    # The right hand rests over the coping. The left comes onto the
    # underside of the sill. Both keep a small, unequal interphalangeal curl.
    thumb = ramp(side, .040, .069)*ramp(x, .018, .069)
    short = ramp(side, -.015, -.046)
    second = ramp(side, .013, .038)
    bent = x.copy()
    pad = z.copy()
    for pivot, angle in ((.171, 12.), (.138, 14.), (.104, 3.)):
        joint = pivot-.026*short-.003*second
        hinge_z = -.009+.011*short-.004*second
        a = np.deg2rad((angle+4.*short-2.*second)*ramp(x, joint-.01, joint+.01)*(1.-thumb))
        e, n = bent-joint, pad-hinge_z
        bent = joint+np.cos(a)*e-np.sin(a)*n
        pad = hinge_z+np.sin(a)*e+np.cos(a)*n
    bent -= .012*thumb
    side -= .010*thumb
    pad -= .006*thumb
    delta = xyz(bent-x, s*side-u, pad-z) @ h.T
    m.v[ids] += delta
    return h


def _grip(f):
    return ramp(f, 240., 224.)


def _curl(m):
    """Drape the four fingers of the right hand over the narrow rim."""
    h = m.hand[-1]
    select = m.w[:, 16] > .3
    t, u, z = ((m.v[select]-m.sk[16, 0]) @ h).T
    side = -u
    x, pad = t.copy(), z.copy()
    stay = ramp(side, .039, .054)
    short = ramp(side, -.009, -.036)
    index = ramp(side, .013, .036)
    for pivot, angle in ((.159, 13.), (.133, 28.), (.104, 3.)):
        joint = pivot-.021*short-.003*index
        hinge_z = -.005+.022*short-.005*index
        a = np.deg2rad((angle-3.*short-2.*index)*ramp(t, joint-.009, joint+.009)*(1.-stay))
        e, n = x-joint, pad-hinge_z
        x = joint+np.cos(a)*e-np.sin(a)*n
        pad = hinge_z+np.sin(a)*e+np.cos(a)*n
    delta = np.zeros_like(m.v)
    delta[select] = xyz(x-t, 0., pad-z) @ h.T
    return delta


def _fit(m):
    _cap(m.v, m.t, m.mat)
    m.hand = {s: _palm(m, s, j) for j, s in ((9, 1), (16, -1))}
    m.grip = _curl(m)
    m.boot = {}
    # Sole bottoms are set flat in shoe coordinates. Any shin influence
    # ends above the sole so the planted toes and heels cannot skate.
    for j in (12, 19):
        ix = (m.v[:, 2] < -.889) & (m.w[:, j] > .7)
        m.boot[j] = np.flatnonzero(ix)
        m.w[ix] = 0.
        m.w[ix, j] = 1.
        z = m.v[ix, 2]
        floor = z.min()
        m.v[ix, 2] = floor+(z-floor)*ramp(z, floor+.002, floor+.016)
    return m


def _feet(p, m):
    # Each shoe occupies a separate flat plank between the steel rails.
    # Heights and pitch are from the actual bevelled faces at each ankle.
    grain = frame(np.array([1., 0., .000039]), np.array([0., 1., -.00482865]))
    for s, j, x, y, h, angle in ((1, 10, .169, -.065, .00063008, 3.),
                                 (-1, 17, -.140, .122, -.00095581, -16.)):
        ankle = j+2
        bottom = m.v[m.boot[ankle], 2].min()-m.sk[ankle, 0, 2]
        # Allow 16 micrometres for linear interpolation at subframes.
        target = np.array([x, y, h+.000016-bottom/grain[2, 2]])
        hip = p.pos[:, j]
        thigh, shin = m.links[j], m.links[j+1]
        pole = xyz(s*.13+np.sin(np.deg2rad(angle)), -1., 0.)
        a, b = hinge(norm(thigh), norm(shin), target-hip, pole)
        p.axis[:, j] = frame(a, -b) @ frame(thigh, -shin).T
        p.axis[:, j+1] = frame(b, a) @ frame(shin, thigh).T
        p.axis[:, ankle] = grain @ Z(angle)
        p.pos[:, j+1] = hip+a
        p.pos[:, ankle] = hip+a+b
        p.error[ankle] = norm(p.pos[:, ankle]-target)


def _body(p, m):
    # Start at the top edge, follow the joint down and get a hand beneath
    # the sill. Knees take the load before he leans down. As he straightens
    # the shoulder and head lag behind the hips.
    f = p.f
    x, y, z, yaw, fold, lean = path(f, [
        (-3, -.010, .024, .914, -5., 11., -3.),
        (14, -.019, .019, .911, -9., 15., -4.),
        (33, -.008, .005, .917, -4., 13., -2.),
        (57, .022, -.001, .910, 4., 16., 3.),
        (79, .036, .009, .902, 9., 18., 5.),
        (98, .015, .042, .907, 4., 12., 1.),
        (116, .005, .071, .882, 1., 16., 2.),
        (139, .033, .121, .761, 9., 31., 9.),
        (157, .063, .139, .696, 15., 40., 13.),
        (171, .067, .143, .682, 16., 43., 15.),
        (183, .050, .130, .695, 13., 40., 12.),
        (195, .069, .139, .686, 17., 42., 15.),
        (204, .064, .141, .689, 16., 40., 14.),
        (220, .039, .096, .802, 11., 26., 9.),
        (235, .012, .046, .902, 3., 12., 3.),
        (248, -.015, .029, .915, -8., 9., -3.),
        (265, -.022, .040, .908, -10., 8., -4.),
        (278, -.009, .036, .913, -6., 6., -1.),
        (293, .007, .033, .909, 1., 10., 1.)])
    p.pos[:, 0] = xyz(x, y, z)
    for j, turn, bend, side in ((0, .32, .31, .28), (1, .56, .59, .53),
                                (2, .79, .83, .74), (3, 1., 1., 1.)):
        p.axis[:, j] = Z(yaw*turn) @ Y(lean*side) @ X(fold*bend)
        if j:
            p.attach(j)
    p.attach(10)
    p.attach(17)
    _feet(p, m)
    p.attach(6)
    p.attach(13)
    # Shoulder blade lift and protraction change with the reach.
    pro_l, up_l, pro_r, up_r = path(f, [
        (-2, 4., -3., 11., 11.), (27, 6., 0., 13., 13.),
        (63, 14., 5., 11., 10.), (91, 8., -1., 10., 8.),
        (121, 9., -3., 12., 10.), (148, 18., -6., 13., 16.),
        (170, 24., -11., 18., 22.), (185, 21., -9., 16., 20.),
        (198, 24., -11., 17., 21.), (219, 15., -6., 14., 14.),
        (240, 6., 1., 10., 9.), (258, 3., -2., 7., 7.),
        (273, -4., -4., 1., -2.), (293, 1., -2., 3., -2.)])
    for j, s, a, b in ((6, 1, pro_l, up_l), (13, -1, pro_r, up_r)):
        p.axis[:, j] = p.axis[:, 3] @ Z(-s*a) @ Y(-s*b)
        p.attach(j+1)


class _Pose:
    def __init__(self, m, frames):
        self.m, self.f = m, np.asarray(frames, float)
        self.axis = np.tile(np.eye(3), (len(self.f), len(JOINTS), 1, 1))
        self.pos = np.zeros(self.axis.shape[:-1])
        self.error = {}
        self.hand = {}

    def attach(self, j):
        b = PARENT[j]
        self.pos[:, j] = self.pos[:, b]+mv(self.axis[:, b], self.m.sk[j, 0]-self.m.sk[b, 0])


def _actor(v, t, mat, sk, w):
    m = SimpleNamespace(v=v.copy(), t=t, mat=mat, sk=sk, w=w.copy(),
                        links=sk[:, 1]-sk[:, 0])
    return _fit(m)


def _hand_frame(e, n):
    return frame(e, np.cross(n, e))


def _mark(m, s, xyz0, e, n):
    """Mark the wrist from the actual curled fingers at a contact."""
    j = 9 if s == 1 else 16
    x, y, z = xyz0
    a = _hand_frame(e, n) @ m.hand[s].T
    points = m.v+m.grip if s == -1 else m.v
    q = (points[m.w[:, j] > .68]-m.sk[j, 0]) @ a.T
    if s == -1:
        # In this frame the 7 mm bevel joins y=-.5235 to z=1.5395.
        # The diagonal between their two flats is y+z=1.009.
        h = z+q[:, 2]
        stop = np.minimum(-.5235, 1.009-h)-q[:, 1]
        y = stop[h < 1.5395].max()+.00086
    elif z < .80:
        # The lower edge is bevelled the opposite way. Index finger
        # underneath, ring finger and thumb against the face.
        h = z+q[:, 2]
        stop = np.minimum(-.491, h-.945)-q[:, 1]
        y = stop[h > .447].max()+.00090
    else:
        y = -.5235-q[:, 1].min()+.0006
    return (x, y, z, *e, *n)


def _reach(p, m, s, marks, poles):
    j = 7 if s == 1 else 14
    data = path(p.f, marks).T
    wrist, e, n = data[:, :3], data[:, 3:6], data[:, 6:]
    palm = _hand_frame(e, n)
    hand = palm @ m.hand[s].T
    pole = path(p.f, poles).T
    start = p.pos[:, j]
    u, v = m.links[j:j+2]
    a, b = hinge(norm(u), norm(v), wrist-start, pole)
    p.axis[:, j] = frame(a, b) @ frame(u, v).T
    normal = frame(b, a) @ frame(v, u).T
    # Carry pronation through the forearm. Leave a small amount for
    # deviation and extension at the wrist.
    carried = normal @ m.hand[s]
    e0, e1 = carried[:, :, 0], palm[:, :, 0]
    turn = np.cross(e0, e1)
    transported = rot(turn, np.rad2deg(np.arctan2(norm(turn), dot(e0, e1)))) @ carried
    u0, u1 = transported[:, :, 2], palm[:, :, 2]
    twist = np.rad2deg(np.unwrap(np.arctan2(dot(np.cross(u0, u1), e1), dot(u0, u1))))
    p.axis[:, j+1] = rot(b, .87*twist) @ normal
    p.axis[:, j+2] = hand
    p.pos[:, j+1] = start+a
    p.pos[:, j+2] = start+a+b
    p.error[j+2] = norm(p.pos[:, j+2]-wrist)
    p.hand[s] = (wrist, twist, np.rad2deg(np.arccos(np.clip(dot(e0, e1), -1., 1.))))


def _arms(p, m):
    # Right hand over the upper edge. He lets go only on regaining his
    # full height and uncurls the arm through the return, elbow first.
    # Let the index and ring fingers take the load on the flat, the little
    # finger on the bevel, with a slight arch through the middle finger.
    rim = _mark(m, -1, (-.237, 0., 1.43947), (.230498, -.517419, .824105),
                (-.337972, -.836755, -.430832))
    _reach(p, m, -1, [
        (0, *rim), (224, *rim),
        (231, -.249, -.397, 1.521, -.107, -.608, .759, .22, -.761, -.589),
        (238, -.269, -.325, 1.518, -.036, -.922, .293, .44, -.34, -.831),
        (245, -.283, -.315, 1.411, .13, -.97, .09, .71, .22, -.71),
        (253, -.340, -.285, 1.186, .09, -.85, -.52, .93, .25, -.35),
        (263, -.337, -.106, .934, .10, -.47, -.88, .95, .09, .07),
        (270, -.315, -.012, .909, .03, -.19, -.976, 1., -.08, -.04),
        (279, -.322, -.051, .906, .06, -.31, -.94, 1., -.08, 0.),
        (292, -.307, -.113, .909, .05, -.47, -.88, 1., .04, 0.)],
        [(0, -.48, .03, -1.), (43, -.61, .04, -1.), (90, -.71, -.06, -1.),
         (128, -.77, -.04, -1.), (170, -1., .11, -.77),
         (193, -1., .14, -.76), (231, -.72, .04, -.970),
         (246, -.74, .25, -.97), (259, -.55, .88, -.69),
         (270, -.42, 1., -.1), (292, -.34, 1., -.08)])
    # A short pass along the end board, then a deeper look under the
    # blackened sill. At 166–202 the fingers stay put while he tests it.
    # Run the two pads on opposite sides of the seam at z=1.237.
    board = _mark(m, 1, (.322, 0., 1.183711), (-.121396, -.851738, .509711),
                  (-.660273, -.314131, -.682174))
    sill = _mark(m, 1, (.392, 0., .574208), (-.13924, -.552376, -.821884),
                 (-.435966, -.711012, .551721))
    _reach(p, m, 1, [
        (-2, .267, -.133, .909, -.019, -.25, -.97, -1., -.16, -.03),
        (18, .251, -.177, .921, -.02, -.33, -.94, -1., -.09, -.05),
        (33, .293, -.161, .925, -.11, -.38, -.92, -1., -.09, .03),
        (43, .375, -.253, 1.012, -.10, -.84, -.48, -.94, -.11, -.39),
        (51, .399, -.299, 1.134, -.16, -.98, .16, -.90, -.19, -.47),
        (59, *board),
        (66, .344, *board[1:]), (77, .426, *board[1:]),
        (82, .430, *board[1:]), (88, .412, -.310, 1.173, -.17, -.98, .21, -.88, -.28, -.48),
        (98, .347, -.273, 1.056, -.12, -.92, -.38, -.92, -.32, -.10),
        (111, .339, -.237, .986, -.08, -.76, -.63, -.86, -.37, .24),
        (130, .371, -.252, .825, -.071, -.727, -.68, -.64, -.64, .44),
        (146, .409, -.291, .667, -.03, -.66, -.75, -.47, -.72, .49),
        (157, .407, -.321, .579, -.06, -.60, -.79, -.37, -.80, .51),
        (166, *sill), (202, *sill),
        (209, .415, -.314, .598, -.03, -.54, -.82, -.56, -.79, .46),
        (221, .392, -.223, .774, -.09, -.39, -.90, -.84, -.52, .19),
        (235, .301, -.122, .899, -.075, -.26, -.96, -.95, -.22, -.05),
        (246, .283, -.063, .931, -.064, -.19, -.98, -1., .13, -.11),
        (257, .271, -.123, .942, -.076, -.35, -.93, -.97, -.01, .014),
        (274, .246, -.159, .936, -.04, -.46, -.89, -1., -.066, .06),
        (292, .316, -.094, .920, -.06, -.26, -.96, -1., -.019, .02)],
        [(0, .51, 1., -.13), (28, .43, 1., -.08), (49, .73, .64, -.83),
         (63, .82, .19, -1.), (84, .71, .27, -.95), (110, .61, .79, -.43),
         (138, .37, 1., -.44), (157, .31, 1., -.55),
         (183, .35, 1., -.42), (197, .32, 1., -.52), (220, .72, .90, -.18),
         (242, .66, 1., -.10), (262, .56, .93, -.21), (293, .60, 1., -.14)])


def _watch(p, m):
    # Look at the seam before the free hand gets there. An anticipatory
    # glance into the box leads the release of the right hand.
    f = p.f
    p.attach(4)
    target = path(f, [
        (-2, -.21, -.83, 1.206), (17, -.124, -.64, 1.44),
        (28, -.064, -.531, 1.43), (37, .290, -.51, 1.28),
        (54, .296, -.516, 1.258), (62, .312, -.516, 1.245),
        (75, .403, -.518, 1.234),
        (85, .419, -.49, 1.18), (101, .355, -.491, .679),
        (126, .42, -.484, .510), (162, .376, -.493, .469),
        (177, .402, -.480, .509), (188, .439, -.486, .605),
        (198, .39, -.49, .541), (208, .28, -.532, .83),
        (220, .117, -.633, 1.387), (233, -.041, -.86, 1.378),
        (248, -.197, -.616, 1.253), (259, -.248, -.821, 1.177),
        (270, -.796, -2.75, 1.556), (282, -.578, -3.21, 1.46),
        (293, -.335, -1.67, 1.301)]).T
    vec = target-(p.pos[:, 4]+np.array([0., -.026, .095]))
    turn = np.rad2deg(np.arctan2(vec[:, 0], -vec[:, 1]))
    bend = np.rad2deg(np.arctan2(-vec[:, 2], norm(vec[:, :2])))
    lean = path(f, [(-2, -3.), (18, -4.), (42, 4.2), (69, 3.1), (95, 8.),
                    (150, 11.), (173, 16.), (191, 10.5), (205, 14.4),
                    (235, -2.), (254, -5.), (273, -2.), (293, 1.4)])[0]
    yaw = np.clip(turn*.77, -42., 53.)
    pitch = bend*.78
    p.axis[:, 4] = Z(.71*yaw) @ X(.76*pitch) @ Y(.77*lean)
    p.attach(5)
    p.axis[:, 5] = Z(yaw) @ X(pitch) @ Y(lean)
    for j in range(20, 25):
        p.attach(j)
        p.axis[:, j] = p.axis[:, 5]
    line = target-.5*(p.pos[:, 23]+p.pos[:, 24])
    local = mv(tr(p.axis[:, 5]), line)
    a = np.rad2deg(np.arctan2(local[:, 0], -local[:, 1]))
    b = np.rad2deg(np.arctan2(-local[:, 2], norm(local[:, :2])))
    for j in (23, 24):
        p.axis[:, j] = p.axis[:, 5] @ Z(np.clip(a, -17., 17.)) @ X(np.clip(b, -17., 23.))
    blink = sum(ramp(f, t-1.6, t)*ramp(f, t+2.72, t+.32) for t in (31, 113, 178, 229, 266))
    p.axis[:, 21] = p.axis[:, 5] @ X(23.*blink)
    p.axis[:, 22] = p.axis[:, 5] @ X(-7.*blink)


def _pose(m, frames):
    p = _Pose(m, frames)
    _body(p, m)
    _arms(p, m)
    _watch(p, m)
    return p


# Installation uses ordinary armature curves and a single finger shape.
# TOWER supplies the shirt, trousers, shoes, hair, cap, rig and skinning.
# Only the newly appended data is tailored or assigned new materials.
PALETTE = [
    ('Button boots', '392d25', .49),
    ('Hands and face', 'b07b5b', .61),
    ('Hazel', '473d34', .32),
    ('Palate', '47292b', .64),
    ('Ivory', 'cbb797', .63),
    ('Brows', '3b2b22', .70),
    ('Hair', '30231b', .57),
    ('Indigo drill', '4b5a61', .83),
    ('Work trousers', '3f3a36', .78),
    ('Cuffs and stand collar', '566166', .81),
    ('Neckcloth', '453831', .76),
    ('Horn buttons', '6d5942', .50),
    ('Cap', '373c3b', .77),
    ('Cap band', '292e2d', .63)]
BRACES = 'Crossed braces'


def _colour(code):
    v = np.array([int(code[i:i+2], 16)/255. for i in (0, 2, 4)])
    return tuple(np.r_[np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4), 1.])


def _braces(m, me, tree, bsdf, base):
    # The crossed bands are bound to this shirt's own surface coordinates.
    # Interpolate signed distances before taking the absolute value so the
    # narrow edges stay clear as the shoulders round over.
    x, y, z = m.v.T
    front = ramp(y, .042, -.079)
    back = -.059+.196*ramp(z, .074, .522)
    lane = (1.-front)*back+front*(.108+.026*ramp(z, .14, .52))
    chest = ramp(abs(x), .223, .174)*ramp(z, .071, .118)
    chest *= ramp(m.w[:, [7, 8, 14, 15]].sum(1), .48, .12)
    coords = xyz(x-lane, x+lane, chest)
    attr = me.attributes.new(BRACES, 'FLOAT_VECTOR', 'POINT')
    attr.data.foreach_set('vector', np.ascontiguousarray(coords, 'f').ravel())
    def node(kind, u, v):
        a = tree.nodes.new(kind)
        a.location = (u, v)
        return a
    def op(kind, u, v, a, b=None):
        n = node('ShaderNodeMath', u, v)
        n.operation = kind
        tree.links.new(a, n.inputs[0])
        if isinstance(b, float):
            n.inputs[1].default_value = b
        elif b is not None:
            tree.links.new(b, n.inputs[1])
        return n.outputs[0]
    stencil = node('ShaderNodeAttribute', -1550, 190)
    stencil.attribute_name = BRACES
    split = node('ShaderNodeSeparateXYZ', -1340, 190)
    tree.links.new(stencil.outputs['Vector'], split.inputs[0])
    a = op('ABSOLUTE', -1120, 370, split.outputs[0])
    b = op('ABSOLUTE', -1120, 180, split.outputs[1])
    distance = op('MINIMUM', -922, 304, a, b)
    web = op('LESS_THAN', -713, 295, distance, .019)
    shade = op('MULTIPLY', -508, 177, web, split.outputs[2])
    mix = node('ShaderNodeMixRGB', -296, 161)
    mix.inputs[1].default_value = base
    mix.inputs[2].default_value = _colour('372e26')
    tree.links.new(shade, mix.inputs[0])
    tree.links.new(mix.outputs[0], bsdf.inputs['Base Color'])


def _wardrobe(m, me):
    import bpy
    assert len(me.materials) == len(PALETTE)
    for i, (title, colour, roughness) in enumerate(PALETTE):
        mat = bpy.data.materials.new('Tram hand • '+title)
        mat.use_nodes = True
        a = mat.node_tree.nodes.get('Principled BSDF')
        base = _colour(colour)
        mat.diffuse_color = base
        a.inputs['Base Color'].default_value = base
        a.inputs['Roughness'].default_value = roughness
        a.inputs['Specular IOR Level'].default_value = .32 if i in (0, 2, 11) else .21
        if i in (7, 8, 9, 10, 12, 13):
            a.inputs['Sheen Weight'].default_value = .124
        if i == 7:
            _braces(m, me, mat.node_tree, a, base)
        me.materials[i] = mat
    # Turn the trouser cuffs from the trouser cloth.
    cuff = (m.mat == 9) & (m.v[m.t, 2].mean(1) < -.65)
    if cuff.any():
        data = m.mat.copy()
        data[cuff] = 8
        me.polygons.foreach_set('material_index', data)


def _source(sc):
    import bpy
    tower = Path(__file__).resolve().parent.parent/'scene'/'TOWER.blend'
    libraries = {library.as_pointer() for library in bpy.data.libraries}
    classes = (bpy.data.materials, bpy.data.node_groups, bpy.data.images)
    keep = [{v.as_pointer() for v in group} for group in classes]
    with bpy.data.libraries.load(str(tower), link=False) as (source, dest):
        dest.meshes = ['Study · sm01']
        dest.armatures = ['Performers • sm01']
    me = dest.meshes[0]
    arm = dest.armatures[0]
    assert not me.users and not arm.users and not me.shape_keys
    me.name, arm.name = MAN, RIG
    body = bpy.data.objects.new(MAN, me)
    rig = bpy.data.objects.new(RIG, arm)
    collection = sc.objects[PILES].users_collection[0]
    for obj in (rig, body):
        collection.objects.link(obj)
    body.parent = rig
    rig.rotation_euler.z = np.pi
    rig.display_type = 'WIRE'
    mod = body.modifiers.new('Working clothes', 'ARMATURE')
    mod.object = rig
    mod.use_deform_preserve_volume = True
    body.visible_shadow = True
    body.cycles.use_deform_motion = True
    assert tuple(body.vertex_groups.keys()) == JOINTS
    v = np.empty((len(me.vertices), 3), 'f')
    me.vertices.foreach_get('co', v.ravel())
    t = np.empty((len(me.polygons), 3), 'i')
    me.polygons.foreach_get('vertices', t.ravel())
    mat = np.empty(len(t), 'i')
    me.polygons.foreach_get('material_index', mat)
    sk = np.array([[arm.bones[n].head_local[:], arm.bones[n].tail_local[:]] for n in JOINTS])
    w = np.zeros((len(v), len(JOINTS)))
    for vertex in me.vertices:
        for link in vertex.groups:
            w[vertex.index, link.group] = link.weight
    m = _actor(v.astype(float), t, mat, sk, w)
    for ankle, ids in m.boot.items():
        for j in np.where(w[ids].max(0) > 0.)[0]:
            if j != ankle:
                body.vertex_groups[int(j)].remove(ids.tolist())
        body.vertex_groups[ankle].add(ids.tolist(), 1., 'REPLACE')
    me.vertices.foreach_set('co', np.ascontiguousarray(m.v, 'f').ravel())
    _wardrobe(m, me)
    me.update()
    # The day clothes' image-based materials have no users here. Drop
    # these new, unused imports only, leaving all GALE data untouched.
    for group, old in zip(classes, keep):
        for item in list(group):
            if item.as_pointer() not in old and item.users == 0:
                group.remove(item)
    for library in list(bpy.data.libraries):
        if library.as_pointer() not in libraries:
            assert not library.users_id, library.name
            bpy.data.libraries.remove(library)
    return m, body, rig


def _action(owner, name):
    import bpy
    ad = owner.animation_data_create()
    ad.action = bpy.data.actions.new(name)
    return ad


def _curves(ad, label, path_name, times, values):
    import bpy
    linear = bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    for i, col in enumerate(values.T):
        fc = ad.action.fcurves.new(path_name, index=i, action_group=label)
        k = fc.keyframe_points
        k.add(len(times))
        k.foreach_set('co', np.column_stack((times, col)).astype('f').ravel())
        k.foreach_set('interpolation', np.full(len(times), linear, 'i'))
        fc.update()
        assert len(k) == len(times)
    if hasattr(ad, 'action_slot') and not ad.action_slot:
        ad.action_slot = ad.action.slots[0]


def _install(body, rig, p):
    from mathutils import Matrix
    ad = _action(rig, ACTION)
    _curves(ad, 'Footing', 'location', p.f, ORIGIN+SIDES*p.pos[:, 0])
    for j, name in enumerate(JOINTS):
        # Use the rest armature while the new object's pose channels are
        # still pending evaluation. Their native default is quaternion.
        bone = rig.data.bones[name]
        parent = PARENT[j]
        mat = p.axis[:, j]
        if parent >= 0:
            assert bone.parent.name == JOINTS[parent]
            mat = tr(p.axis[:, parent]) @ mat
        if np.max(abs(mat-np.eye(3))) < 1.e-8:
            continue
        rest = np.asarray(bone.matrix_local.to_3x3())
        q = np.array([Matrix(a).to_quaternion()[:] for a in rest.T @ mat @ rest])
        cosine = dot(q[1:], q[:-1])
        assert np.min(abs(cosine)) > .985
        q[1:] *= np.cumprod(np.sign(cosine))[:, None]
        _curves(ad, name, f'pose.bones["{name}"].rotation_quaternion', p.f, q)
    ad.action.update_tag()
    rig.update_tag()
    body.shape_key_add(name='Basis', from_mix=False)
    key = body.shape_key_add(name='Grip • rim', from_mix=False)
    key.data.foreach_set('co', np.ascontiguousarray(p.m.v+p.m.grip, 'f').ravel())
    ad = _action(body.data.shape_keys, 'Fingers off the rim')
    take = (p.f >= 224.) & (p.f <= 240.)
    _curves(ad, 'Release', key.path_from_id('value'), p.f[take], _grip(p.f[take])[:, None])
    ad.action.update_tag()
    body.data.shape_keys.update_tag()
    body.data.update()


def verify(sc):
    body, rig = sc.objects[MAN], sc.objects[RIG]
    assert body.parent == rig and body.type == 'MESH' and rig.type == 'ARMATURE'
    assert not body.hide_render and body.visible_shadow
    assert body.modifiers['Working clothes'].object == rig
    assert body.data.users == 1 and rig.data.users == 1
    assert body.data.attributes.get(BRACES)
    assert all(m and m.users == 1 for m in body.data.materials)
    assert all(link.is_valid for m in body.data.materials for link in m.node_tree.links)
    keys = body.data.shape_keys
    fc = keys.animation_data.action.fcurves.find(keys.key_blocks['Grip • rim'].path_from_id('value'))
    assert fc and fc.evaluate(224.) == 1. and fc.evaluate(240.) == 0.
    curves = rig.animation_data.action.fcurves
    assert len(curves) == 99
    for fc in curves:
        assert len(fc.keyframe_points) == 579 and fc.range()[:] == (0., 289.)
    assert rig.get('Cart inspection') and not (rig.library or body.library)
    return len(curves)


def apply(sc):
    if MAN in sc.objects or RIG in sc.objects:
        return verify(sc)
    assert PILES in sc.objects and RAILS in sc.objects
    before = len(sc.objects)
    m, body, rig = _source(sc)
    # Half-frame samples include the shutter on each side of this shot.
    p = _pose(m, np.arange(0., 289.01, .5))
    assert max(np.max(x) for x in p.error.values()) < 1.e-6
    _install(body, rig, p)
    # Keep the camera view clean in solid mode, as for the TOWER performers.
    for layer in sc.view_layers:
        if rig.name in layer.objects:
            rig.hide_set(True, view_layer=layer)
    rig['Cart inspection'] = True
    assert len(sc.objects) == before+2
    return verify(sc)
