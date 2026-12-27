"""It has been the wrong way round before, and there was nobody here to be lost.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "northissouth"
SEED = 2724
NAME = "North Is Going to Be Down There for a While"
DESCRIPTION = "Two thousand miles under your feet there is a sea of iron as wide as Mars, going round in great slow screws, and that is all that is telling the compass. Now and then it stumbles. The lines tangle, and there is a north in Brazil and another off Ireland, and for a thousand years nobody could say. Then it settles, and it has settled upside down. It is all written in the floor of the sea, in stripes, this way, that way, this way. The pigeons will not like it. The needle will turn round in your hand very slowly, over about forty grandmothers."
SUBJECT = "The Earth's magnetic field reversing, north and south poles changing places, with a compass and stripes on the sea floor."
ORIGIN = {
    "maker": "a sea of iron, going round",
    "today": "between norths",
    "needs": "about a thousand years",
}
NORTH, SOUTH, NEEDLE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
AXIS = W.unit([0.22, 1.0, 0.0])
# A field on its way over: a weak old north, a weaker new one, and four small poles that turned up in between.
POLES = [(W.unit(np.array(d, float)), q) for d, q in (([0.2, 1, -0.2], 1.0), ([-0.3, -1, 0.1], -1.1), ([0.9, 0.3, -0.5], -1.0), ([-0.9, 0.45, -0.3], 1.2),
                                                      ([-0.5, -0.4, -0.9], -1.1), ([0.6, -0.6, -0.6], 1.2), ([0.3, 0.2, 1.0], -0.9), ([-0.3, 0.6, 0.9], 0.7))]


def field(p):
    b = np.zeros(3)
    for d, q in POLES:
        r = p - d * 330
        b += q * r / np.linalg.norm(r) ** 3
    return b


def lines(w):
    """The lines, in a tangle: out of one north, and into whatever south is nearest."""
    for i, (d, q) in enumerate(POLES):
        if q < 0:
            continue
        u, v = W.tangent_pair(d)
        for k in range(17):
            f = math.tau * k / 17
            wide = (0.30, 0.62, 0.95)[k % 3]
            p = (d * math.cos(wide) + (u * math.cos(f) + v * math.sin(f)) * math.sin(wide)) * 476
            for n in range(90):
                b = W.unit(field(p))
                m = p + b * 21
                r = np.linalg.norm(m)
                if r < 464 and n > 3 or r > 1120:
                    break
                if fits(m, 464, 1120):
                    w.part = "line"
                    side = np.cross(b, W.unit(m))
                    w.plate(m, W.unit(np.cross(side, b)), b, (13, 11, 36), W.BLUE if n % 8 == 7 else NORTH if n < 14 + 5 * (k % 3) else SOUTH)
                p = p + b * 42
    for d, q in POLES:                                                       # a north and a south, wherever they have turned up
        u, v = W.tangent_pair(d)
        for m in range(3):
            r = 24 + 30 * m
            n = 5 + 6 * m
            for i in range(n):
                f = math.tau * i / n
                o = u * math.cos(f) + v * math.sin(f)
                w.part = "pole"
                w.plate(d * (468 + 7 * (2 - m)) + o * r, d, o, (math.tau * r / n - 4, 14, 26), NORTH if q > 0 else SOUTH)


def compass(w):
    """A compass, and a needle that is going round in it very slowly."""
    c = np.array([-330.0, -420.0, -770.0])
    n = W.unit([-0.10, 0.72, -0.68])
    x = W.unit(np.cross(UP, n))
    y = np.cross(n, x)
    for m in range(5):
        r = 22 + 42.0 * m
        k = max(5, int(math.tau * r / 40))
        for i in range(k):
            f = math.tau * i / k
            o = x * math.cos(f) + y * math.sin(f)
            w.part = "dial"
            w.plate(c + o * r + n * (24 if m == 4 else 0), n, o, (math.tau * r / k - 5, 24 if m == 4 else 9, 37), W.BLUE if m != 3 or i % 6 else NEEDLE)
    for g, dom, thick in ((0.9, NEEDLE, 20), (0.50, W.BLUE, 6), (0.18, W.BLUE, 6)):      # where it is, and where it was
        d = x * math.cos(g) + y * math.sin(g)
        for s in (-1, 1):
            for i in range(4):
                w.part = "needle" if thick > 6 else "was"
                w.plate(c + n * (34 if thick > 6 else 22) + d * s * (22 + 38 * i), n, d, ((34 - 7 * i) if thick > 6 else 7, thick, 36), dom if s > 0 or thick < 7 else SOUTH)


def screws(w):
    """The iron, going up and down in great slow screws, all standing the same way as the world turns."""
    a, b = W.tangent_pair(AXIS)
    for q in range(7):
        f = math.tau * q / 7 + 0.45
        o = a * math.cos(f) + b * math.sin(f)
        for i in range(44):
            for s in (0, math.pi):
                g = 0.42 * i * (1 if q % 2 else -1) + s
                y = 23.0 * (i - 21.5)
                e = o * math.cos(g) + np.cross(AXIS, o) * math.sin(g)
                p = o * 820 + AXIS * y + e * (92 - 0.00012 * y * y)
                if fits(p, 500, 1125) and p[2] > -560:
                    w.part = "iron"
                    t = W.unit(np.cross(AXIS, e) * (1 if q % 2 else -1) + AXIS * 0.6)
                    w.plate(p, e, t, (30, 14, 42), NEEDLE if i % 5 else W.BLUE)


def stripes(w):
    """The floor of the sea, that wrote it all down: this way, that way, this way, the same on both sides of the crack."""
    wide = (1, 2, 1, 3, 1, 1, 2, 3, 2, 1, 2)
    side = [k % 2 for k, n in enumerate(wide) for _ in range(n)]
    for i in range(-17, 18):
        for j in range(-15, 16):
            x, z = 56.0 * i, 56.0 * j
            y = -790 + 120 * math.exp(-(x / 170) ** 2) - 0.00012 * (x * x + z * z)
            p = np.array([x, y, z])
            if not fits(p, far=1130) or i == 0:
                continue
            w.part = "floor"
            w.plate(p, W.unit([240 * x / 28900 * math.exp(-(x / 170) ** 2), 1, 0]), [0, 0, 1], (50, 13, 50), SOUTH if side[min(abs(i) - 1, len(side) - 1)] else NORTH)
    for j in range(-15, 16):
        p = np.array([0.0, -664, 56.0 * j])
        if fits(p, far=1130):
            w.part = "crack"
            w.plate(p, UP, [0, 0, 1], (24, 13, 50), NEEDLE)


def build(w):
    compass(w)
    lines(w)
    screws(w)
    stripes(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "needle", "was", "pole", "dial", "line", "crack", "iron", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 180, -1110], [0, -90, 0], 110),
    "compass": eye([-300, -60, -1080], [-330, -440, -740], 96),
    "tangle": eye([560, 430, -640], [0, 0, 0], 108),
    "stripes": eye([-560, -330, 330], [120, -760, 0], 108),
}
PARTS = {"nucleus": "Mermaidrock", "membrane": "Compasses", "cytoplasm": ("Upsidedownday", "streams"), "sky": "Controlroom"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Goose", "Time", 5), ("Leatherback", "Mass", 3), ("Eel", "Charge", 3), ("Albatross", "Space", 3))]
HIVES = []
