"""Rider contacts for the existing flume meshes, in metres at 24 fps.

Install once on a loaded BRINE scene. Geometry Nodes carry the entire animated
response in the saved scene. There is no external cache, driver or handler.
Passing a rider along the metal displaces the shallow film. After the lip, each
streamer transports the disturbance at its own launch speed. The two halves of
the thin veil can separate, and ejected water travels on independent arcs.
"""

from math import cos, sin
from pathlib import Path

import numpy as np

from spec import SLIDES

ROOT = Path(__file__).resolve().parent
BED = "Fed sheets on the toboggans"
VEIL = "Running water • yielding crests"
MIST = "Running water • seven falls"
EARLY = "Spray • cast water from hands, kicks and slide lips"
PASS, BANK, RIM = "Flume • arrival", "Flume • parted water", "Flume • bow wave"
SIDE, SEAM = "Flume • bank", "Flume • parting line"
LAUNCH, JET, LIFE = "Flume • release", "Flume • ejection", "Flume • interval"
SHIFT, STRIKE = "Flume • drift", "Flume • drift cue"
FPS = 24.0
N_BED, N_VEIL = 6662, 3564
N_RUN = 88 * 32
N_HEAD = N_RUN + 14 * 9
N_BROKEN = N_HEAD + 23 * 24 * 4


def ease(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def local(p, num):
    x, y, _h, ang, length = SLIDES[num]
    a, b = p[..., 0] - x, p[..., 1] - y
    return np.stack(
        (a * cos(ang) + b * sin(ang) - length, -a * sin(ang) + b * cos(ang), p[..., 2]), axis=-1
    )


def orient(p, num, absolute=False):
    x, y, _h, ang, length = SLIDES[num]
    u = p[..., 0] + (length if absolute else 0.0)
    q = p[..., 1]
    return np.stack(
        (
            u * cos(ang) - q * sin(ang) + (x if absolute else 0.0),
            u * sin(ang) + q * cos(ang) + (y if absolute else 0.0),
            p[..., 2],
        ),
        axis=-1,
    )


def contacts(early=False):
    """Find the crossing of the precise lower-body pivot used by the water proxies."""
    tracks = {}
    for name, mapping in [("featured", {1: 1, 2: 5}), ("action", {7: 2, 8: 3, 9: 4, 10: 6})]:
        with np.load(ROOT / "geometry" / "perf" / (name + "_touch.npz")) as data:
            indices = data["types"]
            points = data["p"].astype(float)
            for actor, num in mapping.items():
                if not early and num in (2, 6):
                    continue
                assert indices[actor] == "rider"
                p = local(points[actor], num)
                # 0 is the pelvis. 9 and 10 are the two knees.
                u = p[:, 0, 0]
                (ix,) = np.where((u[1:] >= 0) & (u[:-1] < 0) & (p[1:, 0, 2] > 0.19) & (p[1:, 0, 2] < 0.34))
                assert len(ix) == 1, (num, ix)
                k = int(ix[0])
                span = np.arange(k - 13, k + 4)
                assert np.all(np.diff(u[span]) > 0)
                f = k + 1 - u[k] / (u[k + 1] - u[k])
                speed = FPS * (u[k + 1] - u[k])
                assert 8.3 < speed < 9.7
                tracks[num] = {
                    "f": float(f),
                    "speed": float(speed),
                    "times": span + 1,
                    "path": p[span, 0],
                    "hip": 0.060 + abs(p[k, 9, 1] - p[k, 10, 1]) * 0.475,
                }
    return tracks


def profile(u, num):
    """Height and derivative in the eased final portion of the runout."""
    _, _, h, _, length = SLIDES[num]
    # Same parabola as spec.bed for u/L >= -0.371. Match its tangent upstream.
    coefficient = (h - 0.148) / (0.5 * 0.085 + 0.629 - 0.085 + 0.5 * (1.0 - 0.629)) / (0.371 * length**2)
    toe = np.clip(u, -0.371 * length, 0.0)
    return 0.148 + coefficient * (0.5 * toe * toe + toe * (u - toe)), coefficient * toe


def wave_data(points, tracks, veil):
    """Bake the crossing times and the two components of the displacement field."""
    n = N_VEIL if veil else N_BED
    assert len(points) == n * len(SLIDES)
    stamp = np.full(len(points), -4096.0, "f")
    crest = np.zeros_like(points)
    fan = np.zeros_like(points)
    for num, tr in tracks.items():
        offset = num * n
        p = local(points[offset : offset + n].astype(float), num)
        w = (0.417 if num < 2 else 0.363) if veil else (0.423 if num < 2 else 0.367)
        hip = tr["hip"]
        # The last two metres of bronze carry a narrow, advancing bow wave.
        if not veil:
            u, v, _z = p[:N_RUN].T
            assert np.max(abs(u[-32:])) < 0.0001
            arrival = np.interp(u, tr["path"][:, 0], tr["times"])
            q = v - np.interp(u, tr["path"][:, 0], tr["path"][:, 1])
            _, slope = profile(u, num)
            support = ease(u, -2.52, -1.41) * ease(abs(q), w - 0.008, w - 0.086)
            ridge = np.exp(-(((abs(q) - hip - 0.020) / 0.071) ** 2))
            core = np.exp(-((q / (hip * 0.82)) ** 4))
            chop = 1.0 + 0.152 * np.sin(32 * u + 62 * q + num) + 0.094 * np.sin(13 * u - 106 * q + 3 * num)
            lift = (0.080 * ridge * chop - 0.008 * core) * support
            du = -slope * lift / (1 + slope * slope)
            dv = 0.043 * support * ridge * np.sign(q)
            dz = lift / (1 + slope * slope)
            sl = slice(offset, offset + N_RUN)
            stamp[sl] = arrival - 0.21 + 0.19 * np.sin(16 * q + num) + 0.07 * np.sin(31 * u + 27 * q)
            crest[sl] = orient(np.stack((du, dv, dz), -1), num)
            fan[sl] = orient(
                np.stack(
                    (
                        0.0 * q,
                        0.029 * np.sign(q) * ridge * support,
                        (0.016 * ridge * chop - 0.008 * core) * support,
                    ),
                    -1,
                ),
                num,
            )
        # Beyond the edge, phase is retarded by the travel time of each filament.
        if veil:
            ii = np.arange(n)
            q = np.tile(np.linspace(-w, w, 81), 44)
            speed = 3.78 + 0.216 * np.cos(30 * q + num) + 0.355 * np.sin(62.1 * q + 0.917 * num)
            travel = np.maximum(0.0, p[:, 0] / speed)
            # A face field in the split geometry chooses the sign at the seam.
            side = np.ones_like(q)
            strength = 0.97
        else:
            ii = np.arange(N_HEAD, n)
            ids = np.arange(n - N_HEAD)
            strip = ids < 23 * 24 * 4
            line = np.minimum(ids // 96, 22)
            q = (line - 11) * 2 * w / 23
            side = np.where(q < 0, -1.0, 1.0)
            side[line == 11] = 1.0 if num % 2 else -1.0
            travel = -0.001 + 0.256 * ((ids // 4) % 24) / 23
            # Tube centres follow a constant-speed ballistic arc.
            tubes = p[N_BROKEN:].reshape(8, 27, 7, 3).mean(axis=2)
            tv = np.sqrt(4.905 / np.maximum(0.02, 0.156 - tubes[:, -1, 2]))
            travel[~strip] = np.repeat(tubes[:, :, 0] / tv[:, None], 7, axis=1).ravel()
            q[~strip] = np.repeat(tubes[:, 0, 1], 27 * 7)
            side[~strip] = np.sign(q[~strip])
            travel = np.maximum(0.0, travel)
            strength = np.where(strip, 1.0, 0.59)
        u = p[ii, 0]
        distance = np.clip(abs(q) / w, 0.0, 1.0)
        # Preserve the edges at the rails, then fan the free water outward.
        a = np.clip(travel / 0.181, 0.0, 1.4)
        centre = (1.0 - distance) ** 1.12
        advance = 0.15 * np.sin(23 * q + num) + 0.10 * np.sin(55 * q - 11 * u + 1.8 * num)
        echo = tr["f"] + FPS * travel - 0.17 + advance
        flutter = 1.0 + 0.098 * np.sin(38 * q + 14 * u + num) + 0.079 * np.cos(71 * q - 9 * u + 2.28 * num)
        # At the pinch the inner water is squeezed into two lively ridges.
        thick = np.exp(-(((abs(q) - 0.067) / 0.134) ** 2))
        du = a * (0.038 * thick + 0.013) * flutter
        dz = ((0.049 + 0.046 * a) * thick + 0.013 * a) * flutter * strength
        turn = (hip * 0.971 * centre + a * (0.042 + 0.057 * centre)) * strength
        turn *= 1.0 + 0.047 * np.sin(33 * q + 13 * u + num) + 0.026 * np.sin(47 * q - 18 * u)
        fan[ii + offset] = orient(np.stack((q * 0.0, side * turn, q * 0.0), -1), num)
        # A little cross-flow in the interrupted sheet prevents the two
        # diverging edges from mirroring each other as they roll away.
        skew = a * centre * (0.024 * np.sin(19 * u + num) + 0.017 * np.cos(43 * u - 16 * q + num))
        if not veil:
            # One or two inner tendrils pull free of the main banks. Each has
            # its own inherited velocity and remains attached at the top.
            rim = np.where(line == 11, 0.26, np.where(line == 10, 0.11, 0.0)) * ease(a, 0.04, 0.67)
            fan[ii + offset] *= 1.0 - rim[:, None]
        crest[ii + offset] = orient(np.stack((du, skew, dz), -1), num)
        stamp[ii + offset] = echo
    return stamp, crest, fan


def particles(num, tr):
    """Loose water entrained at both hips and stripped off the departing sheet."""
    rng = np.random.default_rng(195831 + num * 617)
    count = 3790 if num in (1, 5) else 2770
    # A succession of small nonuniform fans follows the hips through the bend.
    burst = rng.choice(58, count)
    launch = rng.uniform(-6.4, 0.13, 58)
    launch[:19] = rng.uniform(-1.21, 1.12, 19)
    start = launch[burst] + rng.normal(0, 0.114, count)
    sign = rng.choice([-1.0, 1.0], 58)[burst]
    x = np.interp(start + tr["f"], tr["times"], tr["path"][:, 0])
    q = np.interp(start + tr["f"], tr["times"], tr["path"][:, 1])
    near = np.clip(x, -2.5, 0.0)
    h, slope = profile(near, num)
    # Shed from either shoulder of the film. After release the source
    # stays at the lip until the last water flicks out from behind the rider.
    x0 = near + rng.normal(0.028, 0.044, count)
    y0 = q + sign * (tr["hip"] + rng.normal(0.006, 0.029, count))
    z0 = h + slope * (x0 - near) + rng.uniform(0.012, 0.062, count)
    fwd = rng.uniform(0.49, 0.781, 58)[burst] + rng.normal(0, 0.052, count)
    vx = tr["speed"] * fwd / np.hypot(1.0, slope)
    vy = sign * np.maximum(0.03, rng.normal(rng.uniform(0.41, 2.01, 58)[burst], 0.32, count))
    vz = vx * slope + rng.normal(rng.uniform(0.71, 2.26, 58)[burst], 0.357, count)
    # Short, coherent sprays peel off where each bow wave runs out of plate.
    # Clusters break away asynchronously. Each family of drops shares a central
    # speed and direction, with increasing dispersion as the stream thins.
    m = 22
    n = 2480 if num in (1, 5) else 1870
    j = rng.integers(m, size=n)
    side = np.where(j % 2, 1.0, -1.0)
    phases = np.linspace(-2.28, 1.47, m) + rng.normal(0.0, 0.122, m)
    phase = phases[j] + rng.normal(0, 0.133, n)
    xlip = np.interp(phase + tr["f"], tr["times"], tr["path"][:, 0])
    xx = np.minimum(xlip, 0.016) + rng.normal(0.058, 0.033, n)
    yy = side * (tr["hip"] + rng.normal(0.025, 0.025, n))
    bed, grad = profile(xx, num)
    zz = bed + rng.normal(0.071, 0.014, n)
    load = np.exp(-(((phase + 0.08) / 1.6) ** 2))
    flank = rng.uniform(0.91, 1.13, m)[j]
    flare = rng.uniform(0.52, 1.18, m)[j] * (0.70 + 0.30 * load)
    radial = flare * rng.normal(2.09, 0.286, n)
    up = flare * rng.normal(2.81, 0.363, n)
    v = tr["speed"] * rng.normal(0.592, 0.047, n) * flank
    x0, y0, z0 = np.r_[x0, xx], np.r_[y0, yy], np.r_[z0, zz]
    vx, vy, vz = np.r_[vx, v], np.r_[vy, radial * side], np.r_[vz, grad * v + up]
    start = np.r_[start, phase]
    # The splash loses momentum to the plate or the wooden curb. Continue
    # freely over the pool after the edge, until the first water contact.
    life = np.zeros(len(start))
    w = 0.47 if num < 2 else 0.385
    for dt in np.arange(0.0, 0.762, 1.0 / 240):
        xx = x0 + vx * dt
        yy = np.abs(y0 + vy * dt)
        zz = z0 + vz * dt - 4.905 * dt * dt
        bed = profile(xx, num)[0]
        wet = np.where(xx < 0, zz > bed + np.where(yy > w, 0.158, 0.008), zz > -0.012)
        life += (wet & (life >= dt - 0.0001)) / 240.0
    radius = np.clip(rng.lognormal(-5.854, 0.397, len(start)), 0.00086, 0.00616)
    radius *= 0.92 + 0.13 * ease(start, -6.0, -0.1)
    valid = (life > 0.027) & (start > -6.5)
    pos = orient(np.stack((x0, y0, z0), -1), num, True)
    vel = orient(np.stack((vx, vy, vz), -1), num)
    times = np.stack(((tr["f"] + start - 1.0) / FPS, life, radius), -1)
    fan = np.concatenate((pos, vel, times), axis=1)[valid]
    # A few broken filaments follow the receding edge. The remaining film
    # drains in narrow streaks through the opening.
    n = 568 if num in (1, 5) else 344
    group = rng.integers(0, 11, n)
    side = np.where(group % 2, -1.0, 1.0)
    start = rng.uniform(0.43, 3.67, 11)[group] + rng.normal(0.0, 0.34, n)
    x = rng.normal(0.035, 0.017, n)
    y = side * (rng.uniform(0.068, 0.172, 11)[group] + rng.normal(0.0, 0.011, n))
    z = rng.normal(0.168, 0.009, n)
    vx = rng.uniform(2.82, 4.42, 11)[group] + rng.normal(0.0, 0.18, n)
    vy = side * (rng.uniform(-0.51, 0.41, 11)[group] + rng.normal(0.0, 0.126, n))
    vz = rng.uniform(-0.36, 0.48, 11)[group] + rng.normal(0.0, 0.131, n)
    life = (vz + np.sqrt(vz * vz + 19.62 * (z + 0.014))) / 9.81
    r = np.clip(rng.lognormal(-5.81, 0.361, n), 0.0012, 0.0052)
    pos = orient(np.stack((x, y, z), -1), num, True)
    vel = orient(np.stack((vx, vy, vz), -1), num)
    times = np.stack(((tr["f"] + start - 1.0) / FPS, life, r), -1)
    return np.vstack([fan, np.concatenate((pos, vel, times), axis=1)]).astype("f")


def _read(elements, key, n=3, dtype="f"):
    a = np.empty((len(elements), n), dtype=dtype)
    elements.foreach_get(key, a.ravel())
    return a


def _attr(me, name, values, domain="POINT"):
    kind = "FLOAT_VECTOR" if values.ndim > 1 else "BOOLEAN" if values.dtype == np.bool_ else "FLOAT"
    attr = me.attributes.new(name, kind, domain)
    assert attr.name == name and len(values) == len(attr.data)
    if kind == "BOOLEAN":
        attr.data.foreach_set("value", np.ascontiguousarray(values, dtype=bool).ravel())
    else:
        attr.data.foreach_set(
            "vector" if values.ndim > 1 else "value", np.ascontiguousarray(values, dtype="f").ravel()
        )


class Nodes:
    """Compact, labelled Geometry Nodes rig. All controls are film-frame fields."""

    def __init__(self, group):
        self.g = group

    def create(self, kind, x, y, title="", **settings):
        n = self.g.nodes.new(kind)
        n.location = (x, y)
        if title:
            n.label = title
        for k, v in settings.items():
            setattr(n, k, v)
        return n

    def wire(self, node, index, value):
        import bpy

        if isinstance(value, bpy.types.NodeSocket):
            self.g.links.new(value, node.inputs[index])
        else:
            node.inputs[index].default_value = value

    def op(self, kind, values, x, y, op, title=""):
        n = self.create(kind, x, y, title, operation=op)
        for k, v in enumerate(values):
            if v is not None:
                self.wire(n, k, v)
        return n.outputs[0]

    def math(self, op, a, b, x, y, c=None, title=""):
        return self.op("ShaderNodeMath", (a, b, c), x, y, op, title)

    def vec(self, op, a, b, x, y, title=""):
        inputs = (a, None, None, b) if op == "SCALE" else (a, b)
        return self.op("ShaderNodeVectorMath", inputs, x, y, op, title)

    def field(self, key, x, y, kind="FLOAT_VECTOR"):
        n = self.create("GeometryNodeInputNamedAttribute", x, y, data_type=kind)
        self.wire(n, "Name", key)
        return n.outputs["Attribute"]

    def smooth(self, value, a, b, x, y, title=""):
        n = self.create(
            "ShaderNodeMapRange",
            x,
            y,
            title,
            data_type="FLOAT",
            interpolation_type="SMOOTHSTEP",
            clamp=True,
        )
        for i, v in enumerate((value, a, b, 0.0, 1.0)):
            self.wire(n, i, v)
        return n.outputs["Result"]

    def pulse(self, value, times, x, y, title=""):
        a, b, c, d = times
        rise = self.smooth(value, a, b, x, y, "Rise")
        fall = self.smooth(value, d, c, x, y - 320, "Recovery")
        return self.math("MULTIPLY", rise, fall, x + 220, y, title=title)

    def window(self, frame, tracks, x, y):
        opened = None
        for k, (num, tr) in enumerate(tracks.items()):
            sel = self.math(
                "COMPARE",
                frame,
                round(tr["f"]) + 5,
                x,
                y - 217 * k,
                c=17.5,
                title=f"Slide {num}    /    {tr['f']:.2f}",
            )
            if opened is None:
                opened = sel
            else:
                opened = self.math("MAXIMUM", opened, sel, x + k * 180, y - 150 * k)
        return opened

    def choose(self, gate, old, new, x, y):
        n = self.create("GeometryNodeSwitch", x, y, "Only during passage", input_type="GEOMETRY")
        self.wire(n, "Switch", gate)
        self.wire(n, "False", old)
        self.wire(n, "True", new)
        return n.outputs[0]


def sheets(ob, tracks, veil):
    import bpy

    me = ob.data
    points = _read(me.shape_keys.key_blocks[0].data, "co")
    stamp, crest, fan = wave_data(points, tracks, veil)
    _attr(me, PASS, stamp)
    _attr(me, BANK, fan)
    _attr(me, RIM, crest)
    if veil:
        # Part the existing mesh exactly on its centre line. This preserves the
        # original UVs, ripple shape keys and both banks' depth at the opening.
        edges = _read(me.edges, "vertices", 2, "i")
        affected = np.isin(edges[:, 0] // N_VEIL, list(tracks))
        selected = ((edges % 81) == 40).all(axis=1) & affected
        assert selected.sum() == 43 * len(tracks)
        # Dormant slides keep their original smooth normals and topology.
        seam_times = np.full(len(edges), -4096.0, "f")
        for num, tr in tracks.items():
            seam_times[selected & (edges[:, 0] // N_VEIL == num)] = round(tr["f"]) + 5.0
        _attr(me, SEAM, seam_times, "EDGE")
        _attr(me, SIDE, np.where(np.arange(len(me.polygons)) % 80 < 40, -1.0, 1.0), "FACE")
    me.update()
    name = "Slides • " + ("free water below the lip" if veil else "film and streamers")
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    for mode in ["INPUT", "OUTPUT"]:
        g.interface.new_socket(name="Geometry", in_out=mode, socket_type="NodeSocketGeometry")
    g.is_modifier = True
    gen = Nodes(g)
    geo = gen.create("NodeGroupInput", -1630, 740).outputs[0]
    frame = gen.create("GeometryNodeInputSceneTime", -1630, 251).outputs["Frame"]
    arrival = gen.field(PASS, -1630, -6, "FLOAT")
    lag = gen.math("SUBTRACT", frame, arrival, -1390, 207, title="Flow age in frames")
    gate = gen.window(frame, tracks, -1470, 2210)
    moving = geo
    if veil:
        seam_time = gen.field(SEAM, -1195, 792, "FLOAT")
        seam = gen.math("COMPARE", frame, seam_time, -943, 781, c=17.5, title="Occupied slide")
        part = gen.create("GeometryNodeSplitEdges", -680, 795, "Separate the inner edges")
        gen.wire(part, "Mesh", geo)
        gen.wire(part, "Selection", seam)
        moving = part.outputs[0]
    burst = gen.pulse(lag, (-0.96, 0.29, 0.62, 3.24), -1060, 378, "Bow wave")
    gap = gen.pulse(lag, (-0.68, 0.79, 2.04, 6.02), -1060, -251, "Water parts")
    bank = gen.field(BANK, -430, -339)
    if veil:
        sign = gen.field(SIDE, -804, -712, "FLOAT")
        gap = gen.math("MULTIPLY", gap, sign, -623, -470, title="Left and right")
    shoulder = gen.field(RIM, -515, 379)
    front = gen.vec("SCALE", shoulder, burst, -104, 370, "Curl")
    opening = gen.vec("SCALE", bank, gap, -109, -262, "Spill")
    delta = gen.vec("ADD", front, opening, 148, 257)
    move = gen.create("GeometryNodeSetPosition", 411, 709, "Along the brass and into the air")
    gen.wire(move, 0, moving)
    gen.wire(move, "Offset", delta)
    result = gen.choose(gate, geo, move.outputs[0], 721, 931)
    end = gen.create("NodeGroupOutput", 963, 910)
    gen.wire(end, 0, result)
    ob.modifiers.new(name, "NODES").node_group = g
    ob["Flow timing"] = (
        "A bow wave runs with the rider. Water leaving the lip carries the disturbance downstream at the speed of each stream."
    )
    return int((stamp > 0).sum())


def spray_data(me, tracks):
    # Keep the shared input cloud and its original droplet data untouched. The
    # additional channels only drive the new branches of the two node groups.
    pos = _read(me.vertices, "co")
    cycle = _read(me.attributes["Cycle"].data, "value", 1).ravel()
    split = np.zeros_like(pos)
    when = np.full(len(pos), -4096.0, "f")
    transient = []
    for num, tr in tracks.items():
        u, q, _z = local(pos.astype(float), num).T
        mask = (cycle > 0.0) & (u > -0.035) & (u < 1.19) & (abs(q) < 0.54)
        ids = np.flatnonzero(mask)
        assert len(ids) > 7000, (num, len(ids))
        flow = u[ids] < 0.14
        width = 0.417 if num < 2 else 0.364
        v = q[ids]
        core = np.clip(1.0 - np.abs(v) / width, 0.0, 1.0) ** 1.14
        lateral = np.sign(v) * np.where(flow, tr["hip"] * core, 0.039 + 0.184 * core)
        split[ids] = orient(np.stack((0.0 * v, lateral, 0.0 * v), -1), num)
        when[ids] = tr["f"] + np.where(flow, 0.0, 4.64) + 0.157 * np.sin(27 * v + num)
        transient.append(particles(num, tr))
    extra = np.concatenate(transient)
    records = np.zeros((len(pos), 9), "f")
    records[: len(extra)] = extra
    for i, key in enumerate([LAUNCH, JET, LIFE]):
        _attr(me, key, records[:, 3 * i : 3 * i + 3])
    _attr(me, SHIFT, split)
    _attr(me, STRIKE, when)
    me.update()
    return len(extra)


def jets(ob, tracks):
    """Use the same subframe time convention as the original cyclic spindrift."""
    g = ob.modifiers[0].node_group
    gen = Nodes(g)

    def first(typ):
        return next(n for n in g.nodes if n.bl_idname == typ)

    geo = first("NodeGroupInput").outputs[0]
    frame = first("GeometryNodeInputSceneTime").outputs["Frame"]
    step = first("GeometryNodeSwitch").outputs[0]
    whole = next(n for n in g.nodes if n.type == "MATH" and n.operation == "ROUND").outputs[0]
    src = first("GeometryNodeSetPosition")
    material = first("GeometryNodeSetMaterial")
    output = first("NodeGroupOutput")
    assert material.inputs[0].links[0].from_node == src
    gate = gen.window(frame, tracks, 1566, 2352)
    # A point keeps its lateral displacement throughout its flight. This
    # prevents droplets already in the air from snapping to a new path.
    start = gen.math("MULTIPLY_ADD", step, -FPS, 889, 396, whole, title="Time of release")
    cue = gen.field(STRIKE, 864, 105, "FLOAT")
    lag = gen.math("SUBTRACT", start, cue, 1088, 355)
    displaced = gen.pulse(lag, (-0.68, 0.79, 2.04, 6.02), 1314, 346, "Lateral discharge")
    shift = gen.field(SHIFT, 1555, 19)
    delta = gen.vec("SCALE", shift, displaced, 1744, 293)
    slide = gen.create("GeometryNodeSetPosition", 2018, 658, "Divert the ordinary spray")
    gen.wire(slide, 0, src.outputs[0])
    gen.wire(slide, "Offset", delta)
    # Extra drops fired by shearing at the lip. Freeze the birth and death
    # tests for the shutter interval, but use the actual sample time for motion.
    record = gen.field(LIFE, -1373, -1556)
    channels = gen.create("ShaderNodeSeparateXYZ", -1163, -1675, "Birth, lifetime, radius")
    gen.wire(channels, 0, record)
    birth, life, radius = list(channels.outputs)

    def age_of(f, x, y):
        elapsed = gen.math("MULTIPLY_ADD", f, 1.0 / FPS, x, y, -1.0 / FPS)
        return gen.math("SUBTRACT", elapsed, birth, x + 202, y)

    dt0 = age_of(whole, -1380, -1191)
    dt = age_of(frame, -1374, -2120)
    born = gen.math("GREATER_THAN", dt0, -0.006, -899, -1213)
    still = gen.math("LESS_THAN", dt0, life, -885, -1433)
    live = gen.math("MULTIPLY", born, still, -635, -1311)
    available = gen.math("GREATER_THAN", life, 0.022, -623, -1544)
    chosen = gen.math("MULTIPLY", live, available, -393, -1227)
    remaining = gen.math("SUBTRACT", life, dt0, -893, -1780)
    fade = gen.smooth(remaining, 0.0, 0.031, -671, -1780, "Rejoining the water")
    r = gen.math("MULTIPLY", fade, radius, -372, -1630)
    impulse = gen.field(JET, -899, -2354)
    init = gen.field(LAUNCH, -76, -2032)
    d = gen.vec("SCALE", impulse, dt, -647, -2251)
    t2 = gen.math("MULTIPLY", dt, dt, -643, -2517)
    grav = gen.vec("SCALE", (0.0, 0.0, -4.905), t2, -371, -2340, "Gravity")
    move = gen.vec("ADD", d, grav, -114, -2254)
    pos = gen.vec("ADD", init, move, 156, -1980)
    cloud = gen.create("GeometryNodeMeshToPoints", 509, -1224, "Spray from the two hips")
    gen.wire(cloud, "Mesh", geo)
    gen.wire(cloud, "Selection", chosen)
    gen.wire(cloud, "Position", pos)
    gen.wire(cloud, "Radius", r)
    joined = gen.create("GeometryNodeJoinGeometry", 2298, 621)
    gen.wire(joined, 0, cloud.outputs[0])
    gen.wire(joined, 0, slide.outputs[0])
    result = gen.choose(gate, src.outputs[0], joined.outputs[0], 2518, 801)
    gen.wire(material, 0, result)
    material.location = (2735, 806)
    output.location = (2950, 807)


def apply(sc, early=False):
    """Add timed contact to four late slides. Optionally include the two early riders."""
    if sc.objects[BED].data.attributes.get(PASS):
        raise RuntimeError("Timed flume contacts are already installed in this file")
    assert sc.render.fps == 24 and sc.render.fps_base == 1.0
    tracks = contacts(early)
    sheet, veil, spray = (sc.objects[name] for name in (BED, VEIL, MIST))
    run = sheets(sheet, tracks, False)
    fall = sheets(veil, tracks, True)
    count = spray_data(spray.data, tracks)
    jets(spray, {i: d for i, d in tracks.items() if d["f"] > 451.0})
    if early:
        original = sc.objects[EARLY]
        assert original.data == spray.data
        jets(original, {i: d for i, d in tracks.items() if d["f"] < 451.0})
    return {
        "crossings": {i: round(t["f"], 3) for i, t in tracks.items()},
        "plate": run,
        "film": fall,
        "drops": count,
    }
