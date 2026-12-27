"""One ant plant on a bough, a great lumpy bulb with the front cut away, all rooms and corridors inside, let to ants, and the core in the hall.

The plant has never been inside.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "antplant"
SEED = 3413
NAME = "The Rent Is Very Reasonable"
DESCRIPTION = "It hangs in a tree, and it is the size of a football, and it is the ugliest thing you ever saw. It is grey, it has lumps on. It has about four leaves on the top, like a hat somebody has left on a boiler. And if you cut it open, it is a block of flats. It is all rooms. There are corridors, there is a nursery, there is a front door and a back door, and there is a room at the bottom with nothing in it but rubbish. And the ants did not make it. That is what they thought for two hundred years, that ants had got in and made a mess. No. It grows like that. It grows the whole thing, with the doors, on the off chance. And the ants move in, and they do not pay, but they do put the rubbish in the right room, and the plant eats it. And nobody has ever had to have a word with anybody. Fly in at the front, round the hall, up a corridor, and out by the back. Wipe your feet."
ORIGIN = {
    "maker": "a mangrove bough with no soil on it, and four thousand quiet tenants",
    "today": "a flora stands in its food",
    "needs": "a flora that builds rooms, and is fed by whoever lives in them",
}
U = W.unit(np.array([-0.05, 0.99, -0.02]))
G = W.unit(np.array([0.7, 0.05, 0.71]) - U * (np.array([0.7, 0.05, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 930.0


def land(s, g):
    r = math.hypot(s, g)
    return -min(DEEP + 14 * math.sin(s / 105) * math.cos(g / 95), math.sqrt(max(1.0, 1135 ** 2 - r * r)))


def fern(w, p, up, m, L, dom):
    """A shuttlecock of fronds, each with its pinnae in pairs."""
    for q in range(6):
        h = T.round_about(up, 1.047 * q + m)
        b = [p + up * L * 0.8 * math.sin(1.9 * t) + h * L * t for t in np.linspace(0.05, 1, 6)]
        if max(np.linalg.norm(x) for x in b) > 1140 or min(np.linalg.norm(x) for x in b) < 450:
            continue
        w.rod(b, 11, 11, L * 0.25, dom)
        for k, (x, y) in enumerate(zip(b[1:], b)):
            for z in (-1, 1):
                d = W.unit(np.cross(up, h) * z + W.unit(x - y) * 0.5)
                e = L * 0.21 * (1 - 0.13 * k)
                w.plate(x + d * e, W.unit(np.cross(d, x - y)), d, (L * 0.075, 11, e), dom)


def floor(w, turf, n=560, seed=0.0, skip=0.0):
    for m in range(n):
        a, r = m * W.GOLDEN + seed, 1105 * math.sqrt((m + 0.5) / n)
        s, g = r * math.cos(a), r * math.sin(a)
        if r < skip:
            continue
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 780 else 0.1))
        p = P(s, land(s, g), g)
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 6, 66), turf)
        if m % 50 == 0:
            w.sow(p + up * 14, up, W.BED)


def tree(w, foot, H, girth, bark, leaves, k, low=0.45, n=22, L=230):
    """A broad tree of the wood's edge: a trunk, boughs, and leaves in sprays."""
    lean = T.round_about(U, k * 2.1) * 0.10
    f = lambda t: foot + (U + lean * t) * H * t + T.round_about(U, k) * 18 * math.sin(5 * t)
    path = [p for p in (f(t) for t in np.linspace(0, 1, 13)) if np.linalg.norm(p) < 1120]
    T.stem(w, path, lambda t: girth * (1 - 0.62 * t), 8, 64, bark, thick=15, furrow=0.10)
    m = len(path) - 1
    for q in range(n):
        x = low + (0.99 - low) * q / (n - 1)
        p = path[int(m * x)]
        o = T.round_about(U, q * W.GOLDEN + k)
        d = W.unit(o + U * 0.55)
        e = L * (1.15 - 0.6 * abs(x - 0.72) / 0.3)
        b = [p + d * e * t - U * e * 0.22 * t * t for t in np.linspace(0, 1, 5)]
        if any(not 640 < np.linalg.norm(y) < 1135 or not clear(y, 280) for y in b):
            continue
        w.rod(b, 15, 13, e / 4.2, bark)
        for j, y in enumerate(b[1:]):
            for z in (-1, 1):
                h = W.unit(np.cross(U, o) * z + d * 0.6)
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=8)


def build(w):
    leaf_, second, subject = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    lump = lambda d: 1 + 0.05 * math.sin(5 * d[0] + 2) * math.sin(4 * d[1]) + 0.045 * math.sin(7 * d[2] + 3 * d[0])
    A, V = np.linspace(0, math.tau, 53), np.linspace(0.03, 0.97, 27)
    way = lambda a, v: P(math.sin(math.pi * v) * math.cos(a), math.cos(math.pi * v), math.sin(math.pi * v) * math.sin(a))
    front = lambda d: d @ G > 0.50
    doors = [W.unit(P(*x)) for x in ((-0.9, 0.1, 0.1), (0.85, -0.35, 0.05), (0.5, 0.75, -0.3), (-0.45, -0.6, -0.65), (0.1, 0.1, -1.0), (0.75, 0.3, -0.6), (-0.7, 0.55, -0.45))]
    rooms = [d for d in W.fibonacci(26) if not front(d)]
    w.part = "great skin"
    f = lambda a, v: way(a, v) * 735 * lump(way(a, v))
    T.sheet(w, f, A, V, subject, thick=12, skip=lambda i, j: front(way(mid(A, i), mid(V, j))) or max(way(mid(A, i), mid(V, j)) @ d for d in doors) > 0.965 or not ok(f(mid(A, i), mid(V, j))))
    w.part = "great hall"                                       # the inside wall, with a way through to every room
    B_, V2 = np.linspace(0, math.tau, 41), np.linspace(0.04, 0.96, 21)
    h_ = lambda a, v: way(a, v) * 520
    T.sheet(w, h_, B_, V2, leaf_, thick=11, skip=lambda i, j: front(way(mid(B_, i), mid(V2, j))) or max(way(mid(B_, i), mid(V2, j)) @ d for d in rooms) > 0.972 or not ok(h_(mid(B_, i), mid(V2, j))))
    w.part = "great cut"                                        # where the front came off: walls, and the ends of corridors
    flat = [P(604 * math.cos(math.tau * (q + 0.5) / 11), 604 * math.sin(math.tau * (q + 0.5) / 11), 0) for q in range(11)]
    for ring, r in enumerate(range(478, 738, 40)):
        n = int(math.tau * r / 42)
        for k in range(n):
            a = math.tau * (k + 0.5 * (ring % 2)) / n
            o = P(math.cos(a), math.sin(a), 0); m = min(np.linalg.norm(o * r - c) for c in flat)
            p = o * r + G * (372 - 0.0007 * (r - 600) ** 2)
            if m > 84 and ok(p):                                # eleven rooms, papered
                w.plate(p, G, o, (math.tau * r / n * 0.88, 26, 35), leaf_ if m < 124 else subject)
    def ant(p, d, up, L):
        was, w.part = w.part, "ants"
        sd = np.cross(d, up)
        for t, r_, l_ in ((-0.30, 0.17, 0.36), (0.06, 0.09, 0.22), (0.34, 0.13, 0.22)):
            if ok(p + d * L * t):
                w.plate(p + d * L * t, up, d, (L * r_ * 2, L * r_ * 1.5, L * l_), second)
        for z in (-1, 1):
            for t in (-0.05, 0.08, 0.21):
                h = W.unit(sd * z + d * (t - 0.08) * 3)
                if ok(p + h * L * 0.3):
                    w.plate(p + d * L * t * 0.7 + h * L * 0.29, up, h, (L * 0.045, L * 0.045, L * 0.32), second)
        w.part = was
    for q, c in enumerate(flat):                                # everybody in
        ant(c + G * 356, T.round_about(G, 1.9 * q), G, 138)
    for i, d in enumerate(W.fibonacci(46)):                     # some at home
        if front(d) or max(d @ e for e in rooms) > 0.95:
            continue
        t_ = T.round_about(d, 1.7 * i)
        ant(d * 474, t_, -d, 92)
    for i, d in enumerate(W.fibonacci(38)):                     # and some going out
        if d @ G > 0.42 or max(d @ e for e in doors) > 0.95:
            continue
        ant(d * (735 * lump(d) + 44), T.round_about(d, 2.3 * i), d, 128)
    w.part = "great bough"                                      # what it hangs on to
    run = [P(-1050 + 2100 * t, 640 + 130 * math.sin(2.6 * t + 0.4), -470 - 160 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 50)]
    run = [p for p in W.resample(run, 46) if ok(p)]
    T.stem(w, run, lambda t: 96 - 34 * t, 11, 46, second, thick=14, furrow=0.10)
    for q in range(5):                                          # four leaves, like a hat on a boiler
        a = math.tau * q / 5 + 0.5
        o = P(math.cos(a), 0, math.sin(a) * 0.8)
        w.part = "great stems"
        stem = [P(0, 720, -40) + o * 90 + (o * 0.55 + U * 0.8) * 190 * t for t in np.linspace(0, 1, 6)]
        stem = [p for p in stem if ok(p)]
        if len(stem) > 2:
            T.stem(w, stem, lambda t: 36 - 10 * t, 7, 38, subject, thick=11)
        w.part = "great leaves"
        for z in (-1, 1):
            h = W.unit(o * 0.75 + np.cross(U, o) * 0.75 * z + U * 0.22)
            c = P(0, 820, -40) + o * 170
            us, vs = np.linspace(-1, 1, 6), np.linspace(0, 1, 9)
            sd = W.unit(np.cross(h, U)); nn = np.cross(sd, h)
            g = lambda u, v: c + h * (30 + 330 * v) + sd * u * 118 * math.sin(math.pi * (0.10 + 0.86 * v)) ** 0.8 + nn * (30 * abs(u) - 110 * v * v)
            T.sheet(w, g, us, vs, leaf_, thick=11, skip=lambda i, j: not ok(g(mid(us, i), mid(vs, j))))
    w.part = "roots"
    for q in range(9):
        a = math.tau * q / 9
        run = [P((640 + 60 * math.sin(3 * t)) * math.cos(a + 0.3 * t), 470 - 260 * t + 300 * (1 - t), -330 + 0.5 * 640 * math.sin(a + 0.3 * t)) for t in np.linspace(0, 1, 12)]
        run = [p for p in W.resample(run, 40) if ok(p) and np.linalg.norm(p) > 800]
        if len(run) > 2:
            w.rod(run, 22, 20, 38, leaf_)
    for i in range(16):                                         # and a line of them on the way back with the shopping
        s = -640 + 86 * i; g_ = 330 + 130 * math.sin(0.6 * i)
        p = P(s, land(s, g_) + 58, g_)
        if ok(p) and clear(p, 230):
            ant(p, W.unit(P(1, 0, 0.55 * math.cos(0.6 * i))), U, 104)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "ants", "great cut", "great bough")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 60, 1108).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(870, 200, 660).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-380, -430, 950).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Picnic", "membrane": "Geckos", "cytoplasm": ("Antsforsupper", "layers"), "sky": "Dandelions"}
FLORA = [
    {"species": "AirPlant", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Charge"), ("Ant", "Mass"), ("Ant", "Space"), ("Wisp", "Time"), ("Gecko", "Charge"), ("Butterfly", "Space"))]
HIVES = []
