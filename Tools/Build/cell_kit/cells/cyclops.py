"""A copepod from a pond, the one they call Cyclops, with the core in its chest and its eggs in two bags behind.

There are more of these than of any other animal with legs. It is the size of a comma. It has one eye, which can tell light from dark and nothing
else, and it does everything by feel, with two long feelers held out to either side like a tightrope walker's pole. When something touches them it jumps.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "cyclops"
SEED = 1187
NAME = "One Eye Is Plenty"
DESCRIPTION = "A hunter out of a pond, no longer than a comma. It has a shell like a teardrop, eight paddles, two enormous feelers and one eye, and the eye can only tell it whether the light is on. It manages. The core is in its chest and next week is in the two bags behind. Go in between the hoops of its back, out past the paddles, and along a feeler to the very last bristle. Try not to touch it. It jumps."
ORIGIN = {
    "maker": "a hunter that feels the water move and leaps before it knows what at",
    "today": "a creature finds its food by a field it can always read (SCHOOLING)",
    "needs": "a hunter that hangs still until something swims past its feelers, and then jumps once",
}
SHELL, LIMB, EGG = W.TEAMS
A = W.unit([0.80, 0.28, 0.53])                                               # the way it faces
UP = W.unit(np.array([-0.2, 1.0, 0.1]) - A * (np.array([-0.2, 1.0, 0.1]) @ A))
S = np.cross(UP, A)


def about(f):
    return UP * math.cos(f) + S * math.sin(f)


def girth(s):
    """How wide it is, s along it: a teardrop, blunt in front."""
    return 505 * max(0.0, 1 - (abs(s - 60) / (665 if s > 60 else 700)) ** 2.3) ** 0.5


def hoop(w, s, r, wide, lean, part, dom, rim=None, skip=None, turn=0.0):
    n = max(8, int(math.tau * r / 52))
    for j in range(n):
        f = math.tau * (j + turn) / n
        if skip and skip(f):
            continue
        o = about(f) * np.array(1.0)
        w.part = part
        w.plate(A * s + o * r, W.unit(o + A * lean), np.cross(A, o), (wide, 12, math.tau * r / n * 0.90), dom if rim is None or j % 6 else rim)


def body(w):
    """One great shield over the head and chest, then the rings behind it, each tucked under the last, then the tail."""
    k = 0
    for s in np.arange(690, -430, -48.0):
        r = girth(s)
        if r < 40 or math.hypot(s, r) < 440:
            continue
        slope = -(girth(s + 8) - girth(s - 8)) / 16
        below = lambda f: abs((f + math.pi) % math.tau - math.pi) > 2.25 and -330 < s < 330      # open underneath, where the paddles are
        slot = lambda f, k=k: k % 5 == 3 and abs((f + math.pi) % math.tau - math.pi) < 1.2       # and five slits over the back
        hoop(w, s, r, 44, slope, "shield" if k % 5 != 4 else "seam", SHELL if k % 5 != 4 else W.BLUE, skip=lambda f: below(f) or slot(f), turn=0.5 * (k % 2))
        k += 1
    for q, (s, r, long) in enumerate(((-440, 372, 3), (-560, 268, 3), (-672, 178, 2), (-760, 112, 2))):
        for i in range(long):
            hoop(w, s - 40 * i, r * (1 - 0.055 * i) + (16 if i == 0 else 0), 37, -0.35, "ring" if i else "ring edge", SHELL if i else W.BLUE, turn=0.5 * (i % 2))
        for m in (-1, 1):                                                    # each ring ends in a point on either side
            w.part = "spur"
            w.rod([A * (s - 30) + S * m * r, A * (s - 90) + S * m * (r + 34), A * (s - 150) + S * m * (r + 26)], 40, 14, 34, SHELL, normal=UP, taper=lambda t: 1.2 - 0.95 * t)
    for i in range(7):
        hoop(w, -838 - 30 * i, 66 - 3 * i + 5 * (i % 2), 27, 0.0, "tail", SHELL if i % 3 else W.BLUE, turn=0.5 * (i % 2))
    for m in (-1, 1):                                                        # the fork, and its fans
        base = A * -1050 + S * m * 24
        d = W.unit(-A + S * m * 0.34)
        w.part = "fork"
        w.rod([base, base + d * 45, base + d * 90], 26, 24, 30, SHELL, normal=UP)


def fans(w):
    for m in (-1, 1):
        root = A * -1010 + S * m * 62
        for k in range(6):
            a = 0.35 + 0.30 * k
            d = W.unit(-A * math.cos(a) + S * m * math.sin(a) + UP * 0.12 * (k % 3 - 1))
            P, p = [], root + d * 20
            for i in range(16):
                P.append(p)
                d = W.unit(d - W.unit(p) * max(0, (np.linalg.norm(p) - 1030) / 500))
                p = p + d * 26
            feathered(w, np.array(P), 13, 38, UP, LIMB, "fan")


def feathered(w, L, wide, hair, n, dom, part, every=1):
    """A bristle with finer bristles down both sides."""
    w.part = part
    w.rod(L, wide, wide * 0.8, 25, dom, normal=n, taper=lambda t: 1.15 - 0.75 * t, fill=0.93)
    for i in range(2, len(L) - 1, every):
        g = W.unit(L[i + 1] - L[i - 1])
        s = W.unit(np.cross(n, g))
        h = hair * (1.1 - 0.7 * i / len(L))
        for m in (-1, 1):
            d = W.unit(s * m + g * 0.8)
            w.plate(L[i] + d * (wide * 0.5 + 6 + h / 2), n, d, (6, 5, h), W.BLUE if i % 4 == 0 else dom)


def feelers(w):
    """Seventeen joints a side, held out and a little back, with a bristle at every joint."""
    for m in (-1, 1):
        P, p, d = [], A * 560 + S * m * 330 + UP * 40, W.unit(S * m * 1.0 + A * 0.55 + UP * 0.12)
        for i in range(48):
            P.append(p)
            d = W.unit(d - A * 0.052 - UP * 0.004 * i / 8 - W.unit(p) * max(0, (np.linalg.norm(p) - 1000) / 420))
            p = p + d * 25
        P = np.array(P)
        for i in range(1, 47):
            t = i / 47
            g = W.unit(P[i + 1] - P[i - 1])
            r = (50 * (1 - t) ** 0.8 + 13) * (1.12 if i % 3 == 0 else 1.0)
            w.part = "feeler" if i % 3 else "joint"
            w.ring(P[i], g, r, 21, 9, max(5, int(r / 5.5)), LIMB if i % 3 else W.BLUE, face="out")
            if i % 3 == 0:
                for z in (-1, 1):
                    b = W.unit(A * (0.9 if z > 0 else -0.25) + g * 0.45 + UP * 0.35 * z)
                    q0 = P[i] + b * (r + 6)
                    L = [q0 + b * 24 * k + g * 1.6 * k * k for k in range(5 + (i // 3) % 3 + (4 if t > 0.85 else 0))]
                    if max(np.linalg.norm(q) for q in L) < 1160:
                        w.part = "bristle"
                        w.rod(np.array(L), 13, 10, 26, LIMB, normal=UP, taper=lambda t: 1.15 - 0.85 * t, fill=0.93)
        # and the short pair under them
        P, p, d = [], A * 590 + S * m * 200 - UP * 150, W.unit(S * m * 0.55 + A * 0.55 - UP * 0.6)
        for i in range(14):
            P.append(p)
            d = W.unit(d + A * 0.05)
            p = p + d * 26
        feathered(w, np.array(P), 30, 44, W.unit(A + UP), LIMB, "short feeler", 2)


def eye_of_it(w):
    """The eye: two cups back to back and a third below, each with a bead in it."""
    c = A * 752 + UP * 60
    for d in (W.unit(S + UP * 0.5), W.unit(-S + UP * 0.5), W.unit(-UP + A * 0.4)):
        x, y = W.tangent_pair(d)
        w.part = "eye"
        for r, h, n, tilt in ((26, -30, 5, 1.1), (50, -8, 9, 0.6), (60, 22, 11, 0.1)):
            for j in range(n):
                f = math.tau * j / n
                o = x * math.cos(f) + y * math.sin(f)
                w.plate(c + d * (48 + h) + o * r, W.unit(o - d * tilt), np.cross(d, o), (27, 8, math.tau * r / n * 0.86), EGG)
        for b in W.fibonacci(9):
            w.plate(c + d * 62 + b * 22, b, W.tangent_pair(b)[0], (17, 7, 17), W.BLUE)


def paddles(w):
    """Four pairs, joined across the middle so that both sides of a pair must beat together, each ending in two feathered blades."""
    for q in range(4):
        s = 300 - 165 * q
        swing = -0.75 + 0.42 * q                                             # the beat runs along them from back to front
        for m in (-1, 1):
            root = A * s + S * m * 150 - UP * (girth(s) - 20)
            d = W.unit(-UP + S * m * 0.36 + A * swing)
            w.part = "paddle"
            p = root
            for i, r in enumerate((52, 44)):
                for z in range(3):
                    w.ring(p + d * (15 + 30 * z), d, r - 4 * z, 26, 10, 9, LIMB if z else W.BLUE, face="out")
                p = p + d * 98
            for b in (-1, 1):
                e = W.unit(d + S * m * 0.34 * b + A * 0.10 * b)
                g = np.cross(e, W.unit(np.cross(e, A)))
                L = np.array([p + e * 27 * i + A * swing * 2.2 * i * i * 0.35 for i in range(13)])
                L = np.array([x for x in L if np.linalg.norm(x) < 1130])
                if len(L) > 5:
                    feathered(w, L, 31, 78, W.unit(A - e * (A @ e)), LIMB, "blade")


def eggs(w):
    """Two bags of them, hung either side of the tail. Each egg has the one that is coming curled up in it."""
    for m in (-1, 1):
        c, a = A * -800 + S * m * 372 - UP * 70, W.unit(-A + S * m * 0.42)
        x = W.unit(np.cross(a, UP))
        y = np.cross(a, x)
        laid = []
        for k, d in enumerate(W.fibonacci(30)):
            p = c + a * (d @ A) * 0 + x * d[0] * 118 + y * d[1] * 118 + a * d[2] * 196
            if np.linalg.norm(p) > 1108:
                continue
            laid.append(p)
            for q, e in enumerate(W.fibonacci(13)):
                if e @ W.unit(p - c) < -0.45:
                    continue
                w.part = "egg"
                w.plate(p + e * 41, e, W.tangent_pair(e)[0], (29, 9, 29), EGG if q % 6 else W.BLUE)
        w.part = "string"
        w.rod(np.array([A * -720 + S * m * 118, A * -735 + S * m * 175 - UP * 20, c - a * 190]), 20, 16, 30, W.BLUE, normal=UP)


def pond(w):
    """What it is hanging still for: small green rafts of four, with a horn at each corner, and it cannot see one of them."""
    e = setting.Empty(w, W.unit(np.array(SHOTS["whole"]["pos"])), 420)
    for k, p in enumerate(e.places(84, 84, 158)):
        z = W.unit(np.array([math.sin(1.9 * k), math.cos(2.7 * k), math.sin(0.8 * k + 1)]))
        x, y = W.tangent_pair(z)
        T = EGG if k % 5 < 3 else SHELL
        for i in range(4):
            o = (i - 1.5) * 34
            w.part = "raft"
            for j in range(5):
                f = math.tau * j / 5 + 0.3 * i
                r = x * math.cos(f) + z * math.sin(f)
                w.plate(p + x * o + r * 13, r, y, (15, 6, 70), T)
            if i in (0, 3):
                for u in (-1, 1):
                    h = W.unit(y * u + x * (1 if i else -1) * 0.75)
                    w.rod([p + x * o + y * u * 42, p + x * o + y * u * 42 + h * 28, p + x * o + y * u * 42 + h * 60], 9, 7, 27, W.BLUE, normal=z, taper=lambda t: 1.1 - 0.7 * t)


def build(w):
    eye_of_it(w)
    feelers(w)
    paddles(w)
    eggs(w)
    body(w)
    fans(w)
    pond(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (430 if i % 2 else 760), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "egg", "feeler", "bristle", "blade", "paddle", "shield")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(A * 940 + UP * 600 + S * 210, A * 40, 106),
    "face": eye(A * 1140 + UP * 40 + S * 60, A * 300, 104),
    "under": eye(-UP * 800 + A * 620 + S * 420, -UP * 300 - A * 60, 100),
    "eggs": eye(-A * 620 + UP * 560 + S * 640, -A * 740 + S * 120, 94),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Drizzle", "cytoplasm": ("Bubbles", "layers"), "sky": "Well"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "WaterHyacinth", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.3},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Time"), ("Daphne", "Charge"), ("Polliwog", "Mass"), ("Minnow", "Space"))]
HIVES = []
