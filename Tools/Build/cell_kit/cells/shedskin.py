"""One serpent's skin, shed whole: a tunnel of scales wound round the core, with the mask of the head still on it.

The skin is a single tube two and a half thousand units long. It is torn along the belly in places, which is how a pilot
gets in and out, and it still has the two clear eye scales a snake sheds with the rest. Nothing of the serpent is here.
"""
import math

import numpy as np

import world as W

KEY = "shedskin"
SEED = 59
NAME = "Shed Skin"
DESCRIPTION = "A giant serpent crawled out of its skin and left it wound round the core. Fly in at the open mouth, ride the tunnel of scales, and leave by any tear in the belly."
PARTS = {"nucleus": "Snakecharmer", "membrane": "Dragonsiege", "cytoplasm": ("Bone", "knot"), "sky": "Knowsthistune"}
ORIGIN = {
    "maker": "a giant serpent that grew too big for its skin and swam out of it, so only the outer layer stayed",
    "today": "a body left behind stands as mass (ECOSYSTEM 26.2, 26.11), and the wearer sheds its outer layer when hurt (BUILDERS_AND_THIEVES 10)",
    "needs": "a creature that sheds as it grows: the layer it outgrows is laid down whole where it was, and the creature swims on",
}
R = 108.0
STEP = 27.0
TEARS = ((0.10, 0.17), (0.27, 0.36), (0.45, 0.52), (0.62, 0.70))     # where the belly is open, as shares of the length


def line(t):
    a = t * math.tau
    return (790 + 165 * math.cos(3 * a)) * W.unit(np.array([math.cos(2 * a), 0.80 * math.sin(3 * a), math.sin(2 * a)]))


def girth(t):
    """The head is a little wider than the neck; the last third thins to the tail."""
    head = 0.92 + 0.22 * math.exp(-((t - 0.030) / 0.018) ** 2)
    return R * head * (1 - 0.86 * max(0, (t - 0.62) / 0.38) ** 1.25)


def path():
    P = W.resample([line(t) for t in np.linspace(0.02, 0.955, 1800)], STEP)
    Z = W.unit(np.gradient(P, axis=0))
    return P, Z


def frame(p, z):
    up = W.unit(p)
    x = W.unit(np.cross(z, up))
    return x, np.cross(x, z)


def skin(w):
    P, Z = path()
    m = len(P)
    for i in range(m):
        t = i / (m - 1)
        r = girth(t)
        x, up = frame(P[i], Z[i])
        n = max(6, int(round(math.tau * r / 31)))
        torn = any(a < t < b for a, b in TEARS)
        ragged = 0.10 * math.sin(i * 2.3)
        for k in range(n):
            a = (k + 0.5 * (i % 2)) * math.tau / n
            c = math.cos(a)                             # 1 along the back, -1 along the belly
            if torn and c < -0.62 + ragged:
                continue
            o = x * math.sin(a) + up * c
            face = W.unit(o + Z[i] * 0.28)              # each scale lifts at its hind edge
            along = W.unit(Z[i] - face * float(Z[i] @ face))
            if c < -0.60:                               # belly scutes lie square and pale
                w.plate(P[i] + o * r, face, along, (22 * min(1, r / 70), 3, 20), W.BLUE)
                continue
            saddle = abs(((i % 16) / 16 - 0.5) * 2) + 0.9 * abs(math.sin(a)) < 0.95 and c > 0       # the pattern on the back
            dom = W.TEAMS[2] if saddle else W.TEAMS[1] if c > 0.15 else W.TEAMS[0]        # purple back, gold saddles, cyan flanks
            w.plate(P[i] + o * r, face, along + np.cross(face, along), (18.5, 3, 18.5), dom)
        if r > 60 and i % 6 == 2:
            w.sow(P[i] + up * (r + 9), up, W.LEDGE)
        if r > 60 and i % 6 == 5 and not torn:
            w.sow(P[i] - up * (r + 9), -up, W.WATER)
        if r > 80 and i % 9 == 4:
            s = 1 if (i // 9) % 2 else -1
            w.sow(P[i] + x * s * (r + 8), x * s, W.BED)
        if r > 90 and i % 14 == 7:
            w.sow(P[i] + up * (r - 9), -up, W.BASKET)
    return P, Z


def mask(w, P, Z):
    """The head: two jaws agape, the lips turned back where the serpent pushed out, and the two clear eye scales."""
    p0, fwd = P[0], -Z[0]
    x, up = frame(p0, fwd)
    r = girth(0.0)
    w.part = "mask"
    for jaw, (tilt, L) in ((1, (0.42, 270)), (-1, (0.62, 225))):
        for row in range(9):
            s = (row + 0.5) / 9
            wide = r * (1 - 0.50 * s ** 2.2)
            n = 9 - row // 4
            for k in range(n):
                b = ((k + 0.5) / n - 0.5) * 2.5
                o = x * math.sin(b) + up * jaw * math.cos(b)
                at = lambda q, wd: p0 + fwd * (16 + L * q) + up * jaw * tilt * L * q ** 1.2 + (x * math.sin(b) + up * jaw * math.cos(b) * 0.80) * wd
                here, there = at(s, wide), at(s + 0.05, r * (1 - 0.50 * (s + 0.05) ** 2.2))
                eye = jaw > 0 and row in (2, 3) and k in (1, n - 2)
                if eye:
                    continue
                w.plate(here, o, there - here, (wide * 2.5 / n * 0.82, 3, L / 9 * 0.82), W.BLUE if jaw < 0 and 2 < k < n - 3 else W.TEAMS[(row // 3) % 3])
        rim = []
        for b in np.linspace(-1.35, 1.35, 40):          # the turned-back lip
            q = 1.03 - 0.90 * (abs(b) / 1.35) ** 2.6
            wd = r * (1 - 0.50 * min(1, q) ** 2.2) + 7
            rim.append(p0 + fwd * (16 + L * q) + up * jaw * tilt * L * q ** 1.2 + (x * math.sin(b) + up * jaw * math.cos(b) * 0.80) * wd)
        w.rod(rim, 13, 6, 17, W.BLUE, normal=up * jaw)
    for m in (-1, 1):                                   # the eye scales, whole and round
        b = m * 1.0
        c = p0 + fwd * (16 + 270 * 0.33) + up * 0.42 * 270 * 0.33 ** 1.2 + (x * math.sin(b) + up * math.cos(b) * 0.80) * (r + 2)
        n = W.unit(x * m + up * 0.62)
        for rad, count in ((9, 5), (23, 11), (36, 17)):
            u, v = W.tangent_pair(n)
            for k in range(count):
                a = k * math.tau / count
                o = u * math.cos(a) + v * math.sin(a)
                w.plate(c + o * rad + n * (13 - rad * rad / 110), W.unit(n + o * rad / 60), o, (math.tau * rad / count * 0.8, 3, 11), W.BLUE if rad < 30 else W.TEAMS[(m + 1) // 2])


def shed(w, P, Z):
    """Loose scales that came away with the tears, drifting out of each one."""
    w.part = "loose"
    m = len(P)
    for a, b in TEARS:
        for k in range(26):
            i = int((a + (b - a) * w.rng.random()) * (m - 1))
            x, up = frame(P[i], Z[i])
            far = 30 + 190 * (k / 26) ** 1.3
            at = P[i] - up * (girth(i / (m - 1)) + far) + x * w.rng.normal() * (24 + far * 0.35)
            f = W.unit(w.rng.normal(size=3))
            w.plate(at, f, W.tangent_pair(f)[0], (17, 3, 17), W.TEAMS[k % 3])


def build(w):
    w.part = "skin"
    P, Z = skin(w)
    mask(w, P, Z)
    shed(w, P, Z)


def ride(t, ahead, lift=0.0, side=0.0, fov=84):
    a, b = line(t), line(t + ahead)
    x, up = frame(a, W.unit(b - a))
    return {"pos": (a + up * lift + x * side).tolist(), "target": b.tolist(), "fov": fov}


def _face():
    """Ahead of the head and to one side, level with the eyes."""
    P, Z = path()
    x, up = frame(P[0], -Z[0])
    return {"pos": (P[0] - Z[0] * 640 + x * 330 + up * 150).tolist(), "target": (P[0] - Z[0] * 60).tolist(), "fov": 56}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1010, "distance": 0.92, "centreOrigin": True, "fov": 48},
    "inside": ride(0.245, 0.045, 0, 0, 88),
    "mask": _face(),
    "back": ride(0.38, 0.06, 260, 160, 70),
}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 12, "cap": 18, "sites": W.LEDGE, "scale": 1.3},
    {"species": "Haircap", "element": "Space", "count": 10, "cap": 16, "sites": W.LEDGE, "scale": 0.9},
    {"species": "MapLichen", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.6},
    {"species": "Rosette", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.4},
    {"species": "BeardLichen", "element": "Time", "count": 10, "cap": 16, "sites": W.WATER, "scale": 0.8},
    {"species": "Tendril", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.0},
    {"species": "VeilLantern", "element": "Space", "count": 6, "cap": 8, "sites": W.BASKET, "scale": 1.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Time"), ("Beetle", "Charge"), ("Wisp", "Space"), ("Rootvole", "Mass"), ("Glasscud", "Time"), ("Dragonfly", "Space"))]
HIVES = []
