"""A sextant shooting the sun at noon: the core for the sun, a great toothed arc below it with a long arm swinging over the marks, two small mirrors and a telescope with an eye at it, the beam that goes sun to mirror to mirror to eye, and the sea with a second sun sitting exactly on its edge, and the ship's clock in its box saying noon.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "noonexactly"
SEED = 2563
NAME = "Bring the Sun Down"
DESCRIPTION = "You bring the sun down. That is what they say and that is what you do. The core is the sun. You look at the flat edge of the sea through the one half of the glass, and you swing the long arm, and in the other half the sun slides down the sky as if you had it on a string, until it is just sitting on the water with nothing under it. Then you rock it, a bit to the left and a bit to the right, and you shout now. Somebody down below writes the second in a book. Fly along the beam. It goes from the sun to the top mirror to the small mirror to the eye, and there are only two bends in it. The teeth on the arc are for the last little bit. After that it is sums, and then you put your finger on a map of nothing but water and say, we are here."
ORIGIN = {
    "maker": "people who were a long way from land and wished to know how long",
    "today": "local noon, a small swell, on a deck that will not keep still",
    "needs": "a sun, an edge, two mirrors, and somebody below with a clock",
}
BRASS, SEA, BEAM = (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1])
UP = np.array([0.0, 1.0, 0.0])
PIVOT = np.array([0.0, 640.0, -330.0])
SWING = 0.30


def spot(r, f, z=0.0):
    """A place on the frame: r from the pivot, f round from straight down, z out of its face. The frame leans back over the core."""
    d = np.array([math.sin(f), -math.cos(f), 0])
    face = W.unit([0, 0.10, -1])
    y = W.unit(UP - face * face[1])
    x = np.cross(y, face)
    x = x if x[0] > 0 else -x
    return PIVOT + (x * d[0] + y * d[1]) * r + face * (z + 170 * math.sin(math.pi * min(1, r / 1250)))


FACE = W.unit([0, 0.10, -1])


def frame(w):
    R = 1190
    n = 56
    span = 0.66
    for i in range(n):                                                       # the arc: a body, a pale strip with marks and the teeth
        f = -span + 2 * span * (i + 0.5) / n
        d = W.unit(spot(R + 10, f) - spot(R - 10, f))
        t = W.unit(spot(R, f + 0.01) - spot(R, f - 0.01))
        far = 2 * span * R / n
        for r, wide, thick, col in ((R - 88, 34, 30, BRASS), (R - 47, 38, 14, W.BLUE), (R - 8, 34, 30, BRASS)):
            p = spot(r, f)
            if np.linalg.norm(p) < 1130:
                w.part = "arc"
                w.plate(p, FACE, t, (wide, thick, far * 0.95 * r / R), col)
        p = spot(R + 24, f)
        if np.linalg.norm(p) < 1140:
            w.part = "tooth"
            w.plate(p, FACE, d, (far * 0.46, 24, 26), BRASS)
        long = 34 if i % 5 == 0 else 20
        w.part = "mark"
        w.plate(spot(R - 47 + (17 - long / 2), f, 17), FACE, d, (6, 9, long), BEAM)
    for s in (-1, 1):                                                        # the two straight sides
        pts = [spot(r, s * 0.60) for r in np.linspace(120, R - 110, 25)]
        w.part = "frame"
        w.rod([p for p in pts if np.linalg.norm(p) > 460], 34, 40, 48, BRASS, normal=FACE)
    for r0, m in ((690, 15), (930, 21)):                                     # and the curls that hold them apart
        pts = [spot(r0 + 46 * math.cos(f * 7.5), f) for f in np.linspace(-0.57, 0.57, m)]
        w.part = "frame"
        for a, b in zip(pts, pts[1:]):
            if min(np.linalg.norm(a), np.linalg.norm(b)) > 462:
                w.rod([a, b], 24, 30, 46, BRASS, normal=FACE)
    for k in range(-2, 3):                                                   # rings in the frame
        c = spot(812, k * 0.20)
        for j in range(16):
            f = math.tau * j / 16
            e = np.array([math.cos(f), math.sin(f), 0])
            e = W.unit(e - FACE * (e @ FACE))
            if np.linalg.norm(c + e * 58) > 470:
                w.part = "ring"
                w.plate(c + e * 58, FACE, e, (21, 24, 17), W.BLUE if k % 2 else BRASS)


def index_arm(w):
    """The arm that swings, with its clamp, its little drum and the glass for reading the marks."""
    pts = [spot(r, SWING, 74) for r in np.linspace(-60, 1185, 34)]
    for a, b in zip(pts, pts[1:]):
        w.part = "arm"
        g = W.unit(b - a)
        w.plate((a + b) / 2, FACE, g, (54, 17, np.linalg.norm(b - a) * 0.95), W.BLUE)
        s = np.cross(g, FACE)
        for e in (-1, 1):
            w.plate((a + b) / 2 + s * e * 36, FACE, g, (13, 26, np.linalg.norm(b - a) * 0.95), BRASS)
    for r in (0, 30, 60):
        c = spot(1125, SWING, 104 + r * 0.8)
        m = 14
        for j in range(m):
            f = math.tau * j / m
            e = W.unit(np.array([math.cos(f), math.sin(f), 0]))
            w.part = "drum"
            w.plate(c + e * 48, e, FACE, (20, 13, 21), BRASS if j % 2 else W.BLUE)


def mirror(w, c, n, wide, high, name):
    n = W.unit(n)
    y = W.unit(UP - n * n[1])
    x = np.cross(y, n)
    k = 4
    for i in range(k):
        for j in range(k):
            w.part = name
            w.plate(c + x * wide * ((i + 0.5) / k - 0.5) + y * high * ((j + 0.5) / k - 0.5), n, y, (wide / k * 0.94, 10, high / k * 0.94), W.BLUE)
    for q in range(4):
        e, g, a, b = ((x, y, wide, high), (y, x, high, wide), (-x, y, wide, high), (-y, x, high, wide))[q]
        w.part = name
        for h in (-0.25, 0.25):
            w.plate(c + e * (a / 2 + 13) + g * b * h, n, g, (20, 26, b / 2 * 0.95), BRASS)


EYE = np.array([820.0, 120.0, -470.0])
SMALL = np.array([-640.0, 190.0, -520.0])
TOP = PIVOT + FACE * 170 + np.array([0, 40, 0])


def optics(w):
    """Both mirrors, the coloured shades on their hinge, the telescope and the eye."""
    a = W.unit(np.array([0, 0, 0]) - TOP)
    b = W.unit(SMALL - TOP)
    mirror(w, TOP, a + b, 190, 150, "top mirror")
    c = W.unit(TOP - SMALL)
    d = W.unit(EYE - SMALL)
    mirror(w, SMALL, c + d, 170, 190, "small mirror")
    g = W.unit(EYE - SMALL)
    x = W.unit(np.cross(UP, g))
    y = np.cross(g, x)
    for i in range(15):
        p = EYE - g * (390 - 27 * i)
        r = 86 if i < 3 else 66 if i < 9 else 52
        m = int(math.tau * r / 34)
        for j in range(m):
            f = math.tau * j / m
            e = x * math.cos(f) + y * math.sin(f)
            if np.linalg.norm(p + e * r) > 455:
                w.part = "telescope"
                w.plate(p + e * r, e, g, (math.tau * r / m * 0.92, 13, 26), W.BLUE if i in (2, 9) else BRASS)
    c = EYE + g * 110                                                        # the eye itself, screwed up
    c = c * min(1, 1020 / np.linalg.norm(c))
    for r, n, col, z in ((22, 8, W.BLUE, 0), (52, 14, SEA, 8), (92, 22, W.BLUE, 24)):
        for j in range(n):
            f = math.tau * j / n
            e = x * math.cos(f) + y * math.sin(f) * (0.75 if r > 60 else 1)
            w.part = "eye"
            w.plate(c + e * r + g * z, -g + e * 0.3 * (r > 60), e, (math.tau * r / n * 0.85, 16, 27), col)
    for k in range(9):
        t = (k - 4) / 4
        q = c + x * 112 * t + y * (92 - 34 * t * t) + g * 20
        w.part = "lash"
        w.rod([q, q + y * 34 - g * 30 + x * 14 * t, q + y * 52 - g * 74 + x * 30 * t], 11, 11, 34, BEAM)
    for k in range(3):                                                       # the dark shades, two of them swung away
        h = TOP + (SMALL - TOP) * 0.36
        v = W.unit(SMALL - TOP)
        a, b = W.tangent_pair(v)
        q = h + b * (150 * k) + v * 26 * k
        for j in range(16):
            f = math.tau * j / 16
            e = a * math.cos(f) + b * math.sin(f)
            if np.linalg.norm(q + e * 66) < 1130:
                w.part = "shade"
                w.plate(q + e * 66, v, e, (24, 15, 24), BEAM)


def beam(w):
    """The light: from the sun up to the top mirror, across and down to the small one, and over to the eye."""
    def ray(a, b, spread, t0, t1):
        g = W.unit(b - a)
        x, y = W.tangent_pair(g)
        far = np.linalg.norm(b - a)
        for k in range(6):
            f = math.tau * k / 6
            e = (x * math.cos(f) + y * math.sin(f)) * spread
            m = int(far * (t1 - t0) / 62)
            for i in range(m):
                if (i + k) % 3 == 2:
                    continue
                p = a + (b - a) * (t0 + (t1 - t0) * (i + 0.5) / m) + e
                if 440 < np.linalg.norm(p) < 1120:
                    w.part = "beam"
                    w.plate(p, e, g, (19, 19, 56), BEAM)
    ray(np.zeros(3), TOP, 44, 0.55, 0.96)
    ray(TOP, SMALL, 40, 0.05, 0.95)
    ray(SMALL, EYE, 34, 0.06, 0.70)


def sea(w):
    """The swell, and on its far edge the second sun, sitting exactly on it."""
    for i in range(-11, 12):
        for j in range(-8, 13):
            x, z = i * 84.0, j * 84.0
            h = lambda a, b: -760 + 34 * math.sin(a * 0.006 + b * 0.011) + 18 * math.sin(b * 0.021 - a * 0.009)
            p = np.array([x, h(x, z), z])
            if not 560 < np.linalg.norm(p) < 1120:
                continue
            n = W.unit([h(x - 9, z) - h(x + 9, z), 18, h(x, z - 9) - h(x, z + 9)])
            w.part = "sea"
            w.plate(p, n, [1, 0, 0.2], (80, 11, 78), BEAM if h(x, z) > -734 else W.BLUE if (i * 3 + j * 5) % 11 == 0 else SEA)
    c = np.array([-300.0, -575.0, 790.0])
    n = W.unit(-c)
    x = W.unit(np.cross(UP, n))
    y = np.cross(n, x)
    for r in range(4):
        m = max(1, 7 * r)
        for j in range(m):
            f = math.tau * j / m
            e = x * math.cos(f) + y * math.sin(f)
            w.part = "second sun"
            w.plate(c + e * 44 * r, n, e if r else x, (42, 18, 42), BRASS if r < 3 else W.BLUE)
    for j in range(12):
        f = math.tau * j / 12
        e = x * math.cos(f) + y * math.sin(f)
        if e[1] > -0.55:
            w.part = "second sun"
            w.plate(c + e * (212 + 18 * (j % 2)), n, e, (20, 14, 74), BRASS)


def clock(w):
    """The clock from below, in its open box: a dial that says noon, hung in two rings so that it stays level."""
    c = np.array([-640.0, -520.0, -520.0])
    n = W.unit([0.30, 0.52, -0.85])
    y = W.unit(UP - n * n[1])
    x = np.cross(y, n)
    for r, m, col, z, t in ((34, 8, W.BLUE, 0, 32), (72, 16, W.BLUE, 0, 36), (110, 22, W.BLUE, 0, 36), (142, 28, BRASS, 12, 24), (178, 32, BRASS, -8, 18), (212, 36, W.BLUE, -22, 18)):
        for j in range(m):
            f = math.tau * j / m
            e = x * math.cos(f) + y * math.sin(f)
            w.part = "dial" if r < 140 else "gimbal"
            w.plate(c + e * r + n * z, n, e, (math.tau * r / m * 0.9, 14 if r < 140 else 24, t), col)
    for j in range(12):
        f = math.tau * j / 12
        e = x * math.sin(f) + y * math.cos(f)
        w.part = "hour"
        w.plate(c + e * 112 + n * 19, n, e, (11, 14, 34 if j % 3 == 0 else 20), BEAM)
    for r, wide, z, a in ((66, 17, 24, 0.0), (88, 11, 42, 0.045)):
        e = x * math.sin(a) + y * math.cos(a)
        w.part = "hand"
        w.plate(c + e * (r / 2 - 6) + n * z, n, e, (wide, 14, r), BEAM if r < 70 else BRASS)
    for q in range(4):                                                       # the box
        e, g = ((x, y), (y, x), (-x, y), (-y, x))[q]
        for k in range(6):
            for h in range(2):
                p = c + e * 252 + g * (k - 2.5) * 82 - n * (28 + 62 * h)
                if 450 < np.linalg.norm(p) < 1130:
                    w.part = "box"
                    w.plate(p, e, n, (77, 16, 58), BRASS if h == 0 else BEAM)


def build(w):
    clock(w)
    optics(w)
    index_arm(w)
    frame(w)
    beam(w)
    sea(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1000), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "top mirror", "small mirror", "telescope", "eye", "arm", "drum", "arc", "frame", "ring", "mark", "tooth", "shade", "hand", "hour", "dial", "gimbal", "box", "second sun", "lash", "beam", "sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([130, 120, -1150], [0, 60, 0], 106),
    "eye": eye([240, 420, -1010], [620, 130, -470], 92),
    "arc": eye([-520, -330, -940], [120, -470, -480], 96),
    "sea": eye([150, -520, 60], [-330, -585, 800], 84),
}
PARTS = {"nucleus": "Thereistheboat", "membrane": "Shipanddolphins", "cytoplasm": ("Waiting", "hourglass"), "sky": "Parting"}
FLORA = [
    {"species": "PricklyPear", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tern", "Space", 4), ("Koi", "Mass", 3), ("Crab", "Charge", 3), ("Penguin", "Time", 3))]
HIVES = []
