"""Optical runoff for the moment when the camera returns to air.
The port is 193 mm in front of the camera. Water-air intersection is read from
the animated geometry on a quarter-frame grid. The dry camera image already
includes defocus and motion blur. Only the additional deflection due to the
film of water on the port is integrated here, in linear RGB.
"""

import functools
import math
from pathlib import Path

import cv2
import numpy as np

from .glass import trace


def sat(x):
    return np.clip(x, 0.0, 1.0)


def ease(x):
    t = sat(x)
    return t * t * (3.0 - 2.0 * t)


def gauss(x):
    return np.exp(-x * x)


def interval(x, a, b):
    return ease((x - a) / (b - a))


def interp(t, x, y):
    return float(np.interp(t, x, y))


def coords(n):
    return np.arange(n, dtype="f") - (n - 1) * 0.5


def smudge(x, s):
    return cv2.GaussianBlur(x, (0, 0), s) if s > 0 else x


def noise(rng, shape, x, y):
    t = rng.normal(0, 1, (int(shape[0] / y), int(shape[1] / x))).astype("f")
    a = cv2.resize(t, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC)
    return (a - np.mean(a)) / a.std()


def advect(x, px, py):
    return cv2.remap(x, px, py, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)


def pupil_array(nt, n):
    # Equal-area sampling of a nine-sided aperture. Rotate with respect to
    # the sampling pattern only. The physical blades stay fixed.
    ang = 2.0 * np.pi / 9.0
    b = np.arange(n)
    pupil = []
    for k in range(nt):
        phase = (b * 0.61803398875 + k * 0.38196601125 * 0.276 + 0.17) % 1.0
        sub = phase * 9.0
        a = np.floor(sub) * ang
        t = sub % 1.0
        radius = np.sqrt((b + (0.1 + k * 0.754877666) % 1.0) / n)
        x = radius * ((1 - t) * np.cos(a) + t * np.cos(a + ang))
        y = radius * ((1 - t) * np.sin(a) + t * np.sin(a + ang))
        pupil.append(np.column_stack([x, y]))
    return np.ascontiguousarray(pupil, dtype="f")


class Plate:
    def __init__(self, dp=0.27):
        self.dp = dp
        self.len = 193.0
        self.w = int(179.0 / dp + 0.5) * 2 + 1
        self.h = int(108.0 / dp + 0.5) * 2 + 1
        self.shape = (self.h, self.w)
        self.x = coords(self.w) * self.dp
        self.y = coords(self.h) * self.dp
        self.X, self.Y = np.meshgrid(self.x, self.y)
        with np.load(Path(__file__).with_name("window.npz")) as f:
            self.ref = dict(f)
        z = self.ref
        # Sample water height at constant physical positions on the camera window.
        cf = z["f"][(z["f"] >= 520.0) & (z["f"] <= 530.0)]
        positions = np.linspace(-0.5, 0.5, z["y"].shape[1])
        heights = []
        for f in cf:
            i = np.searchsorted(z["f"], f)
            pq = z["step"][i] * 1.0e3
            y = (z["y"][i] - 1080.0) * pq
            q = np.interp(self.x, 3840.0 * pq * positions, y)
            heights.append(q)
        hh = np.asarray(heights)
        assert np.diff(hh, axis=0).min() > 0.0
        self.age0 = np.column_stack(
            [np.interp(self.y, hh[:, i], cf) for i in range(self.w)]
        ).astype("f")
        self.age0 = smudge(self.age0, 0.43 / dp)
        self.sx = self.X / self.dp + (self.w - 1) * 0.5
        self.sy = self.Y / self.dp + (self.h - 1) * 0.5
        self.prepare()

    def at(self, f, k):
        return interp(f, self.ref["f"], self.ref[k])

    def prepare(self):
        rng = np.random.default_rng(6757932)

        def grain(a, b):
            return noise(rng, self.shape, a / self.dp, b / self.dp)

        self.ridges = smudge(grain(19.0, 6.0), 1.68 / self.dp)
        self.broad = smudge(grain(33.0, 16.0), 2.43 / self.dp)
        self.fine = smudge(grain(4.4, 3.3), 0.89 / self.dp)
        self.east = smudge(grain(6.1, 13.7), 1.06 / self.dp)
        self.scale = smudge(grain(3.0, 4.51), 0.88 / self.dp)
        self.run = smudge(grain(5.4, 14.0), 1.43 / self.dp)
        self.edge = interval(np.hypot(self.X / 144.0, self.Y / 111.0), 0.31, 1.01)
        self.edge = smudge(self.edge, 1.22 / self.dp)
        self.wetvel = 80.0 + 5.0 * self.broad + 9.0 * self.east
        self.make_drops(rng)

    def make_drops(self, rng):
        # Detached lobes of the film, distributed toward the rim of the glass.
        # A smooth contact line and consistent trajectory keep the small streams coherent.
        self.shards = []
        shower = [
            (-119.0, -79.0, 4.6, 0.042),
            (-126.0, -42.0, 2.5, 0.013),
            (-98.0, -94.0, 3.26, 0.024),
            (107.0, -66.0, 3.98, 0.017),
            (131.0, -37.0, 3.11, 0.034),
            (76.0, -83.0, 2.92, 0.026),
            (-71.0, -72.0, 1.91, 0.024),
            (-145.0, -88.0, 6.12, 0.018),
            (148.0, -67.0, 5.2, 0.012),
        ]
        for i in range(117):
            u = rng.uniform(-160.0, 160.0)
            v = rng.uniform(-100.0, 69.0)
            rr = np.hypot(u / 151.0, v / 98.0)
            if rr < 0.51 or (rr < 0.87 and rng.random() > 0.49):
                continue
            r = rng.uniform(0.42, 2.31)
            shower.append((u, v, r, rng.uniform(0.012, 0.065)))
        for i, (u, v, r, delay) in enumerate(shower):
            i = int(np.clip(np.searchsorted(self.x, u), 1, self.w - 1))
            l0 = np.interp(v, self.y, self.age0[:, i - 1])
            l1 = np.interp(v, self.y, self.age0[:, i])
            clearance = l0 + (l1 - l0) * (u - self.x[i - 1]) / self.dp
            a = rng.random()
            # g*tau is the terminal speed, held lower than the rate of emergence.
            tau = (0.0017 + r**1.63 * 0.00236) * (0.7 + 0.5 * a)
            tt = (0.33 + a * 0.74) * min(1.0, (0.42 + r * 0.21))
            self.shards.append(
                (
                    clearance + delay * 24.0,
                    u,
                    v,
                    r,
                    0.001 * 9.81e6 * tau,
                    tau,
                    tt,
                    rng.uniform(-1.0, 1.0),
                    rng.uniform(-3.0, 3.0),
                    rng.uniform(0, 6.28),
                    rng.uniform(0.53, 1.1),
                )
            )

    def bodies(self, f, img):
        for start, x0, y0, r, s, tau, tt, k, l, phase, mass in self.shards:
            time = (f - start) / 24.0
            if time <= 0.0 or time >= tt:
                continue
            weight = interval(time, 0.0, 0.034) * interval(time, tt, tt * 0.55)
            fall = s * (time - tau * (1.0 - math.exp(-time / tau)))
            vel = s * (1.0 - math.exp(-time / tau))
            x = (
                x0
                + fall * (k * 0.014 + 0.0026)
                + l * (math.sin(0.031 * fall + phase) - math.sin(phase))
            )
            y = y0 + fall
            if y - r > 148:
                continue
            width = r * (1.0 - 0.19 * time / tt)
            elongate = (1.0 + min(2.0, vel * 0.0026)) * width
            w = width * 2.09 + 2.1
            trail = min(fall, 3.9 * elongate)
            l0 = np.searchsorted(self.x, x - w)
            l1 = np.searchsorted(self.x, x + w)
            t0 = np.searchsorted(self.y, y - 2.43 * elongate - trail)
            t1 = np.searchsorted(self.y, y + 2.23 * elongate)
            if l0 >= l1 or t0 >= t1:
                continue
            blk = np.s_[t0:t1, l0:l1]
            yy = self.Y[blk] - y
            xx = (
                self.X[blk]
                - x
                - 0.014 * yy * k
                + 0.09 * width * np.sin(yy * 0.43 + phase)
                + 0.085 * width * self.east[blk]
            )
            s1 = xx / width
            s2 = yy / elongate
            s1 *= 1.0 + sat(-s2) * 0.46
            dist = s1 * s1 + s2 * s2
            body = gauss(0.86 * np.sqrt(dist)) * interval(dist, 3.97, 0.17)
            if trail > 0.65:
                tail = (
                    0.18
                    * gauss(xx / (0.465 * width))
                    * interval(-yy, 0.03 * width, 0.8 * width)
                    * interval(-yy, trail + width, 0.19 * trail)
                )
                body += tail
            img[blk] += 0.113 * mass * weight * width**0.71 * body
        return img

    def thickness(self, f):
        """Millimetres above a flat optical window. Arrival is measured at each
        point. The sheet thins into capillary waves, and the edges break into beads.
        """
        t = (f - self.age0) * (1.0 / 24.0)
        now = np.maximum(t, 0.0)
        y = now * 809.0
        # Continuous wet line and fan of capillary undulations above the water.
        join = interval(t, -0.0013, 0.0057)
        substrate = np.exp(-now * (12.1 - 2.7 * self.edge))
        step = self.wetvel * now / self.dp
        rib = advect(self.ridges, self.sx, self.sy - step * 0.78)
        fz = advect(self.fine, self.sx, self.sy - step * 0.87)
        m = self.edge
        change = 1.0 + 0.179 * self.broad + 0.083 * rib + 0.039 * fz
        sheet = 0.107 * join * substrate * change
        phase = y + 2.0 * rib + 0.68 * self.broad + 0.38 * fz
        cap = (
            0.036
            * join
            * np.exp(-0.082 * y)
            * np.sin(phase * 0.71)
            * (0.72 + 0.19 * self.east)
        )
        fall = advect(self.run, self.sx, self.sy - step * 1.45)
        breakup = (
            interval(t, 0.018, 0.057)
            * interval(t, 0.33, 0.082)
            * interval(fall, 0.44, 2.21)
        )
        water = sheet + cap + 0.0473 * (0.31 + 0.78 * m) * breakup
        return self.bodies(f, water)

    def slope(self, f, strength=1.0):
        surface = smudge(self.thickness(f), 0.347 / self.dp)
        slope = np.empty((self.h, self.w, 2), dtype="f")
        slope[:, :, 0] = cv2.Sobel(
            surface, cv2.CV_32F, 1, 0, scale=strength / (8.0 * self.dp)
        )
        slope[:, :, 1] = cv2.Sobel(
            surface, cv2.CV_32F, 0, 1, scale=strength / (8.0 * self.dp)
        )
        return slope

    def optics(self, a, f, mt, lenses, gain, weight):
        if f < 522 or f > 551 or gain == 0:
            return a
        lens = self.at(f, "view")
        rad = self.at(f, "diam") * 0.5
        camera = np.float32(
            [lens, self.len, self.at(f, "focus") * 1000, self.dp, rad, weight, 1.334]
        )
        shot = np.ascontiguousarray(a, dtype="f")
        times = f + coords(mt) * (0.328 / mt)
        d = np.stack([self.slope(ft, gain) for ft in times], axis=0)
        pupil = pupil_array(mt, lenses)
        active = np.uint8((np.max(np.abs(d), axis=(0, 3)) > 1.0e-5) * 255)
        soft = int(math.ceil(rad / self.dp) + 2) * 2 + 1
        active = cv2.dilate(active, np.ones((soft, soft), np.uint8))
        assert np.isfinite(d).all() and active.dtype == np.uint8

        if not active.any():
            return a
        return trace(shot, d, active, pupil, camera)


@functools.lru_cache(1)
def coated():
    b = Plate()
    # A clean hydrophilic center. Limit the beading at the edges to a few trails.
    b.shards = [
        drop
        for i, drop in enumerate(b.shards)
        if (i < 9 or (i % 3 == 0 and abs(drop[1]) > 60.0))
    ]
    b.shards = [
        (e[0], e[1], e[2], e[3] * (0.833 if i < 9 else 0.941), *e[4:])
        for i, e in enumerate(b.shards)
    ]
    return b


def glass(a, f):
    fullres = a.shape[1] >= 3000
    return coated().optics(
        a,
        f,
        mt=11 if fullres else 7,
        lenses=73 if fullres else 31,
        gain=0.53,
        weight=0.798,
    )
