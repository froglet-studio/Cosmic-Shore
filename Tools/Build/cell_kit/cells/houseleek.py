"""One houseleek the size of a chapel sitting on the ridge of a cottage roof, with its family all down the tiles, and the core in the middle of the rosette.

The cottage has never been struck.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "houseleek"
SEED = 3407
NAME = "It Has Never Been Struck"
DESCRIPTION = "There is a cabbage on the roof. It is not a cabbage. It is a houseleek, and it is not a leek either. Somebody put it up there in about 1840, on purpose, with some mud. And the reason is that it stops lightning. That was the law, once. An emperor said it, everybody has got to have one, on the roof, and that is a great deal cheaper than a wire. And you may smile. But it is still there. It has had no soil, and no water to speak of, and nobody has been up since the chimney was done. It has got forty children. And in all that time, and I have asked, not once. Not once. So either it is a very wise plant, or it is a very ordinary cottage. Fly down between the leaves, round the light, off the ridge, and along the tiles as far as the chimney. If there is a rumble, stay close to it."
ORIGIN = {
    "maker": "an old cottage, a handful of mud, and the Emperor Charlemagne",
    "today": "a flora stands in the ground",
    "needs": "a flora that can stand on a roof, and thinks the weather is its business",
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
    roof = lambda s: -590 - 0.72 * abs(s) - 0.00006 * s * s
    w.part = "tiles"                                            # laid like scales, each course over the next one down
    for z in (-1, 1):
        dn = W.unit(S * z - U * 0.72); nn = W.unit(np.cross(G, dn)); nn = nn if nn @ U > 0 else -nn
        for c in range(9):
            s = z * (54 + 92 * c)
            for k in range(-9, 10):
                g_ = 112 * k + (56 if c % 2 else 0)
                p = P(s, roof(s) + 10 * (c % 2), g_)
                if not 470 < np.linalg.norm(p) < 1120 or not clear(p, 200):
                    continue
                w.plate(p, W.unit(nn + dn * 0.10), dn, (104, 16, 88), leaf_ if (3 * c + 5 * k) % 11 else second)
                if (k + 9 + c) % 9 == 0:
                    w.sow(p + nn * 16, nn, W.BED)
    w.part = "ridge"
    for k in range(-9, 10):
        p = P(0, -540, 118 * k)
        if 470 < np.linalg.norm(p) < 1120 and clear(p, 200):
            for z in (-1, 1):
                w.plate(p + S * z * 30, W.unit(U + S * z * 0.7), G, (52, 20, 106), second)
    w.part = "great leaves"                                     # row on row, all of them fat, with a dark tip each
    rows = ((74, 8, 330, 110, 0.0), (52, 11, 430, 150, 0.3), (30, 13, 520, 176, 0.1), (8, 14, 560, 190, 0.35), (-14, 13, 540, 186, 0.05))
    for r_, (el, n, L, wd, off) in enumerate(rows):
        for q in range(n):
            a = math.pi / 2 + math.tau * (q + 0.5) / n + off * (r_ % 2)
            d_ = abs((a - math.pi / 2 + math.pi) % math.tau - math.pi)
            if d_ < (0.52 if r_ in (1, 2) else 0.30 if r_ == 3 else 0):
                continue                                        # the way in
            o = P(math.cos(a), 0, math.sin(a)); e = math.radians(el)
            d = o * math.cos(e) + U * math.sin(e); n_ = U * math.cos(e) - o * math.sin(e); sd = np.cross(d, n_)
            us, vs = np.linspace(-1, 1, 6), np.linspace(0, 1, 11)
            shape = lambda v: wd * (0.62 + 0.55 * v) * (1 - v ** 5) ** 0.7 if v < 0.72 else wd * 1.016 * max(0.0, (1 - v) / 0.28) ** 0.62
            for m in (1, -1):                                   # fat, so it has a top and an underneath
                f = lambda u, v: d * (478 + L * v) + sd * u * shape(v) + n_ * (90 * v * v + m * (34 * (1 - u * u) * (1 - 0.6 * v) + 12))
                w.part = "great leaves" if m > 0 else "great undersides"
                if m < 0 and r_ not in (1, 2, 3):
                    continue
                T.sheet(w, f, us, vs, lambda i, j: second if j > 7 else subject, thick=10, skip=lambda i, j: not ok(f(mid(us, i), mid(vs, j))))
    def rosette(c, up, R_, k):
        for r_, (el, n, L) in enumerate(((66, 5, 0.62), (36, 8, 0.86), (10, 10, 1.0))):
            for q in range(n):
                h = T.round_about(up, math.tau * q / n + 0.4 * r_ + k); e = math.radians(el)
                d = h * math.cos(e) + up * math.sin(e)
                p = c + up * R_ * 0.22 + d * R_ * (0.26 + 0.36 * L)
                if ok(p):
                    w.plate(p, up * math.cos(e) - h * math.sin(e), d, (R_ * 0.40, R_ * 0.13, R_ * 0.56 * L), subject)
                t = p + d * R_ * 0.40 * L
                if ok(t) and R_ > 90:
                    w.plate(t, up * math.cos(e) - h * math.sin(e), d, (R_ * 0.20, R_ * 0.11, R_ * 0.17), second)
    w.part = "family"                                           # forty, at the last count
    for k in range(44):
        z = 1 if k % 2 else -1
        s = z * (150 + 640 * ((k * 0.7549) % 1)); g_ = -860 + 1720 * ((k * 0.5698) % 1)
        up = W.unit(U + S * z * 0.72)
        c = P(s, roof(s) + 20, g_) + up * 14
        if 540 < np.linalg.norm(c) < 1040 and clear(c, 300):
            rosette(c, up, 84 + 66 * ((k * 0.37) % 1), k)
    w.part = "stolons"                                          # she keeps hold of them
    for q in range(12):
        a = math.tau * (q + 0.5) / 12
        o = P(math.cos(a), 0, math.sin(a))
        pts = []
        for t in np.linspace(0, 1, 16):
            s, g_ = (440 + 420 * t) * math.cos(a), (440 + 420 * t) * math.sin(a + 0.4 * t)
            pts.append(P(s, max(roof(s) + 60 + 110 * math.sin(math.pi * t), -1000), g_))
        run = [p for p in W.resample(pts, 38) if ok(p) and clear(p, 240)]
        if len(run) > 3:
            w.rod(run, 24, 22, 36, second)
    w.part = "chimney"                                          # they did it in 1911
    for q in range(11):
        for i in range(10):
            b = math.tau * (i + 0.5 * (q % 2)) / 10
            o = S * math.cos(b) + G * math.sin(b)
            p = P(0, -470 + 74 * q, -930) + o * (124 if q not in (8, 9) else 146)
            if np.linalg.norm(p) < 1130:
                w.plate(p, o, np.cross(U, o), (64, 30, 72), leaf_ if (i + q) % 4 else second)
    first(w, "great leaves", "ridge")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 190, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(800, -60, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-430, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-560, -330, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itwentineasilyenough", "membrane": "Snails", "cytoplasm": ("Ash", "streams"), "sky": "Walkinghouses"}
FLORA = [
    {"species": "Saxifrage", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Charge"), ("Bee", "Mass"), ("Ladybird", "Time"), ("Starling", "Space"), ("Wisp", "Mass"), ("Mouse", "Time"))]
HIVES = []
