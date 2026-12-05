"""How loud the microphone is, on a 0 to 1 scale. No GTK imports."""

import math

FLOOR_DB = -60.0  # empty meter
CEILING_DB = -6.0  # full meter


def level(samples: list[float]) -> float:
    """RMS loudness of floats in [-1, 1), placed on a decibel scale."""
    if not samples:
        return 0.0
    rms = math.sqrt(sum(value * value for value in samples) / len(samples))
    if rms <= 0:
        return 0.0
    decibels = 20 * math.log10(rms)
    return min(1.0, max(0.0, (decibels - FLOOR_DB) / (CEILING_DB - FLOOR_DB)))
