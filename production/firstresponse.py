"""Six witnesses to the spring dive, between the board flex and the cut.

Keep the blocking, camera and timing of the first pass. Work in the
individual rig frames (left, behind and up, in metres).
"""
import numpy as np

from slowpull import X, Y, Z, basis, blend, inverse, line, matrix, move, unit, xyz
from swanfall import pose
from toboggan import _BONES, _ease, _rows, _through


NAMES = {
    540: 'Deck • hip  ·  540',
    541: 'Deck • speak  ·  541',
    542: 'Deck • back  ·  542',
    543: 'Deck • explain  ·  543',
    544: 'Deck • hip  ·  544',
    445: 'Paddling their feet  ·  445',
}


def _pulse(f, t, width):
    return np.exp(-((f-t)/width)**2)


def _bounds(k):
    # The seated rig was keyed every third frame, the others every fourth.
    # Both spans are strictly inside the protected F389 and F505 shutters.
    return (391., 502.) if k == 445 else (393., 501.)


def _dot(a, b):
    return np.sum(a*b, axis=-1)


def _angles(d):
    x, y, z = d.T
    return np.rad2deg(np.arctan2(x, -y)), np.rad2deg(np.arctan2(z, np.hypot(x, y)))


def _elbow(a, b, goal, pole, exact=False):
    """The upper and lower segment vectors in the chosen bending plane."""
    axis = unit(goal)
    out = unit(pole - axis*_dot(axis, pole)[:, None])
    distance = np.linalg.norm(goal, axis=1)
    if exact:
        assert (distance < a+b).all() and (distance > abs(a-b)).all()
    else:
        # Smooth the last centimetre of extension so a free elbow never snaps.
        x = distance - (a+b-.0025)
        distance -= np.where(x > .010, x, np.maximum(x+.010, 0.)**2/.040)
    reach = (distance**2+a*a-b*b)/(2.*distance)
    upper = axis*reach[:, None]+out*np.sqrt(np.maximum(0., a*a-reach**2))[:, None]
    return upper, axis*distance[:, None]-upper


class _Bather:
    def __init__(self, f, sk, loc, root, q):
        self.f = f
        self.sk = sk
        self.loc = loc.copy()
        self.root = matrix(root)
        self.q = q.copy()
        self.old, self.axes = pose(sk, q)
        self.limbs = sk[:, 1]-sk[:, 0]
        self.length = np.linalg.norm(self.limbs, axis=1)

    def change(self, j, axes, weight):
        self.q[:, j] = blend(self.q[:, j], axes, weight)

    def rotate(self, j, delta):
        self.change(j, delta @ matrix(self.q[:, j]), np.ones_like(self.f))

    def balance(self, keys):
        """Move the weight through the stationary soles. Preserve toe direction."""
        x, y, z, turn, cant = _through(self.f, keys)
        shift = xyz(x, y, z)*.001
        self.loc += move(self.root, shift)
        pelvis = Z(turn) @ Y(cant) @ self.axes[:, 0]
        self.change(0, pelvis, np.ones_like(self.f))
        for j in (10, 17):
            a = self.old[:, j+1]-self.old[:, j]
            b = self.old[:, j+2]-self.old[:, j+1]
            hip = move(pelvis, self.sk[j, 0])+shift
            axis = unit(a+b)
            front = a-axis*_dot(axis, a)[:, None]
            u, v = _elbow(*self.length[j:j+2], self.old[:, j+2]-hip, front, True)
            up = basis(u, -v) @ inverse(basis(a, -b)) @ self.axes[:, j]
            down = basis(v, u) @ inverse(basis(b, a)) @ self.axes[:, j+1]
            self.change(j, inverse(pelvis) @ up, np.ones_like(self.f))
            self.change(j+1, inverse(up) @ down, np.ones_like(self.f))
            self.change(j+2, inverse(down) @ self.axes[:, j+2], np.ones_like(self.f))

    def torso(self, keys):
        yaw, lean, roll = _through(self.f, keys)
        for j, a, b in ((1, .21, .27), (2, .43, .41), (3, .36, .32)):
            self.rotate(j, Z(a*yaw) @ X(b*lean) @ Y(b*roll))

    def loose(self, s, opening, forward, lift=0., lead=0., swing=0., flex=0.):
        """Let the suspended upper arm lag behind the turn of the shoulders."""
        j = 7 if s > 0 else 14
        self.rotate(j-1, Z(-s*lead) @ Y(-s*lift))
        _, r = pose(self.sk, self.q)
        change = r[:, j-1] @ inverse(self.axes[:, j-1])
        yaw, _ = _angles(move(change, [0., -1., 0.]))
        down = Z(.68*yaw) @ X(-forward) @ Y(-s*opening) @ self.axes[:, j]
        self.change(j, inverse(r[:, j-1]) @ down, np.ones_like(self.f))
        self.rotate(j+1, X(-swing))
        self.rotate(j+2, X(-flex))

    def hold(self, s, wrist, weight, hand=None, pole=None, sweep=None):
        """Carry the forearm's original twist to a fixed hand or hip rest."""
        j = 7 if s > 0 else 14
        p, r = pose(self.sk, self.q)
        a = self.old[:, j+1]-self.old[:, j]
        b = self.old[:, j+2]-self.old[:, j+1]
        if pole is None:
            pole = self.old[:, j+1]-p[:, j]
        if sweep is not None:
            # Let the elbow swing about the shoulder-to-wrist line.
            angle = np.deg2rad(sweep)[:, None]
            axis = unit(wrist-p[:, j])
            pole = np.cos(angle)*pole + np.sin(angle)*np.cross(axis, pole)
        u, v = _elbow(*self.length[j:j+2], wrist-p[:, j], pole)
        up = basis(u, v) @ inverse(basis(a, b)) @ self.axes[:, j]
        low = basis(v, -u) @ inverse(basis(b, -a)) @ self.axes[:, j+1]
        palm = self.axes[:, j+2] if hand is None else hand
        self.change(j, inverse(r[:, j-1]) @ up, weight)
        self.change(j+1, inverse(up) @ low, weight)
        self.change(j+2, inverse(low) @ palm, weight)

    def reach(self, s, keys, window, pole, lift, lead):
        """A free wrist arc with independent pronation, flexion and deviation."""
        w = line(self.f, *window)
        j = 7 if s > 0 else 14
        x, y, z, spin, flex, tip = _through(self.f, keys)
        collar = Z(-s*lead) @ Y(-s*lift)
        p, r = pose(self.sk, self.q)
        shoulder = p[:, j-1]+move(r[:, 3] @ collar, self.sk[j, 0]-self.sk[j-1, 0])
        target = xyz(s*x, y, z)*.001
        u, v = _elbow(*self.length[j:j+2], target-shoulder, np.asarray(pole)*[s, 1., 1.])
        a, b, h = self.limbs[j:j+3]
        neutral = inverse(basis(a, b))
        elbow = X(np.rad2deg(np.arccos(unit(a) @ unit(b)))) @ neutral
        palm = inverse(basis(h, -neutral[1]))
        up = basis(u, v) @ neutral
        frame = basis(v, -u)
        low = frame @ Z(.34*s*spin) @ elbow
        hand = frame @ Z(s*spin) @ X(-flex) @ Y(s*tip) @ palm
        self.change(j-1, collar, w)
        self.change(j, inverse(r[:, 3] @ collar) @ up, w)
        self.change(j+1, inverse(up) @ low, w)
        self.change(j+2, inverse(low) @ hand, w)

    def look(self, keys, window, delay, blink=(), voice=()):
        """A moving sightline in actor coordinates. The eyes lead the head.

        Keys give azimuth, elevation, distance, head cant and chin adjustment.
        The near marks include convergence between the two eyes.
        """
        f = self.f
        w = line(f, *window)
        a, b, c, d = window
        eyes = line(f, a-1.75, b-3., c-1., d-2.)
        p, r = pose(self.sk, self.q)
        h, v, _, cant, nod = _through(f-delay, keys)
        gaze = move(Z(h) @ X(-v), [0., -1., 0.])
        turn, pitch = _angles(move(inverse(r[:, 3]), gaze))
        turn = np.clip(turn*.815, -55., 55.)
        pitch = np.clip(pitch*.807+nod, -31., 34.)
        for j, u, t in ((4, .43, .47), (5, .57, .53)):
            self.change(j, Z(u*turn) @ X(-u*pitch) @ Y(t*cant), w)
        p, r = pose(self.sk, self.q)
        az, el, dist, _, _ = _through(f, keys)
        aim = .5*(p[:, 23]+p[:, 24])+move(Z(az) @ X(-el), [0., -1., 0.])*dist[:, None]
        for j in (23, 24):
            h, v = _angles(move(inverse(r[:, 5]), aim-p[:, j]))
            self.change(j, Z(np.clip(h, -19., 19.)) @ X(-np.clip(v, -14., 14.)), eyes)
        close = .09*w
        for t, amount in blink:
            close = np.maximum(close, amount*line(f, t-1.9, t, t+.54, t+3.2))
        for j, angle in ((21, 24.7), (22, -8.9)):
            current = np.abs(self.q[:, j, 1])
            self.change(j, X(angle*close), (np.sin(np.deg2rad(abs(angle)*close*.5)) > current).astype(float))
        if voice:
            opening = sum(value*_pulse(f, t, width) for t, width, value in voice)
            self.rotate(20, X(w*opening))


def _at_the_ring(a):
    # Follow the takeoff, rock back onto the right heel as the spray lifts,
    # then turn to the woman beside her. One palm stays against the skirt.
    f = a.f
    a.balance([
        (397, 0, 0, 0, 0, 0), (408, 22, -8, -5, 1.9, -.8),
        (422, 32, -26, -15, 3.3, -1.9), (433, -17, 10, -28, 2.6, 1.8),
        (443, -49, 19, -9, -1.3, 2.6), (461, -63, 5, -12, -4.4, 2.3),
        (479, -26, -7, -6, -1.5, .9), (496, 0, 0, 0, 0, 0)])
    a.torso([
        (399, 0, 0, 0), (411, 4, -1.9, 1.6), (423, 13, 6.8, 3.1),
        (429, 22, 2.5, .2), (436, 19, -7.1, -4.5), (443, 5, -2.7, -2.5),
        (459, -20, 7.5, -4.2), (466, -18, 4.1, -3.3), (483, -6, 1.7, .6),
        (495, 0, 0, 0)])
    x, y, z = _through(f, [
        (402, 235, -122, 120), (420, 235, -119, 119),
        (432, 244, -112, 123), (444, 237, -113, 145),
        (460, 228, -127, 134), (481, 235, -124, 121)])
    # Let the thumb slide over the moving contour as the cloth gathers.
    tuck, = _through(f, [(402, 16.9), (417, 16.2), (425, 12.4), (433, 5.7),
                         (442, 13.), (452, 12.), (465, 10.8), (479, 12.2), (488, 14.8)])
    a.hold(1, xyz(x-tuck, y+tuck, z)*.001, line(f, 401, 410, 488, 501))
    back = line(f, 422, 433, 453, 476)
    clear = line(f, 416, 438, 487, 501)
    a.loose(-1, 11.8*clear, 6.3*clear, .9*back)
    a.reach(-1, [
        (396.25, 194, -190, 132, 6, -5, -3), (408.5, 88, -187, 239, 18, 2, 5),
        (420, 66, -301, 282, 38, 8, 4), (426, 38, -297, 218, 27, -2, 1),
        (434, 58, -236, 243, -9, 7, -4), (442, 105, -248, 212, -13, 4, 3),
        (450, 147, -299, 264, 11, 1, 8), (456, 167, -319, 315, 31, 9, 5),
        (465, 211, -292, 239, 26, 2, -7), (475, 222, -211, 142, -7, -3, 0)],
        (396.25, 410.5, 461, 478), (.81, .31, -1.), 2.3+3.3*back, 6.2+3.6*back)
    a.look([
        (399, 69, 2, 8, 4, 0), (408, 63, -2, 8.8, 2, 1.3),
        (419, 58, -15, 9.3, 4, -1.9), (424, 58, -14, 9.3, 3.1, -2.4),
        (432, 56, -9, 9.5, -.5, 3.8), (438, 54, -11, 9.7, -2.8, .9),
        (447, -22, -8, 2., -4.1, -1.7), (455, -72.5, 4.5, 1., -6.6, .7),
        (461, -70.9, 3.2, 1., -3.4, -4.3), (468, -73.5, 5.3, 1., -4.2, 1.8),
        (477, -72, 2., 1., -.5, .3), (492, -13, -19, 6, 1, 0)],
        (403, 416, 476, 495), 2.3, ((430.2, .56), (447.8, 1.)),
        ((429.3, 3.8, 5.4), (436.7, 3.1, 8.4), (453., 2.8, 5.3),
         (459.4, 2.6, 6.4), (465.1, 2.3, 4.5)))


def _opposite(a):
    # Leave the earlier shake of her wet left hand intact. Her friend's
    # gaze draws her back to the water a moment before she lifts her right.
    f = a.f
    a.balance([
        (403, 0, 0, 0, 0, 0), (414, 21, -12, -8, 2.3, -1.4),
        (424, -7, -11, -19, -.8, .4), (437, -68, 20, -27, -3.1, 2.6),
        (449, -59, 18, -8, -1.9, 2.3), (461, -22, -9, -14, .5, .7),
        (481, 8, -6, -6, .7, -.4), (497, 0, 0, 0, 0, 0)])
    a.torso([
        (403, 0, 0, 0), (414, 8.9, -1.7, 3.7), (421, 5.4, 4.3, 2.8),
        (427, -6.7, 7.6, -3.7), (435, -12.1, .2, -7.1),
        (441, -8.3, -4.5, -3.), (450, 6.2, 2.1, 2.8),
        (459, 12.6, 6.3, 3.6), (468, 9.4, 1.7, 2.3), (492, 0, 0, 0)])
    clear = line(f, 417, 438, 492, 501)
    lift = line(f, 422, 429, 436, 447)
    swing = line(f, 427, 438, 443, 459)
    a.loose(1, 10.2*clear+5.1*swing, 6.3*clear-7.8*swing,
            2.1*lift, -1.8*swing, 4.8*line(f, 440, 454, 460, 474), 6.3*swing)
    a.loose(-1, 11.9*line(f, 415, 435, 462, 481), 6.2*line(f, 414, 429, 461, 478))
    a.reach(-1, [
        (423, 271, -196, 114, 11, -3, -2), (430, 214, -274, 256, -12, -2, 1),
        (435, 142, -283, 386, -21, 2, 8), (439, 127, -239, 424, -15, 12, 5),
        (445, 122, -251, 364, -2, 8, -3), (454, 211, -309, 263, 14, -6, 1),
        (465, 227, -219, 151, 17, -1, -3)],
        (423, 435, 450, 466), (.68, .27, -1.), 2.1+4.*lift, 5.3+2.9*lift)
    a.look([
        (408, 48, -4, 1, 2.8, .4), (415, 42.5, -4.7, 1, 1.9, -1.3),
        (422, 4, -15, 9.8, -.8, -2.4), (427, 3, -13, 10., -4.6, -5.6),
        (435, 3, -8.9, 10., -5.1, 2.4), (441, 1, -11, 10., -3.7, 2.9),
        (450, 46.1, -5.4, 1.1, 1.7, -.7), (457, 50., -7.1, 1.1, 5.1, -4.9),
        (464, 49.5, -4.8, 1.1, 4.2, 1.2), (479, 33, -6, 1., .8, .5)],
        (406, 416, 467, 487), 2., ((433.6, .82), (460.3, .57)),
        ((427.1, 2.4, 4.3), (433.2, 4.2, 7.6), (440.4, 2.6, 5.3),
         (451.8, 2.6, 5.5), (457.3, 2.1, 6.1)))


def _unclasp(a):
    # A long look over the edge. Release the near arm to balance the lean,
    # then let it swing under its own weight as his knees straighten again.
    f = a.f
    a.balance([
        (394, 0, 0, 0, 0, 0), (406, -18, -13, -8, 1.5, .7),
        (423, -55, -38, -24, 2.8, 2.1), (432, -51, -31, -34, 2.1, 1.7),
        (446, 7, 8, -11, -.8, -.5), (466, 48, 27, -13, -1.6, -1.7),
        (480, 31, 12, -6, -.8, -.5), (496, 0, 0, 0, 0, 0)])
    a.torso([
        (394, 0, 0, 0), (405, 4.2, -1.4, .5), (418, 6.1, 3.4, -2.6),
        (427, 12.1, 10.4, -4.7), (435, 15.3, 11.6, -3.2),
        (446, 12.6, 2.8, 2.1), (455, 9.7, -.3, 2.8),
        (472, 8.3, 5.4, .8), (493, 0, 0, 0)])
    reach = line(f, 394, 403, 487, 501)
    x, y, z = _through(f, [
        (398, -98, 208, 79), (414, -123, 215, 98),
        (424, -139, 185, 132), (437, -171, 161, 148),
        (453, -152, 178, 115), (474, -117, 191, 94), (487, -98, 209, 83)])
    back = 21.*line(f, 397, 415, 483, 500)+8.*line(f, 434, 448, 458, 473)
    a.hold(-1, xyz(x, y, z)*.001, reach, sweep=back)
    opening = line(f, 415, 431, 472, 489)
    a.rotate(6, Y(-2.1*opening) @ Z(-3.8*opening))
    x, y, z = _through(f, [
        (401, 98, 145, 47), (413, 104, 151, 55), (420, 153, 174, 64),
        (427, 268, 154, 51), (433, 341, 24, 11), (439, 335, -137, 2),
        (445, 301, -221, 21), (454, 292, -139, -6), (464, 314, 16, 4),
        (473, 282, 139, 49), (481, 176, 154, 61), (488, 98, 144, 46)])
    p, _ = pose(a.sk, a.q)
    pole = a.old[:, 8]-p[:, 7]+xyz(.087*opening, .103*opening, 0.)
    back = -43.*line(f, 394, 410, 420, 436)-34.*line(f, 462, 478, 484, 500)
    a.hold(1, xyz(x, y, z)*.001, reach, pole=pole, sweep=back)
    swing = line(f, 429, 439, 444, 459)
    a.change(9, X(5.-9.*swing) @ Y(-4.-3.*swing) @ Z(-6.), opening)
    a.look([
        (394, 27, -22, 7., 3.3, .1), (402, 57, .5, 10., 3.8, 1.9),
        (411, 51, -3, 10., 1.5, -.2), (420, 46, -13, 11., -1.7, -3.7),
        (429, 46, -12, 11., -3.7, -2.2), (435, 45, -9.3, 11., -4.2, 1.1),
        (446, 41, -13.5, 12., -2.1, -1.8), (454, 37, -12.1, 12., 1.3, 2.2),
        (467, 42, -12.3, 12., 3.2, -2.9), (483, 34, -13, 11., 1.3, -.3)],
        (395, 405, 477, 494), 2.6, ((405.5, .51), (451.7, .94)),
        ((436.3, 4.8, 3.8), (455.3, 3.6, 2.6)))


def _explaining(a):
    # He is still following the swimmer below. A late, open-handed aside
    # to his neighbour starts after the water has already risen.
    f = a.f
    a.balance([
        (406, 0, 0, 0, 0, 0), (418, -38, 12, -9, -1.6, 1.2),
        (430, -52, 33, -16, -1.9, 2.), (443, 16, -15, -21, 2.4, -.4),
        (453, 59, -27, -12, 3.7, -2.8), (470, 46, -16, -8, 1.3, -1.6),
        (489, 0, 0, 0, 0, 0)])
    a.torso([
        (407, 0, 0, 0), (419, -5.1, 1.9, -4.2), (430, -9.3, -3.4, -6.3),
        (436, -3.8, -2.5, -.1), (448, 10.3, 6.8, 4.8), (457, 14.2, 4.7, 3.8),
        (466, 8.2, 5.3, 1.1), (483, 0, 0, 0)])
    clear = line(f, 413, 436, 490, 501)
    indicate = line(f, 430, 444, 455, 471)
    a.loose(1, 9.9*clear+4.7*indicate, 6.5*clear+4.8*indicate,
            1.8*indicate, 2.4*indicate, 6.*indicate, -2.1*indicate)
    a.loose(-1, 11.7*line(f, 414, 435, 478, 493), 7.4*line(f, 412, 433, 470, 490))
    a.reach(-1, [
        (425, 295, -170, 81, 4, 2, 5), (436, 354, -298, 163, 35, 1, -5),
        (444, 371, -349, 291, 61, 7, 2), (450, 334, -315, 231, 54, -4, 1),
        (456, 301, -346, 268, 65, 5, 1), (464, 278, -297, 175, 36, -6, -4),
        (474, 268, -184, 98, 21, 2, 0)],
        (425, 440, 460, 476), (.71, .3, -1.), 1.2+2.6*indicate, 3.1+3.5*indicate)
    a.look([
        (410, -32, -27, 6., -3.7, -1.1), (417, -27, -24, 6., -2.4, -1.9),
        (424, 6, -13, 12., 1.6, .8), (434, 5, -8.6, 12., 3.1, 3.1),
        (441, 3, -11, 12., 1.3, -2.3), (448, 25, -1.3, 1.7, 5.2, 3.8),
        (453, 27, -3.1, 1.6, 4.7, -3.1), (460, 26, -.6, 1.6, 2.3, 2.4),
        (468, 2, -11, 13., .8, -.3), (483, -2, -4, 9., -.3, 1.2)],
        (411, 421, 472, 485), 2.2, ((442.8, .8),),
        ((434., 3.2, 4.3), (446.1, 3.3, 7.6), (451.9, 2., 4.8), (456.4, 2.1, 5.8)))


def _by_the_steps(a):
    # The far man has his own view past the chute. He first looks towards
    # the end of the board, then turns to the ring on the water.
    f = a.f
    a.balance([
        (401, 0, 0, 0, 0, 0), (416, -46, -13, -9, -.5, 1.2),
        (426, -37, -21, -7, 1.2, .7), (445, 52, -29, -25, 4.6, -2.9),
        (464, 36, 13, -12, 3.2, -1.7), (477, 15, 9, -7, 1.1, -.5),
        (494, 0, 0, 0, 0, 0)])
    a.torso([
        (397, 0, 0, 0), (411, -3.2, 5.8, -2.3), (422, .3, 2.4, -3.7),
        (437, 17., 6.1, 4.7), (449, 20., 8.6, 5.1), (463, 14.8, 2.7, 2.1),
        (478, 2.6, 3.7, -1.8), (495, 0, 0, 0)])
    w = line(f, 393, 399.5, 491, 501)
    x, y, z = _through(f, [
        (402, -241, -114, 137), (417, -245, -119, 142),
        (438, -237, -128, 164), (449, -238, -127, 157),
        (471, -248, -113, 139), (487, -245, -112, 139)])
    ease, = _through(f, [(402, 11.8), (420, 5.9), (430, 7.5), (440, 5.5),
                         (454, 8.2), (465, 7.2), (481, 9.6)])
    a.hold(-1, xyz(x-ease, y-ease, z)*.001, w)
    loose = line(f, 394.25, 402., 489, 501)
    shrug = line(f, 424, 437, 445, 463)
    a.loose(1, 8.9*loose-2.1*shrug, 6.9*loose+13.4*shrug,
            3.2*shrug, 4.5*shrug, 6.8*shrug, -7.1*shrug)
    a.look([
        (396, 5, -21, 5, -.4, .2), (410, 11, -9, 4., -3.2, -.6),
        (422, 12, -9, 4., -4.5, 1.1), (432, 66, -8, 14., 2.8, 1.5),
        (439, 71, -7.3, 14., 3.4, .6), (450, 68, -9.7, 15., 2.9, -1.3),
        (464, 63, -9.5, 15., -.3, 1.3), (480, 12, -9, 4., -2., -.8)],
        (397, 410, 476, 494), 2.4, ((423.6, .92), (465.1, .76)))


def _perched(a):
    # Keep the paddling leg action and the seat on the board. Press through
    # both hands so the elbows yield as he turns to see over his shoulder.
    f = a.f
    a.torso([
        (398, 0, 0, 0), (412, 6.5, -4.1, 2.3), (422, 12., -6.9, 4.1),
        (433, 14., -1.7, 2.6), (443, 10.4, 1.2, 1.7), (455, 8.8, -3.3, -.6),
        (469, 5.1, -1.2, -.9), (491, 0, 0, 0)])
    # Thumbs on the wood, fingers curled round the two long edges. His
    # right hand is closer to his seat, leaving the far shoulder room to turn.
    # The original hand shape changes as the camera approaches the next
    # board. Counter the measured change at each thumb pad, in millimetres.
    fit = _ease(f, 440., 495.)[:, None]*.001
    for s, j, start, finish, wrist, palm_angle, rise in (
            (1, 9, 391., 490., (.320, .126, .0236), (-6., -12.), (2.6, 18.5, -5.7)),
            (-1, 16, 392.5, 487., (-.310, .018, .021), (-5., 15.), (-4.8, 17.3, -8.9))):
        w = line(f, start, start+7., finish, 502.)
        # Lift over the narrow battens on the way into and out of the grip.
        lift = xyz(0., 0., .15*w**3*(1.-w))
        palm = X(palm_angle[0]) @ Y(palm_angle[1]) @ a.axes[np.argmin(abs(f-434.)), j]
        a.hold(s, wrist-fit*rise+lift, w, palm, np.array([s*.32, 1., .4]))
    a.look([
        (399, 8, -5, 9., .8, -1.2), (407, 28, -2, 10., 2.1, 1.1),
        (416, 75, -5.1, 14., 4.1, 2.6), (424, 75, -9, 14., 3.1, -1.7),
        (434, 74, -6.6, 14., 1.1, 2.8), (444, 70, -8.4, 14., 2.1, .2),
        (454, 66, -8., 15., -2.4, -3.5), (470, 25, -5, 10., -.5, 1.2)],
        (400, 411, 466, 483), 2.2, ((437., .43), (463.5, .98)),
        ((433.7, 4.3, 4.6),))


def solve(k, f, sk, loc, root, q):
    a = _Bather(f, sk, loc, root, q)
    {540: _at_the_ring, 541: _opposite, 542: _unclasp,
     543: _explaining, 544: _by_the_steps, 445: _perched}[k](a)
    first, last = _bounds(k)
    active = (f > first) & (f < last)
    a.loc[~active] = loc[~active]
    a.q[~active] = q[~active]
    return a.loc, a.q


def _put(curve, times, values):
    import bpy
    linear = bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    rows = np.column_stack((times, values)).astype('f')
    keys = curve.keyframe_points
    if len(keys):
        old = _rows(curve)
        # Only split a source span at an existing key or on a flat portion.
        # Otherwise a different float interpolation leaks across the shutter.
        for t in (times[0], times[-1]):
            i = np.searchsorted(old[:, 0], t)
            if 0 < i < len(old) and old[i, 0] != t:
                assert old[i, 1] == old[i-1, 1]
        rows = np.vstack((old[old[:, 0] < times[0]], rows, old[old[:, 0] > times[-1]]))
        keys.clear()
    assert (np.diff(rows[:, 0]) > .011).all() and np.isfinite(rows).all()
    keys.add(len(rows))
    keys.foreach_set('co', rows.ravel())
    keys.foreach_set('interpolation', np.full(len(keys), linear, 'i'))
    curve.update()
    assert len(keys) == len(rows)


def _perform(body, k):
    rig = body.parent
    action = rig.animation_data.action
    assert action.users == 1 and rig.rotation_mode == 'QUATERNION'
    first, last = _bounds(k)
    f = np.arange(first, last+.01, .25)
    channels = {}
    for curve in action.fcurves:
        channels.setdefault(curve.data_path, {})[curve.array_index] = curve

    def read(path, fallback):
        if path not in channels:
            return np.tile(np.array(fallback), (len(f), 1))
        group = channels[path]
        assert len(group) == len(fallback) and not any(c.modifiers for c in group.values())
        return np.stack([np.interp(f, *_rows(group[i]).T) for i in range(len(fallback))], axis=1)

    def write(path, old, new):
        changed = np.max(np.abs(new-old), axis=0) > 1.e-8
        if not changed.any():
            return 0
        assert np.array_equal(old[[0, -1]], new[[0, -1]])
        if old.shape[1] == 4:
            assert np.min(np.sum(new[1:]*new[:-1], axis=1)) > .95
        if path not in channels:
            channels[path] = {i: action.fcurves.new(path, index=i) for i in range(old.shape[1])}
            changed[:] = True
        for i, c in channels[path].items():
            if changed[i]:
                _put(c, f, new[:, i])
        return int(changed.sum())

    loc = read('location', rig.location)
    root = read('rotation_quaternion', rig.rotation_quaternion)
    bones = [rig.pose.bones[name] for name in _BONES]
    paths = [b.path_from_id('rotation_quaternion') for b in bones]
    sk = np.array([[tuple(b.bone.head_local), tuple(b.bone.tail_local)] for b in bones])
    rest = np.stack([np.array(b.bone.matrix_local.to_3x3()) for b in bones])
    raw = np.stack([read(path, b.rotation_quaternion) for path, b in zip(paths, bones)], axis=1)
    local = raw.copy()
    local[:, :, 1:] = np.einsum('tjk,jik->tji', raw[:, :, 1:], rest)
    new_loc, new_q = solve(k, f, sk, loc, root, local)
    n = write('location', loc, new_loc)
    delta = new_q-local
    delta[:, :, 1:] = np.einsum('tjk,jki->tji', delta[:, :, 1:], rest)
    for j, path in enumerate(paths):
        n += write(path, raw[:, j], raw[:, j]+delta[:, j])
    action.update_tag()
    rig.update_tag()
    return n


def apply(sc):
    """Modify only the six armature actions, once, after firstboard."""
    counts = {k: _perform(sc.objects[name], k) for k, name in NAMES.items()}
    print('Spring dive, deck reactions', counts, flush=True)
    return counts
