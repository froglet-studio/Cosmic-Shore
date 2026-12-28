"""A bighorn ram with his head down, and the core is what he has hit.

The face is a shell bent round the back of the core. A horn as thick as a road leaves the crown on either side, goes back, down, forward
and up, and is still winding in when it ends. The fleece behind him is made of the same curl, two hundred times over.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "ram"
SEED = 251
NAME = "Both Horns"
DESCRIPTION = "A ram meets the core head on. Each horn is a road that winds in on itself. Ride the ridges round to the tip, cut across the brow from eye to eye, and lose whoever is behind you in the curls of the fleece."
PARTS = {"nucleus": "Sixgoesforapenny", "membrane": "Airyinhere", "cytoplasm": ("Sheepcount", "streams"), "sky": "Notinthemood"}
ORIGIN = {
    "maker": "a living ram, old enough to have a ridge on each horn for every winter",
    "today": "a thing that is hit loses prisms, and nothing else happens",
    "needs": "a shove: a creature that charges, stops dead against a mass, and sends the blow through it to whatever stands behind",
}
Y = W.unit(np.array([-0.10, 0.99, 0.08]))
Z = W.unit(np.array([-0.62, 0.0, -0.78]) - Y * (np.array([-0.62, 0.0, -0.78]) @ Y))      # the way he faces
X = np.cross(Y, Z)
HORN, FACE, WOOL = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def hold(p, lo=470.0, hi=1130.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def turn(q, a):
    return -Z * math.cos(q) + (Y * math.cos(a) + X * math.sin(a)) * math.sin(q)


def bump(x, y, sx, sy):
    return math.exp(-(x / sx) ** 2 - (y / sy) ** 2)


EYE = (1.12, 0.16)


def half(y):
    """How wide the face is at height y."""
    return float(np.interp(y, (-1.42, -1.30, -1.05, -0.55, 0.0, 0.35, 0.80, 1.10), (0.20, 0.46, 0.56, 0.62, 1.22, 1.38, 1.05, 0.62)))


def skin(x, y, lift=0.0):
    r = 800.0
    r -= 70 * bump(x, y + 0.45, 0.34, 0.75)                                # the bridge of the nose, a ram's is arched
    r -= 40 * bump(abs(x) - 0.92, y - 0.44, 0.30, 0.12)                    # the brow
    r += 40 * bump(abs(x) - EYE[0], y - EYE[1], 0.2, 0.13)
    r += 90 * max(0, abs(x) - 0.45 * half(y)) ** 2
    return turn(math.hypot(x, y), math.atan2(x, y)) * (r - lift)


def face(w):
    n = 40
    for j in range(n):
        y = -1.42 + 2.52 * (j + 0.5) / n
        h = half(y)
        m = max(4, int(round(2 * h * 800 / 47)))
        for i in range(m):
            x = -h + 2 * h * (i + 0.5) / m
            if math.hypot((abs(x) - EYE[0]) / 1.35, y - EYE[1]) < 0.155:
                continue
            u, v = skin(x + 0.02, y) - skin(x - 0.02, y), skin(x, y + 0.02) - skin(x, y - 0.02)
            w.part = "face"
            dom = FACE
            if y < -1.0 and abs(abs(x) - 0.20 - 0.35 * (y + 1.22)) < 0.075 and y > -1.27:
                dom = HORN                                                 # the nostrils, slanted
            elif y < -0.86:
                dom = WOOL                                                 # the pale muzzle
            elif abs(x) < 0.09:
                dom = W.BLUE
            w.plate(skin(x, y), np.cross(u, v), v, (np.linalg.norm(u) / 0.04 * 2 * h / m * 0.88, 11, np.linalg.norm(v) / 0.04 * 2.52 / n * 0.88), dom)
    for m in (-1, 1):
        w.part = "eye"
        p = skin(m * EYE[0], EYE[1], 4)
        nrm = W.unit(-W.unit(p) + Z * 0.7)
        across = W.unit(X - nrm * (X @ nrm))
        w.plate(p + nrm * 36, nrm, across, (40, 16, 128), W.BLUE)          # a pupil that lies on its side
        w.ring(p + nrm * 18, nrm, 104, 52, 18, 17, HORN, face="axis")
        w.ring(p + nrm * 2, nrm, 164, 44, 22, 23, WOOL, face="axis")
        w.part = "ear"                                                     # out to the side, under the horn
        a = skin(m * 1.24, -0.12)
        g = W.unit(X * m + Z * 0.35 - Y * 0.42)
        o = W.unit(np.cross(g, Y) * m + Z * 0.4)
        o = W.unit(o - g * (o @ g))
        s = np.cross(g, o)
        for i in range(6):
            t = (i + 0.5) / 6
            wide = 74 * math.sin(math.pi * (0.12 + 0.80 * t)) ** 0.7
            for q in (-1, 0, 1):
                w.plate(hold(a + g * (40 + 250 * t) + s * q * wide * 0.66 + o * 14 * abs(q)), W.unit(o - s * q * 0.4), g, (wide * 0.60, 12, 37), FACE if q else WOOL)


def horn(w, m):
    """Round and round, in a plane that leans open to whoever he faces."""
    axis = W.unit(Z * 0.90 - X * m * 0.42)
    up = W.unit(Y - axis * (Y @ axis))
    out = W.unit(np.cross(up, axis)) * 1.0
    out = out if out @ X * m > 0 else -out
    mid = X * m * 690 + Y * 130 - Z * 90
    turns, n = 1.32, 120
    P, R = [], []
    for i in range(n):
        t = i / (n - 1)
        a = -0.72 + math.tau * turns * t                                   # from the crown, over the top, out, down and in under the eye
        r = 352 * (1 - 0.30 * t)
        thick = 110 * (1 - t) ** 0.90 + 12
        p = mid + (up * math.cos(a) + out * math.sin(a)) * r + axis * (-150 + 330 * t ** 1.2)
        P.append(hold(p, 446 + thick, 1150 - thick))
        R.append(thick)
    P = np.array(P)
    for _ in range(3):
        P[1:-1] = (P[:-2] + P[1:-1] * 2 + P[2:]) / 4
    path = B.path(P)
    rows = 64
    size = [(i / (n - 1), R[i]) for i in range(n)]
    ridge = lambda s: float(np.interp(s, [a for a, _ in size], [b for _, b in size])) * (0.88 + 0.17 * abs(math.sin(math.pi * rows * s / 4)))
    body = B.Body(path, ridge, back=axis)
    w.part = "horn"
    body.lay(w, rows, 48, lambda s, f, i, k: W.BLUE if i % 12 == 11 else HORN, thick=26, fill=0.88)
    w.part = "tip"
    c, z, o, b = body.frame(1.0)
    for k in range(5):
        a = k / 5 * math.tau
        w.plate(c + z * 26 + (o * math.cos(a) + b * math.sin(a)) * 8, o * math.cos(a) + b * math.sin(a), z, (9, 8, 50), WOOL)
    for s in (0.16, 0.34):
        w.sow(body.at(s, 0.0, 14), body.out(s, 0.0), W.LEDGE)


def curl(w, d, size, hand, spin, dom):
    """One lock of fleece: a flat spiral lying on the shell."""
    u, v = W.tangent_pair(d)
    P = []
    n = 15
    for i in range(n):
        t = i / (n - 1)
        a = spin + hand * 1.75 * math.tau * t
        r = size * (1 - 0.80 * t)
        P.append(W.unit(d * 1000 + (u * math.cos(a) + v * math.sin(a)) * r) * (1010 - 90 * t))
    w.rod(P, 29, 26, size * 0.36, dom, normal=W.unit, taper=lambda t: 1.1 - 0.5 * t)


def fleece(w):
    w.part = "curl"
    n = 0
    for i, d in enumerate(W.fibonacci(330)):
        back = -(d @ Z)
        q, a = math.acos(max(-1, min(1, back))), math.atan2(d @ X, d @ Y)
        x, y = q * math.sin(a), q * math.cos(a)
        if back < -0.12 or y < -0.75 or (-0.6 < y < 1.0 and abs(x) < half(y) + 0.04):
            continue
        curl(w, d, 84, 1 if x > 0 else -1, i * 2.4, W.BLUE if n % 7 == 6 else WOOL)
        n += 1


def crag(w):
    """What he stands on: a mountain top in ledges, each a ring of split blocks a step higher than the last."""
    w.part = "rock"
    for j in range(8):
        lat = -0.58 - 0.105 * j
        n = int(math.tau * math.cos(lat) * 1100 / 88)
        for k in range(n):
            a = (k + 0.5 * (j % 2)) / n * math.tau
            crest = 0.5 + 0.5 * math.sin(3 * a + 1.3 * math.sin(2 * a) + j * 0.25)
            top = 1118 - 30 * j - 120 * crest * (0.4 + j / 8)
            d = Y * math.sin(lat) + (X * math.cos(a) + Z * math.sin(a)) * math.cos(lat)
            u = W.unit(np.cross(Y, d))
            v = np.cross(d, u)
            w.plate(d * top, d, u, (99, 26, 80), FACE if crest < 0.40 else W.BLUE)
            if k % 2 == j % 2:
                w.plate(d * (top + 38) + v * 40, v, u, (44, 14, 76), FACE)
            if (k * 5 + j * 3) % 17 == 0:
                w.sow(d * (top - 20), -d, W.CLIMB)


def build(w):
    face(w)
    for m in (-1, 1):
        horn(w, m)
    fleece(w)
    crag(w)
    B.first(w, "eye", "horn", "tip", "ear", "face")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 4, air=(430, 480))
    B.plots(w, W.LEDGE, 5, air=(600, 1080))
    B.plots(w, W.BASKET, 6, air=(600, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (Z * 1060 + X * 440 + Y * 150).tolist(), "target": (Y * 20).tolist(), "fov": 90},
    "side": {"pos": (X * 800 + Z * 840 + Y * 160).tolist(), "target": (-Z * 120).tolist(), "fov": 104},
    "horn": {"pos": (X * 640 + Z * 960 + Y * 100).tolist(), "target": (X * 690 + Y * 110).tolist(), "fov": 92},
    "under": {"pos": (-X * 420 - Y * 640 + Z * 840).tolist(), "target": (-Z * 260 + Y * 60).tolist(), "fov": 98},
}
FLORA = [
    {"species": "MossCampion", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.5},
    {"species": "Saxifrage", "element": "Charge", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Gentian", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Thistledown", "element": "Space", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ram", "Mass"), ("Ram", "Charge"), ("Wolf", "Time"), ("Hare", "Space"))]
HIVES = []
