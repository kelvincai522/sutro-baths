"""Measure probable diffuse noise and bound a small correction in each channel.
No rays, camera motion, surface detail or figures are propagated between pictures.
"""

import cv2
import numpy as np

from .light import resize


def low(y, w):
    return np.uint8(np.clip(resize(y, w) * 255 + 0.5, 0.0, 255.0))


def flow(j, adj, w=1536, quality=2):

    s = j.shape[1] / w
    dis = cv2.DISOpticalFlow_create(quality)
    if quality == 2:
        dis.setPatchStride(3)
        dis.setFinestScale(0)
        dis.setVariationalRefinementIterations(6)
    dx = dis.calc(low(j, w), low(adj, w), None)
    q = cv2.resize(dx, (j.shape[1], j.shape[0]), interpolation=cv2.INTER_CUBIC) * s
    return q


def warp(a, v):
    h, w = a.shape[:2]
    t = np.copy(v)
    t[:, :, 0] += np.arange(w, dtype="f")[None]
    t[:, :, 1] += np.arange(h, dtype="f")[:, None]
    return cv2.remap(a, t, None, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def lum(y):
    return cv2.transform(y, np.array([[0.2126, 0.7152, 0.0722]], np.float32))


def sq(a):
    return a * a


def grad(a):
    u = cv2.Sobel(a, cv2.CV_32F, 1, 0, ksize=3, scale=0.125)
    v = cv2.Sobel(a, cv2.CV_32F, 0, 1, ksize=3, scale=0.125)
    return sq(u) + sq(v)


def blur(a, sig):
    if sig == 0:
        return a
    return cv2.GaussianBlur(a, (0, 0), sig)


def smooth01(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def fall(x, lo, hi):
    return smooth01((hi - x) / (hi - lo))


def compare(a, b, c, *, dim=1440, ratio=0.456, limit=3.8, detail=0.784):
    # Input code values. Guide image for the flow is normalized.

    ya = lum(a)
    yb = lum(b)
    yc = lum(c)
    u = flow(yb, ya, dim)
    v = flow(yb, yc, dim)
    offset = sq(u + v)
    ofs = offset[:, :, 0] + offset[:, :, 1]
    d2 = blur(ofs, 1.4)
    conf = fall(d2, 0.168, 1.45)

    # Envelope for small camera acceleration. Treat the projected color as a measurement of local diffuse light.
    l = warp(a, u)
    r = warp(c, v)
    l -= b
    r -= b
    l *= 255.0
    r *= 255.0
    ref = (r + l) * 0.5
    # Clamp the correction where the geometry, the color, or occlusion changes abruptly.

    scale = yb * 255.0
    noise = 1.0 - np.clip((scale - 40.0) / 170.0, 0.0, 1.0)
    # A small stroke across the diffuse tint is much less objectionable than a bright/dark edge switch.
    direct = (sq(l) + sq(r)) * 0.5
    err = cv2.transform(direct, np.float32([[0.295, 0.471, 0.234]]))
    guid = blur(err, 0.87)
    nearGradient = blur(grad(blur(scale, 0.72)), 0.887)
    # Require plausible neighbor motion, independently agreeing edges and sufficient texture consistency.
    confidence = (
        conf
        * fall(guid + err * 0.176, 8.0, 70.0 + noise * 119.0)
        * fall(nearGradient, 5.78, 226.0)
    )
    # Reject near specular water, identified by hue and luminance. Underwater set ratio to zero in the edit.
    hue = (b[..., 1] - b[..., 0]) * 255.0
    water = fall(hue, 8.0, 37.0) * fall(255 * (b[..., 2] - b[..., 0]), 13.0, 58.0)
    confidence *= 0.002 + 0.998 * water
    # Do not alter the high-contrast core. Only a narrow band of the residual frequencies, mostly color.
    z = limit * (0.65 + 0.35 * noise)
    dev = ratio * ref
    bias = confidence[..., None] * dev
    # Low pass the correction in screen space to preserve the high-frequency texture of the current sample.
    smooth = blur(bias, detail)
    correction = 0.135 * bias + 0.865 * smooth
    correction *= (
        fall(err, 12.0, 124.0)[..., None] * fall(nearGradient, 15.0, 316.0)[..., None]
    )
    correction = np.clip(correction, -z[..., None], z[..., None])

    return np.clip(b + correction / 255.0, 0.0, 1.0)


def ratio(f):
    # Disable the residual completely through the strongest refraction.
    return 0.578 * min(
        1.0,
        (f - 1) * 0.42,
        (1440 - f) * 0.42,
        max(0.0, (446 - f) * 0.082, (f - 530) * 0.074),
    )


def clean(previous, current, following, frame):
    return compare(
        previous,
        current,
        following,
        ratio=ratio(frame),
        dim=min(1536, current.shape[1]),
        detail=0.591,
    )
