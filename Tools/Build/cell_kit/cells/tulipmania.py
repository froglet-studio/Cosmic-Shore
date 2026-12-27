"""One streaked tulip, a tall cup feathered in two colours with a petal just fallen, and the core standing in it where the money was.

It had a cold. That is why it was so beautiful. That is why it cost so much.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "tulipmania"
SEED = 2837
NAME = "One House on the Canal"
DESCRIPTION = "That was the price. One house, on the good canal, with the furniture, for one bulb that was still in the ground. A brewer paid it. He had not seen the flower. Nobody had seen the flower, that was half the excitement. It was going to be white with a red flame up every petal, and no two alike, and the reason was that it was ill. By Tuesday you could not have got an onion for it. But he had paid, so he planted it, and he sat down on the step beside it in the spring, and he has never once been sorry. Fly in where the petal has dropped, up the red flames, round the core, and out over the rim."
ORIGIN = {
    "maker": "a flat wet country, a brewer, and a bulb with a cold",
    "today": "a flora that is ill withers",
    "needs": "a flora sickness that breaks one plain colour into flames, different on every plant, and makes them weaker and wanted",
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


def cup(w, c, k, up, x, y, red, white, green, lost=0, seed=0, big=True):
    ok = (lambda p: 442 < np.linalg.norm(p) < 1112) if big else (lambda p: 560 < np.linalg.norm(p) < 1112)
    part = w.part
    for q in range(6):
        if big and q == lost:
            continue
        a = math.tau * q / 6
        o = x * math.cos(a) + y * math.sin(a)
        s = np.cross(up, o)
        inner = q % 2
        R = 585 if inner else 655
        def f(v, t, o=o, s=s, R=R, q=q, inner=inner):           # an egg with its top off, and each lip leaning a little
            b = math.pi - 0.16 - 2.18 * t
            wd = 0.64 * math.sin(math.pi * (0.20 + 0.62 * t)) ** 0.55 * (1 if t < 0.80 else math.cos((t - 0.80) / 0.20 * 1.25) ** 0.6)
            g = wd * v
            r = R * (1 + 0.04 * v * v)
            lift = 1.0 + 0.55 * max(0, t - 0.45) ** 1.3 * 1.6
            out = 1 + 0.42 * max(0, t - 0.72) * (1.6 if not inner else 1.0)
            return c + (up * math.cos(b) * r * lift + (o * math.cos(g) + s * math.sin(g)) * math.sin(b) * r * out) * k
        nv, nt = (21, 23) if big else (4, 7)
        def paint(i, j, q=q):                                   # no two alike
            v = -1 + 2 * (i + 0.5) / (nv - 1); t = (j + 0.5) / (nt - 1)
            if abs(v) < 0.12:                                   # one flame up the middle
                return red if t > 0.10 else white
            h = (0.618 * (i * 7 + q * 5)) % 1                   # and a feather to every other vane, each as far down as it likes
            low = (0.24 + 0.34 * h) if i % 2 else (0.80 + 0.16 * h)
            return red if t > low else white
        w.part = part + " petals"
        T.sheet(w, f, np.linspace(-1, 1, nv), np.linspace(0, 1, nt), paint if big else (red if q % 2 else white), thick=12 if big else 11,
                skip=lambda i, j, f=f: not ok(f(-1 + 2 * (i + 0.5) / (nv - 1), (j + 0.5) / (nt - 1))) or not clear(f(0, (j + 0.5) / (nt - 1)), 170))
        if big:                                                 # and six dark ones, standing to attention
            w.part = part + " guards"
            a2 = a + math.pi / 6
            o2 = x * math.cos(a2) + y * math.sin(a2)
            b0 = c - up * 300 + o2 * 425
            w.rod([b0, b0 + up * 90 + o2 * 50, b0 + up * 190 + o2 * 90], 18, 17, 94, green)
            T.turned(w, b0 + up * 196 + o2 * 92, up, lambda t: (26 * math.sin(math.pi * (0.12 + 0.8 * t)), 170 * t), 6, 5, green, thick=11)
    w.part = part


def build(w):
    leaf_, white, red = W.TEAMS
    up = W.unit(U * 0.97 + G * 0.20 - S * 0.12)
    x = W.unit(G - up * (G @ up)); y = np.cross(x, up)
    w.part = "great"
    cup(w, U * 0, 1.0, up, x, y, red, white, leaf_)
    w.part = "stalk"
    line = list(W.resample([-up * 665, -up * 800, P(20, land(20, -40), -40)], 32))
    T.stem(w, [p for p in line if np.linalg.norm(p) < 1000], lambda t: 60 + 10 * t, 8, 31, leaf_, thick=13)
    w.part = "straps"                                           # two long leaves, too big for it, like a borrowed coat
    for z, (s0, g0) in ((-1, (-90, -60)), (1, (110, -90))):
        b = P(s0, land(s0, g0), g0)
        def lf(v, t, z=z, b=b):
            sp = S * z * (150 + 640 * math.sin(math.pi / 2 * min(1, 1.15 * t)))
            m = b + sp + U * (60 + 820 * t - 330 * t ** 3) + G * (-40 - 150 * t)
            wd = 150 * math.sin(math.pi * (0.16 + 0.80 * t)) ** 0.7
            return m + G * wd * v + S * z * (50 * v * v + 14 * math.sin(12 * t) * v)
        T.sheet(w, lf, np.linspace(-1, 1, 7), np.linspace(0, 1, 19), leaf_, thick=12,
                skip=lambda i, j, lf=lf: not 470 < np.linalg.norm(lf(-1 + 2 * (i + 0.5) / 6, (j + 0.5) / 18)) < 1108 or not clear(lf(0, (j + 0.5) / 18), 180))
    w.part = "fallen"
    c = P(60, land(60, 620) + 60, 620)
    if clear(c + U * 60, 270):
        pf = lambda v, t: c + S * (v * 120 * math.sin(math.pi * (0.16 + 0.74 * t)) ** 0.6) + G * 330 * (0.5 - t) + U * (74 * v * v + 74 * (2 * t - 1) ** 2)
        T.sheet(w, pf, np.linspace(-1, 1, 8), np.linspace(0, 1, 11), lambda i, j: red if abs(-1 + 2 * (i + 0.5) / 7) < 0.4 + 0.2 * math.sin(5 * j) else white, thick=12)
    w.part = "bed"                                              # in rows, because it is that sort of country
    for r in range(4):
        for q in range(7):
            s = -780 + 260 * q + 60 * (r % 2)
            g = (460, 180, -330, -600)[r]
            if math.hypot(s, g) > 860 or math.hypot(s, g) < 330:
                continue
            b = P(s, land(s, g), g)
            h = 230 + 90 * ((0.618 * (7 * r + q)) % 1) + (90 if g < 0 else 0)
            c = b + U * h
            if not clear(c, 300) or np.linalg.norm(c) < 640:
                continue
            u2 = W.unit(U + 0.14 * S * math.sin(q + r))
            x2 = T.round_about(u2, q)
            w.rod([b, b + U * h * 0.5, c - u2 * 74], 14, 14, h * 0.40, leaf_)
            cup(w, c, 0.105, u2, x2, np.cross(x2, u2), red, white, leaf_, big=False)
            for z in (-1, 1):
                T.leaf(w, b + U * 16 + S * z * 14, W.unit(U + 0.5 * S * z), W.unit(S * z), 130, 34, leaf_, fold=0.1, thick=11)
    w.part = "bulbs"                                            # by Tuesday
    for q in range(12):
        c = P(-560 + 34 * (q % 4), land(-560, 560) + 30 + 44 * (q // 4), 560 + 40 * ((q * 0.618) % 1))
        if clear(c, 250):
            T.turned(w, c - U * 22, U, lambda t: (26 * math.sin(math.pi * (0.16 + 0.78 * t)) ** 0.8 * (1 - 0.35 * t), 60 * t), 6, 4, white, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, leaf_, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 960 or p @ G > 200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(90, 260, 1110).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "side": {"pos": P(1060, 260, 400).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "above": {"pos": P(-330, 1010, 360).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "low": {"pos": P(-440, -300, 1000).tolist(), "target": P(0, 90, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Flowerpot", "membrane": "Swans", "cytoplasm": ("Bulbfield", "layers"), "sky": "Beacon"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Ant", "Mass"), ("Butterfly", "Space"), ("Ant", "Time"))]
HIVES = []
