"""A pond skater standing over the core on nothing but the skin of the water, waiting for something to fall in.

Each foot makes a dent and nothing else. It has thousands of hairs on it and every one of them is dry.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pondskater"
SEED = 719
NAME = "It Has Never Got Its Feet Wet"
DESCRIPTION = "A pond skater is standing on the water with the core under it. It is listening with its feet, and it knows you are here. Fly under the arches of its legs, down one of them to the dent it makes, and low across the water between the willow leaves. Then go under, where every foot throws a dark spot with a bright ring round it on the floor of the pond."
PARTS = {"nucleus": "Waterlilies", "membrane": "Ducklings", "cytoplasm": ("Reedbed", "even"), "sky": "Stillwater"}
ORIGIN = {
    "maker": "a living pond skater and a very still evening",
    "today": "a creature is in a thing or outside it, and nothing has a skin you can stand on",
    "needs": "a surface: a creature light enough to live on the top of something, that feels every ripple through its feet and goes to see who made it",
}
Y = W.unit(np.array([-0.05, 0.90, 0.44]))
Z = W.unit(np.array([0.32, 0.0, -0.95]) - Y * (np.array([0.32, 0.0, -0.95]) @ Y))
X = np.cross(Y, Z)
WATER, LEAF, SKATER = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


FLAT = -500.0
FEET = [at(x, 0, z) for x, z in ((-610, 640), (-560, -700), (640, 620), (690, -560))]


def dent(x, z):
    """How the water lies: a dimple under each foot and three rings going out from it. Returns height and the ring's own strength."""
    y, crest = FLAT + 0.00012 * (x * x + z * z), 0.0
    for f in FEET:
        d = math.hypot(x - f @ X, z - f @ Z)
        y -= 74 * math.exp(-(d / 74) ** 2)
        if d < 470:
            v = math.cos((d - 140) * math.tau / 138) * (1 - d / 470) ** 0.5
            if d > 74:
                y += 17 * v
                crest = max(crest, v)
    return y, crest


def water(w):
    st = 54.0
    for i in range(-21, 22):
        for j in range(-21, 22):
            x, z = (i + 0.5 * (j % 2)) * st, j * st
            y, crest = dent(x, z)
            p = at(x, y, z)
            if not 480 < np.linalg.norm(p) < 1138:
                continue
            gx, gz = (dent(x + 8, z)[0] - y) / 8, (dent(x, z + 8)[0] - y) / 8
            w.part = "ring" if crest > 0.12 else "water"
            w.plate(p, Y - X * gx - Z * gz, X, (47, 24 if crest > 0.12 else 14, 47), WATER if crest > 0.12 else W.BLUE)


def skater(w):
    b = tube(w, (at(-520, 640, 60), at(-240, 730, 30), at(150, 740, 0), at(590, 600, -40)), [(0, 58), (0.15, 92), (0.4, 104), (0.7, 84), (1, 26)], [(0, 54), (0.15, 74), (0.4, 84), (0.7, 66), (1, 22)], 26, 40,
             lambda s, f, i, q: ("keel", WATER) if abs(f) < 0.3 else ("silver", W.BLUE) if abs(f) > 2.0 else ("back", SKATER), lo=560, thick=20)
    h, g = b.path(0.0), W.unit(b.path(0.0) - b.path(0.06))
    c = h + g * 70
    up = W.unit(Y - g * (Y @ g))
    s_ = np.cross(up, g)
    w.part = "head"
    ball(w, c, (s_, up, g), (84, 70, 92), 58, (34, 17, 34), SKATER)
    w.part = "beak"
    w.rod([hold(c + g * 96 - up * 20 + (g * 0.25 - up) * e, 480, 1130) for e in (10, 50, 90, 128)], 24, 22, 38, WATER, normal=g, taper=lambda t: 1.2 - 0.6 * t)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, c + s_ * m * 86 + g * 30 + up * 14, (s_, up, g), (54, 56, 56), 34, (29, 14, 29), LEAF)
        w.part = "feeler"
        w.rod(W.resample(np.array([hold(p, 480, 1125) for p in B.bezier([c + g * 90 + s_ * m * 40 + up * 30, c + g * 190 + s_ * m * 130 + up * 100, c + g * 250 + s_ * m * 260 + up * 20], 14)]), 38), 16, 15, 36, SKATER, normal=up)
        w.part = "arm"                                                     # the short pair, folded, for catching with
        a = b.path(0.14)
        P = W.resample(np.array([hold(p, 490, 1120) for p in B.bezier([a + s_ * m * 80 - up * 20, a + s_ * m * 250 + g * 60 - up * 20, a + s_ * m * 230 + g * 260 - up * 190, a + s_ * m * 90 + g * 330 - up * 250], 24)]), 38)
        w.rod(P, 34, 30, 37, SKATER, normal=up, taper=lambda t: 1.2 - 0.5 * t)
    for k, f in enumerate(FEET):                                           # the long pairs
        s = 0.30 if k in (0, 1) else 0.44
        m = 1 if f @ Z > 0 else -1
        root = b.path(s) + Z * m * 90
        flat = f / np.linalg.norm(f)
        foot = f + Y * (dent(f @ X, f @ Z)[0] + 44)
        leg = tube(w, (root, root * 0.45 + f * 0.62 + Y * 640, f * 1.14 + Y * 520, f * 1.10 - Y * 60, foot), [(0, 40), (0.4, 31), (1, 17)], [(0, 40), (0.4, 31), (1, 17)], 38, 30,
                   lambda s_, f_, i, q: ("knee", WATER) if i in (16, 17) else ("leg", W.BLUE if i % 9 == 8 else SKATER), back=Z, lo=520, hi=1100)
        w.part = "foot"
        w.rod([hold(foot + flat * e - Y * 6, 480, 1130) for e in (-60, -20, 20, 60, 100)], 30, 18, 38, SKATER, normal=Y)
    w.part = "tail"
    e, z = b.path(1.0), W.unit(b.path(1.0) - b.path(0.95))
    for m in (-1, 1):
        w.rod([hold(e + z * q + Z * m * q * 0.3, 480, 1125) for q in (20, 56, 92)], 17, 15, 34, WATER, normal=Y)


def bottom(w):
    """The floor of the pond. A dent in the water is a lens the wrong way round: under each foot a dark patch with a bright ring."""
    spots = [at((f @ X) * 0.50 + 40, 0, (f @ Z) * 0.50 - 30) for f in FEET]
    st = 52.0
    for i in range(-13, 14):
        for j in range(-13, 14):
            x, z = (i + 0.5 * (j % 2)) * st, j * st
            p = at(x, -925 + 9 * math.sin(0.03 * x) * math.cos(0.026 * z), z)
            if np.linalg.norm(p) > 1130:
                continue
            d = min(math.hypot(x - s @ X, z - s @ Z) for s in spots)
            if d > 172:
                w.part = "floor"
                w.plate(p, Y, X, (45, 16, 45), LEAF if (3 * i + j) % 7 else W.BLUE)
    for f, s in zip(FEET, spots):
        w.part = "bright"
        w.ring(s - Y * 905, Y, 136, 46, 24, 19, SKATER, face="axis")
        for k in range(5):                                                 # and the light on its way there
            d = X * math.cos(k * math.tau / 5) + Z * math.sin(k * math.tau / 5)
            a, b = f + Y * (FLAT - 40) + d * 150, s - Y * 860 + d * 136
            w.rod([a + (b - a) * t for t in (0.06, 0.24, 0.42, 0.60, 0.78, 0.94)], 9, 8, 60, W.BLUE, normal=Z)


def leaves(w):
    """Willow leaves, come down since this morning. Each one is a boat until it isn't."""
    for k, (x, z, a, L) in enumerate(((20, 760, 0.3, 480), (60, -820, 2.5, 430), (-880, 0, 1.4, 420), (930, 40, 1.8, 430), (290, 470, -0.7, 330))):
        g = X * math.cos(a) + Z * math.sin(a)
        s_ = np.cross(Y, g)
        n = int(L / 42)
        for i in range(n):
            t = (i + 0.5) / n
            wd = 84 * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.8
            for m in (-1, 1):
                for j in range(2):
                    u = (j + 0.5) / 2
                    p = at(x, dent(x, z)[0] + 56, z) + g * (t - 0.5) * L + s_ * m * (u * wd + 6) + Y * (46 * u * u + 150 * (t - 0.5) ** 2)
                    if 490 < np.linalg.norm(p) < 1130:
                        w.part = "leaf"
                        w.plate(p, Y - s_ * m * u * 0.8 - g * (t - 0.5) * 0.6, g, (wd / 2 * 0.9, 24, L / n * 0.9), LEAF if (i + j) % 6 else W.BLUE)


def build(w):
    skater(w)
    leaves(w)
    water(w)
    bottom(w)
    B.first(w, "eye", "beak", "head", "feeler", "arm", "foot", "tail", "keel", "knee", "leg", "back", "silver", "leaf", "ring", "bright", "water", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-40, 160, 1140).tolist(), "target": at(0, 20, 0).tolist(), "fov": 110},
    "face": {"pos": at(-1000, 560, 420).tolist(), "target": at(-420, 560, 40).tolist(), "fov": 92},
    "under": {"pos": at(380, -640, 860).tolist(), "target": at(-60, -860, -40).tolist(), "fov": 108},
    "water": {"pos": at(-620, -260, 1000).tolist(), "target": at(100, -380, 0).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Cattail", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Iris", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Frogspawn", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Backswimmer", "Mass"), ("Midge", "Time"), ("Tadpole", "Space"), ("Dragonfly", "Charge"))]
HIVES = []
