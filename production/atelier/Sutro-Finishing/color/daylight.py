"""Daylight exposure for the flight over the western breakwater."""

import cv2
import numpy as np
from .light import adapt, carry, grain, luma, oblique, primary, shoulder, standard, toe


def print_exterior(image, config, frame):
    """Keep white water distinct from reflections of the sky in the glass."""
    light = carry(oblique(image, 1.074), 1.101)
    response = np.float32(
        [[0.982, 0.021, 0.006], [0.004, 1.015, -0.009], [0.003, 0.008, 1.017]]
    )
    light = cv2.transform(light, response)
    z = primary(light, 1.281, 0.546, 0.465, 0.071, -0.032, -0.771, 0.083)
    x = np.ascontiguousarray(z, dtype="f") * (2.0**0.24)
    standard(config).applyRGB(x)
    y = luma(x)
    dark = 1.0 - adapt(y / 0.413)
    bright = adapt((y - 0.714) / 0.29)
    x += (x - y[:, :, None]) * (0.056 - 0.132 * dark)[:, :, None]
    x += (0.0153 * dark - 0.009 * bright)[:, :, None] * np.float32([0.677, 0.857, 1.177])
    x = shoulder(toe(x, 0.0531, 0.0147), 0.938, 0.993)
    return grain(x, frame, 1.14)
