"""Scene-referred lens response, AgX print and 1,000-nit HDR output."""

import functools

import cv2
import numpy as np
import PyOpenColorIO as ocio


@functools.lru_cache(2)
def standard(configfile):
    look = "AgX - Medium High Contrast"
    view = "AgX"
    display = "sRGB"
    config = ocio.Config.CreateFromFile(str(configfile))
    src = "Linear Rec.709"
    group = ocio.GroupTransform()
    if look:
        g = ocio.LookTransform(src=src, dst=src, looks=look)
        group.appendTransform(g)
    g = ocio.DisplayViewTransform(src=src, display=display, view=view)
    group.appendTransform(g)
    return config.getProcessor(group).getDefaultCPUProcessor()


def luma(img):
    return cv2.transform(img, np.array([[0.2126, 0.7152, 0.0722]], np.float32))


def resize(img, w):
    h, w0 = img.shape[:2]
    return cv2.resize(
        img,
        (w, round(h * w / w0)),
        interpolation=cv2.INTER_AREA if w0 > w else cv2.INTER_CUBIC,
    )


def scatter(rgb, amt=1.0, scale=1.0):
    # An energy-preserving core with long scatter tails. The warm emulsion has a slightly larger spread in red.
    h, w = rgb.shape[:2]
    hw = (w, h)
    f = scale * w / 3840
    lum = luma(rgb)
    z = rgb * np.minimum(1.0, 18.0 / np.maximum(lum, 1.0e-6))[:, :, None]
    blur = [
        (0.0117, 4.0),
        (0.0123, 13.0),
        (0.0109, 42.0),
        (0.0094, 142.0),
        (0.0048, 342.0),
    ]
    glow = None
    tmp = resize(z, max(256, w // 2))
    n = tmp.shape[1]
    for level, radius in blur:
        goal = min(n, max(36, int(w * 2.99 / (radius * f))))
        if goal < n * 0.866:
            tmp = resize(tmp, goal)
            n = goal
        q = cv2.GaussianBlur(tmp, (0, 0), radius * f * (n / w), borderType=cv2.BORDER_REPLICATE)
        sz = (max(512, w // 3), max(288, h // 3))
        q = cv2.resize(q, sz, interpolation=cv2.INTER_CUBIC)
        if glow is None:
            glow = q * level
        else:
            glow += q * level
    glow = cv2.resize(glow, hw, interpolation=cv2.INTER_CUBIC)
    lam = np.float32([1.133, 0.965, 0.984]) * amt
    return (1.0 - sum(a for a, b in blur) * lam) * rgb + glow * lam


def adapt(v, x=1):
    y = np.clip(v, 0, 1)
    return (y * y * (3 - 2 * y)) ** x


@functools.lru_cache(8)
def field(h, w):
    xx = (np.arange(w, dtype="f") + 0.5 - w / 2) / (w / 2)
    yy = (np.arange(h, dtype="f") + 0.5 - h * 0.495) / (h * 0.5)
    return np.sqrt((xx[None, :] ** 2 + 0.69 * yy[:, None] ** 2) / 1.69)


def toe(v, a=0.070, b=0.008):
    # Join the linear midtones C1 to an exponential toe.
    r = a - b
    return np.where(v < a, b + r * np.exp(np.minimum(v - a, 0.0) / r), v)


def shoulder(v, a=0.896, b=0.999):
    r = b - a
    return np.where(v > a, b - r * np.exp(np.minimum(a - v, 0.0) / r), v)


def primary(
    a,
    bloom=1.19,
    vign=0.367,
    cyan=0.51,
    crisp=0.061,
    sat=0.082,
    ev=0.377,
    micro=0.11,
    depth=0.0,
):
    h, w = a.shape[:2]
    f = w / 3840
    x = scatter(a, amt=bloom * (1.0 + 0.24 * depth)) if bloom else a.copy()
    radius = field(h, w)
    lum = luma(x)
    k = 1.0 / (1.0 + lum * 10.0)
    x[:, :, 0] *= 1.0 + cyan * (0.041 - 0.12 * k)
    x[:, :, 1] *= 1.0 + cyan * (0.002 + 0.015 * k)
    x[:, :, 2] *= 1.0 + cyan * (-0.036 + 0.096 * k) + depth * 0.077
    lum = luma(x)
    # Modulate saturation by channel headroom. Retain the subtle reds of submerged costume and skin.
    ratio = np.minimum(np.minimum(x[:, :, 0], x[:, :, 1]), x[:, :, 2]) / (0.00001 + lum)
    safesat = sat * adapt(ratio / 0.43)
    x += (x - lum[:, :, None]) * safesat[:, :, None]
    powers = ev - 0.24 - vign * radius**2.19 + 0.231 * depth
    if crisp:
        ld = np.log2(0.0131 + lum)
        down = resize(ld, min(560, w))
        medium = cv2.resize(
            cv2.GaussianBlur(down, (0, 0), 10.44), (w, h), interpolation=cv2.INTER_CUBIC
        )
        detail = cv2.GaussianBlur(ld, (0, 0), max(1.43, 5 * f)) - medium
        powers += crisp * np.tanh(detail * 1.28)
    if micro:
        z = np.log2(lum + 0.0094)
        d = z - cv2.GaussianBlur(z, (0, 0), 1.46 * f + 0.096)
        powers += np.clip(d, -0.718, 0.718) * micro
    x *= np.exp2(powers)[:, :, None]
    return np.maximum(x, 0.0)


@functools.lru_cache(None)
def projector():
    c = ocio.Config.CreateFromBuiltinConfig("cg-config-v4.0.0_aces-v2.0_ocio-v2.5")
    return c.getProcessor(
        "Linear Rec.709 (sRGB)",
        "Rec.2100-PQ - Display",
        "ACES 2.0 - HDR 1000 nits (P3 D65)",
        ocio.TRANSFORM_DIR_FORWARD,
    ).getDefaultCPUProcessor()


STOCK = dict(bloom=1.894, vign=0.564, cyan=0.33, crisp=0.033, sat=-0.089, ev=0.63, micro=0.042)


@functools.lru_cache(3)
def plate(h, w):
    f = w / 3840.0
    # A small fixed chromatic displacement peaking toward the corners of the port.
    u, v = np.meshgrid(np.arange(w, dtype="f"), np.arange(h, dtype="f"))
    x = (u - w * 0.509) / (w * 0.578)
    y = (v - h * 0.496) / (w * 0.578)
    r2 = x * x + y * y
    return u, v, x * r2 * f, y * r2 * f, r2


def oblique(a, amt=0.93):
    h, w = a.shape[:2]
    u, v, rx, ry, r2 = plate(h, w)
    b = a.copy()
    for i, sign in [(0, 0.618), (2, -0.652)]:
        q = sign * amt
        b[:, :, i] = cv2.remap(
            a[:, :, i], u - q * rx, v - q * ry, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE
        )
    # Recombine a limited amount of soft energy across the field with a higher share off axis.
    spread = cv2.GaussianBlur(b, (0, 0), max(0.47, 0.862 * w / 3840.0))
    share = (0.116 + 0.276 * r2) * amt
    b += (spread - b) * share[:, :, None]
    return np.maximum(b, 0.0)


def carry(a, gain):
    # Warm rebound through a highlight. Use a smooth threshold in linear light.
    w = a.shape[1]
    h = a.shape[0]
    scale = w / 3840.0
    y = luma(a)
    # Isolate hot cores, including the window and its reflection in the water.
    hot = np.maximum(0.0, y - 1.236)
    z = np.minimum(hot, 16.0) * adapt(hot * 0.74)
    c = cv2.GaussianBlur(z, (0, 0), max(0.446, 2.96 * scale))
    d = resize(z, max(164, w // 4))
    g = cv2.GaussianBlur(d, (0, 0), 13.21 * scale * (d.shape[1] / w))
    glow = 0.701 * c + 0.299 * cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR)
    # Let the halo fade through the source.
    influence = glow / (1.0 + 0.683 * glow) * (0.93 - 0.92 * adapt(y * 0.666))
    a += (gain * influence)[:, :, None] * np.float32([0.0237, 0.00865, 0.00421])
    return a


def lens(a, frame):
    d = adapt((frame - 437.0) / 18.0) * adapt((538.0 - frame) / 17.0)
    gain = 1.21
    g = oblique(a, gain)
    g = carry(g, gain)
    # Gentle cross-sensitivity, strongest on the attenuated red channel under the surface.
    # Allow warm skin to coexist with the principally green-blue reflection in the water.
    imp = np.float32([[0.977, 0.016, 0.004], [0.003, 1.008, 0.008], [0.005, 0.026, 1.008]])
    g = cv2.transform(g, imp)
    pref = STOCK
    x = primary(g, depth=0.979 * d, **pref)
    # A gradual transition as the camera swings away from the wall of glass, exposing for skin.
    up = adapt((frame - 742.0) / 139.0) * adapt((1166.0 - frame) / 136.0)
    cross = adapt((frame - 518.0) / 30.0) * adapt((590.0 - frame) / 27.0)
    x *= 2.0 ** (0.024 - 0.095 * up - 0.036 * cross)
    return x


def grain(y, frame, amount=1.0):
    # Broadly correlated emulsion, fine monochrome and coarser, lower-amplitude colour.
    rng = np.random.default_rng(2387371 + int(frame) * 3721)
    h, w = y.shape[:2]
    sz = w / 3840
    u = luma(y)
    w1 = np.sqrt(np.clip(u * (1.0 - u), 0.0, 0.25))
    a = (
        (0.00213 + 0.00624 * w1)
        * (0.478 + 0.53 * adapt((1.0 - u) / 0.36))
        * (0.647 + 0.353 * adapt(u / 0.061))
    )
    dust = rng.standard_normal((h, w), dtype="f")
    if sz > 0.7:
        dust = 0.477 * dust + 1.232 * cv2.GaussianBlur(dust, (0, 0), 0.663 * sz)
    broad = rng.standard_normal(((h + 1) // 2, (w + 1) // 2, 3), dtype="f")
    ch = cv2.resize(broad, (w, h), interpolation=cv2.INTER_LINEAR)
    z = y + (dust[:, :, None] + 0.391 * ch) * (a * amount * min(1.0, sz**0.72))[:, :, None]
    return np.clip(z, 0.0, 1.0)


def arc(z, f):
    # Shape the exposure in linear light for the 1,000 nit output transform.
    y = luma(z)
    d = adapt((f - 437.0) / 18.0) * adapt((538.0 - f) / 17.0)
    gain = 1.393 + 0.457 * y * y / (0.01456 + y * y)
    # A slight lift and a cooler bias below the surface, keyed to the crossing.
    if d > 0.0:
        gain *= 1.0 + d * 0.043
        z = z * np.float32([1.0 - 0.009 * d, 1.0, 1.0 + d * 0.031])
        y = luma(z)
    water = adapt((z[..., 1] - z[..., 0]) / (y + 0.0024) * 1.3)
    dark = 1.0 - adapt((y - 0.21) / 0.43)
    boost = (0.067 + 0.031 * water) * (0.427 + 0.573 * dark)
    # Compress the saturation increase into the available gamut as a pixel approaches its boundary.
    headroom = np.min(z, axis=2) / (y + 1e-5)
    lim = np.maximum(0.0, headroom) * 0.83
    boost *= np.minimum(1.0, lim / np.maximum(boost, 0.001))
    v = (z + (z - y[..., None]) * boost[..., None]) * gain[..., None]
    assert v.min() >= -1e-6
    v = np.ascontiguousarray(v, dtype=np.float32)
    projector().applyRGB(v)
    texture = grain(v, f, 0.439)
    keep = adapt((0.729 - v) / 0.181) * adapt((v - 0.014) / 0.115)
    return v + keep * (texture - v)


def project(z, delta, guidance, weight):
    # Limit the small diffuse-noise residual in relative scene exposure.
    # No geometry or chroma from another exposure is copied here.
    lift = np.clip(1.714 * delta / (guidance + 0.034), -0.068, 0.068)
    # Keep the upper knee and speculars in the original linear light.
    omit = adapt((0.815 - luma(guidance)) / 0.321)
    return z * (1.0 + weight * lift * omit[..., None])


def positive(lens_rgb, config, frame):
    """Convert through the AgX view, shape the print and add fine exposure grain."""
    image = np.ascontiguousarray(lens_rgb, dtype="f") * (2.0**0.24)
    standard(config).applyRGB(image)
    y = luma(image)
    dark = 1.0 - adapt(y / 0.309)
    light = adapt((y - 0.674) / 0.326)
    amount = 0.012 + 0.022 * dark - 0.018 * light
    image += amount[:, :, None] * np.float32([0.924, 0.967, 1.0])
    image += (image - y[:, :, None]) * (0.053 - 0.06 * dark)[:, :, None]
    print_rgb = shoulder(toe(image, 0.0675, 0.014), 0.924, 0.991)
    return grain(print_rgb, frame, 1.076)


def high_range(lens_rgb, frame, original, image):
    lens_rgb = (2.0**0.24) * lens_rgb
    if image is not original:
        lens_rgb = project(lens_rgb, image - original, original, 1.06)
    return arc(lens_rgb, frame)


def nits(encoded):
    """MaxCLL and average frame maxRGB from PQ, prior to encoding for video."""
    m1 = 2610.0 / 16384.0
    m2 = 2523.0 / 32.0
    c1 = 3424.0 / 4096.0
    c2 = 2413.0 / 128.0
    c3 = 2392.0 / 128.0
    p = encoded ** (1.0 / m2)
    y = 1e4 * (np.maximum(p - c1, 0.0) / (c2 - c3 * p)) ** (1.0 / m1)
    maxrgb = y.max(axis=2)
    return {"MaxCLL": float(maxrgb.max()), "FALL": float(maxrgb.mean(dtype="d"))}
