"""Trace the wet window with an ordinary CPU. Lengths in mm and sensor coordinates positive down."""

import numpy as np
from numba import njit, prange
from numpy import float32 as F


@njit(inline="always", fastmath=True)
def sample(img, ix, iy, tx, ty, ch):
    va = img[iy, ix, ch]
    vb = img[iy + 1, ix, ch]
    upper = va + (img[iy, ix + 1, ch] - va) * tx
    lower = vb + (img[iy + 1, ix + 1, ch] - vb) * tx
    return upper + (lower - upper) * ty


@njit(inline="always", fastmath=True)
def fold(p, width):
    edge = F(width - 1)
    p = edge - abs(edge - abs(p))
    return min(max(F(0.001), p), edge - F(0.002))


@njit(parallel=True, fastmath=True, cache=True)
def trace(image, slope, active, pupil, camera):
    fl, dist, focus, dp, rad, weight, eta = camera
    height, width = image.shape[:2]
    points, ys, xs = slope.shape[:3]
    count = pupil.shape[1]
    flpx = F(width) / F(36) * fl
    free = F(1) - dist / focus
    scale = rad * free / dp
    excess = eta * eta - F(1)
    bound = F(0.133) * flpx
    factor = weight / F(points * count)
    output = image.copy()
    one = F(1.0)
    for row in prange(height):
        v = (F(row) + F(0.5) - F(0.5) * F(height)) / flpx
        y = v * dist / dp + F(0.5) * F(ys - 1)
        if y < 1 or y > ys - 2:
            continue
        for col in range(width):
            u = (F(col) + F(0.5) - F(0.5) * F(width)) / flpx
            x = u * dist / dp + F(0.5) * F(xs - 1)
            if x < 1 or x > xs - 2 or active[round(y), round(x)] == 0:
                continue
            iz = one / np.sqrt(one + u * u + v * v)
            nx = u * iz
            ny = v * iz
            nz = np.sqrt(excess + iz * iz)
            red = green = blue = F(0.0)
            for q in range(points):
                grad = slope[q]
                for i in range(count):
                    a = min(max(F(0.0), x + scale * pupil[q, i, 0]), F(xs) - F(1.002))
                    b = min(max(F(0.0), y + scale * pupil[q, i, 1]), F(ys) - F(1.002))
                    ix = int(a)
                    iy = int(b)
                    ax = a - F(ix)
                    ay = b - F(iy)
                    hx = sample(grad, ix, iy, ax, ay, 0)
                    hy = sample(grad, ix, iy, ax, ay, 1)
                    if hx * hx + hy * hy < F(5.0e-11):
                        continue
                    # Refraction at the wet glass. Tilt the exit normal by the
                    # slope of the film, then apply Snell's law.
                    normal = one / np.sqrt(one + hx * hx + hy * hy)
                    angle = (nz - nx * hx - ny * hy) * normal
                    d = angle * angle - excess
                    e = (np.sqrt(max(F(0.025), d)) - angle) * normal
                    depth = nz + e
                    dx = ((nx - e * hx) / depth - u) * flpx * free
                    dy = ((ny - e * hy) / depth - v) * flpx * free
                    length2 = dx * dx + dy * dy
                    if length2 > bound * bound:
                        fac = bound / np.sqrt(length2)
                        dx *= fac
                        dy *= fac
                    a = fold(F(col) + dx, width)
                    b = fold(F(row) + dy, height)
                    ix = int(a)
                    iy = int(b)
                    ax = a - F(ix)
                    ay = b - F(iy)
                    transmit = one - F(0.103) * min(
                        one, max(F(0.0), (F(0.24) - d) * F(5.0))
                    )
                    red += (
                        sample(image, ix, iy, ax, ay, 0) * transmit - image[row, col, 0]
                    )
                    green += (
                        sample(image, ix, iy, ax, ay, 1) * transmit - image[row, col, 1]
                    )
                    blue += (
                        sample(image, ix, iy, ax, ay, 2) * transmit - image[row, col, 2]
                    )
            output[row, col, 0] = max(F(0.0), image[row, col, 0] + factor * red)
            output[row, col, 1] = max(F(0.0), image[row, col, 1] + factor * green)
            output[row, col, 2] = max(F(0.0), image[row, col, 2] + factor * blue)
    return output
