"""Twelve whole figures drawn in a cell's motes, each across the cell: density 1 inside the figure and 0 outside, in membrane radii. `shards.density` calls these. Twin of
CytoplasmFigures.cs: the same numbers in both. The rules a figure has to meet are in Docs/CELL_PARTS.md, "Drawing a new layout"."""
import math

import numpy as np

# Comets: each path's axis and radius, and where on it the head is.
PATHS = ((0.4319, 0.8639, 0.2592, 0.56, 0.0), (-0.8536, 0.2988, 0.4268, 0.72, 1.1), (0.2261, -0.3618, 0.9044, 0.88, 2.3),
         (0.0, 0.5, -0.8660, 0.42, 3.4), (0.7198, 0.5998, 0.3499, 0.62, 4.4), (-0.5, -0.3, -0.8124, 0.80, 5.4))
# Spikes: six directions, each with its opposite; the corners of an icosahedron.
POINTS = ((0.0, 0.5257, 0.8507), (0.0, 0.5257, -0.8507), (0.5257, 0.8507, 0.0), (0.5257, -0.8507, 0.0), (0.8507, 0.0, 0.5257), (-0.8507, 0.0, 0.5257))


def _near(t, step):
    """How far t is from the nearest whole number of steps, and how many that is."""
    n = np.round(t / step)
    return t - n * step, n


def stairs(h, r, turn):
    """A post, and two flights of steps winding up it."""
    off, n = _near(h, 0.085)
    round_, _ = _near(turn - n * math.pi / 7, math.pi)
    return (np.abs(off) < 0.026) & (np.abs(round_) < 0.36) & (r < 0.66) | (r < 0.075) & (np.abs(h) < 0.95)


def lotus(h, r, turn):
    """Three cups of six petals, one inside another."""
    d = np.zeros(np.shape(h), bool)
    for k, (low, rise, wide) in enumerate(((-0.42, 0.42, 0.92), (-0.36, 0.95, 0.76), (-0.30, 2.1, 0.54))):
        side, _ = _near(turn - k * math.pi / 6, math.pi / 3)
        off = h - low - rise * r * r
        d |= (off * off < 0.0009 * (1 + 4 * rise * rise * r * r)) & (r < wide * (1 - 2.26 * side * side))
    return d


def comets(p, axis):
    """Six balls going round the core, each its own way, with a tail that thins out behind it."""
    d = np.zeros(len(p), bool)
    for x, y, z, w, at in PATHS:
        n = np.array([x, y, z])
        e = np.cross(n, axis)
        e /= np.linalg.norm(e)
        f = np.cross(n, e)
        h, u, v = p @ n, p @ e, p @ f
        t = np.mod(np.arctan2(v, u) - at, 2 * math.pi) / 4.2
        wide = 0.13 * (1 - np.minimum(t, 1))
        head = (u - w * math.cos(at)) ** 2 + (v - w * math.sin(at)) ** 2 + h * h < 0.0169
        d |= head | ((np.hypot(u, v) - w) ** 2 + h * h < wide * wide)
    return d


def spikes(p):
    """Twelve points standing out from the core, like a glass star's."""
    along = np.max(np.abs(p @ np.array(POINTS).T), 1)
    far = (p * p).sum(1)
    wide = 0.012 + 0.2067 * (1 - along)
    return (far - along * along < wide * wide) & (far > 0.0484)


def ladder(h, a, b):
    """Two ropes winding round each other, and the rungs between them."""
    c, s = 0.40 * np.cos(3.4 * h), 0.40 * np.sin(3.4 * h)
    rope = np.minimum((a - c) ** 2 + (b - s) ** 2, (a + c) ** 2 + (b + s) ** 2) < 0.0110
    off, n = _near(h, 0.15)
    c, s = np.cos(0.51 * n), np.sin(0.51 * n)
    along, side = a * c + b * s, b * c - a * s
    return rope | (side * side + off * off < 0.0018) & (np.abs(along) < 0.40)


def ripples(h, r):
    """A pond that something has just gone into."""
    return (np.abs(h - 0.13 * np.cos(19 * r) * np.exp(-1.2 * r)) < 0.042) & (r < 0.97)


def bell(h, r, turn):
    """A jellyfish: the bell, its rim, and eight arms trailing."""
    dome = (np.abs(np.sqrt(r * r + (h - 0.22) ** 2) - 0.60) < 0.040) & (h > 0.16)
    rim = (np.abs(r - 0.57) < 0.05) & (np.abs(h - 0.16) < 0.05)
    side, _ = _near(turn - 0.5 * np.sin(4 * h), math.pi / 4)
    arm = (r - 0.40 - 0.06 * np.sin(7 * h)) ** 2 + (r * np.sin(side)) ** 2 < 0.0030
    return dome | rim | arm & (h < 0.18) & (h > -0.90)


def shell(h, r, turn):
    """A nautilus: one tube winding out and widening as it goes."""
    d = np.zeros(np.shape(h), bool)
    for k in range(-1, 2):
        t = turn + 2 * math.pi * k + math.pi
        w = 0.13 * np.exp(0.165 * (t + 2 * math.pi))
        d |= (t > -2 * math.pi) & (t < 6.6) & (np.abs(np.sqrt((r - w) ** 2 + h * h) - 0.34 * w) < 0.030)
    return d


def planet(h, r):
    """A hollow ball round the core, and a flat ring round that with a gap in it."""
    return (np.abs(np.sqrt(r * r + h * h) - 0.34) < 0.035) | (np.abs(h) < 0.032) & (r > 0.50) & (r < 0.96) & (np.abs(r - 0.74) > 0.025)


def propeller(h, r, turn):
    """Three blades on a boss, each twisting towards its tip."""
    side, _ = _near(turn - 1.5 * h, 2 * math.pi / 3)
    across, twist = r * np.sin(side), 0.9 * (1 - r)
    thick, wide = h * np.cos(twist) - across * np.sin(twist), h * np.sin(twist) + across * np.cos(twist)
    blade = (np.abs(thick) < 0.052) & (np.abs(wide) < 0.12 + 0.24 * np.sin(math.pi * np.clip((r - 0.1) / 0.88, 0, 1)))
    return blade & (np.cos(side) > 0) & (r < 0.96) | (r < 0.10) & (np.abs(h) < 0.5)


def heart(h, a, b):
    """The outside of a heart, the kind on a card."""
    def inside(k):
        x, y, z = (1.45 * k * a) ** 2, k * (1.45 * h + 0.12), (1.45 * k * b) ** 2
        return (x + 3.6 * z + y * y - 1) ** 3 - (x + 0.18 * z) * y ** 3 < 0
    return inside(1.0) & ~inside(1.18)


def crown(h, r, turn):
    """A band, eight points standing up from it and leaning out, and a ball on each."""
    side, _ = _near(turn, math.pi / 4)
    top = 0.60 - 1.2732 * np.abs(side)
    wall = (np.abs(r - 0.60 - 0.14 * h) < 0.035) & (h > -0.42) & (h < top)
    band = (np.abs(r - 0.55) < 0.07) & (np.abs(h + 0.42) < 0.07)
    return wall | band | ((r * np.cos(side) - 0.69) ** 2 + (r * np.sin(side)) ** 2 + (h - 0.66) ** 2 < 0.0100)


def inside(layout, p, axis, across_a, across_b):
    """Which of the places p (n, 3) are in the figure called `layout`."""
    if layout == "comets":
        return comets(p, np.asarray(axis))
    if layout == "spikes":
        return spikes(p)
    h, a, b = p @ axis, p @ across_a, p @ across_b
    if layout in ("ladder", "heart"):
        return {"ladder": ladder, "heart": heart}[layout](h, a, b)
    r = np.hypot(a, b)
    if layout in ("ripples", "planet"):
        return {"ripples": ripples, "planet": planet}[layout](h, r)
    return {"stairs": stairs, "lotus": lotus, "bell": bell, "shell": shell, "propeller": propeller, "crown": crown}[layout](h, r, np.arctan2(b, a))


FIGURES = ("stairs", "lotus", "comets", "spikes", "ladder", "ripples", "bell", "shell", "planet", "propeller", "heart", "crown")
