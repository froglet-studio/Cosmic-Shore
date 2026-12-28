"""Two dragonflies joined in the wheel: he holds her by the neck, she has bent her body round to meet him, and between them they have
drawn a heart. The core hangs in the middle of it.

Their eight wings stand out all round, each a net of clear cells you can fly through where a pane is missing.
"""
import math

import numpy as np

import detail
import bodies as B
import detail as D
import room
import setting
import world as W

KEY = "wheel"
SEED = 113
NAME = "The Wheel"
DESCRIPTION = "Two giant dragonflies have joined into a heart round the core. Fly the loop of their long bodies, then cut through the missing panes of eight glass wings."
PARTS = {"nucleus": "Nohurrying", "membrane": "Kingofthepond", "cytoplasm": ("Downhillfast", "even"), "sky": "Firebreathers"}
ORIGIN = {
    "maker": "two living dragonflies that met over the brightest water they ever saw",
    "today": "creatures multiply on their own when they have eaten enough",
    "needs": "courtship: two of a kind that find each other, fly joined for a while, and leave the next brood where they were",
}
N = W.unit(np.array([0.48, 0.12, 0.87]))                 # the heart faces this way
Y = W.unit(np.array([0.0, 1.0, 0.0]) - N * N[1])
X = np.cross(Y, N)
HE, SHE, GLASS = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]
P2 = lambda x, y, z=0.0: X * x + Y * y + N * z


def smooth(P, n=160):
    return W.resample(B.bezier(P, 400), 1.0 * np.linalg.norm(np.diff(B.bezier(P, 400), axis=0), axis=1).sum() / n)


def path_of(C):
    m = len(C) - 1
    return lambda s: C[min(m, max(0, int(s * m)))] + (C[min(m, max(0, int(s * m)) + 1)] - C[min(m, max(0, int(s * m)))]) * ((s * m) % 1 if 0 <= s < 1 else 0)


def tail(w, C, size, team, name):
    """The long body: ten segments, each swelling to its end, ringed in blue."""
    body = B.Body(path_of(C), lambda s: size * (1.12 - 0.42 * s) * (0.86 + 0.20 * ((s * 10) % 1)), back=N)
    w.part = name
    rows = 44
    body.lay(w, rows, 34, lambda s, f, i, k: W.BLUE if i % 5 == 4 else (GLASS if i % 5 == 0 and abs(f) < 1.0 else team), thick=8, stagger=0.5)
    return body


def fore(w, c, ahead, up, team, G=1.0):
    """Thorax and head: a barrel of slanted plates, and a head that is nearly all eye. up: the way its back looks."""
    ahead = W.unit(ahead)
    up = W.unit(up - ahead * (up @ ahead))
    b = np.cross(ahead, up)
    at = lambda f, s, h: c + (ahead * f + b * s + up * h) * G
    w.part = "thorax"
    body = B.Body(lambda s: at(-85 + 170 * s, 0, 10 * math.sin(math.pi * s)), [(0, 34 * G), (0.35, 62 * G), (0.75, 60 * G), (1, 30 * G)], [(0, 36 * G), (0.35, 74 * G), (0.75, 70 * G), (1, 32 * G)], back=up)
    body.lay(w, 8, 34, lambda s, f, i, k: W.BLUE if (i + int(abs(f) * 2.2)) % 4 == 3 else team, thick=9, stagger=0.5)
    w.part = "head"
    for m in (-1, 1):
        e = at(134, 36 * m, 12)
        for g in W.fibonacci(64):
            if g @ (b * m) < -0.55:
                continue
            w.plate(e + g * 50 * G, g, W.tangent_pair(g)[0], (17 * G, 7, 17 * G), GLASS if g @ up > -0.35 else W.BLUE)
    for i in range(3):
        w.plate(at(150 + 14 * i, 0, -34 - 13 * i), ahead - up * 0.8, b, (22 * G, 8, (52 - 12 * i) * G), team)
    w.part = "leg"
    for m in (-1, 1):
        for q in range(3):
            r = at(52 - 34 * q, 34 * m, -58)
            w.rod(B.bezier([r, r + (b * m * 80 - up * 30 + ahead * (50 - 40 * q)) * G, r + (b * m * 62 - up * 130 + ahead * (76 - 60 * q)) * G], 9), 11, 10, 23, team if q % 2 else W.BLUE, normal=ahead)
    return at


def wing(w, root, out, back, long, chord, team, seed):
    """One wing: a strong front edge, a joint half way, a dark mark near the tip, and a net of cells behind them."""
    out = W.unit(out)
    back = W.unit(back - out * (back @ out))
    n = np.cross(out, back)
    rng = np.random.default_rng(seed)
    w.part = "wing"
    cols = int(long / 40)
    for i in range(cols):
        t = (i + 0.7) / cols
        width = chord * (0.30 + 0.98 * math.sin(math.pi * min(1, 0.12 + 0.80 * t)) ** 0.9) * (1 if t < 0.88 else 1 - (t - 0.88) * 4.5)
        front = -26 * math.sin(math.pi * t)
        base = root + out * (30 + long * t) + n * 34 * math.sin(2.4 * t)
        w.plate(base + back * front, n, out, (22, 17, long / cols * 0.90), W.BLUE if t < 0.12 or 0.47 < t < 0.53 else team)
        w.plate(base + back * (front + 19), n + back * 0.5, out, (9, 7, long / cols * 0.84), team)
        if 0.80 < t < 0.90:
            w.plate(base + back * (front + 34), n, out, (17, 9, long / cols * 0.88), W.BLUE)
        rows = max(1, int(width / 37))
        for j in range(rows):
            if rng.random() < 0.13 and 0 < i < cols - 1:
                continue
            y = front + 40 + (j + 0.5) * (width - 40) / rows
            slant = 0.25 + 0.5 * j / rows
            c = base + back * y + n * (7 if (i + j) % 2 else -7)
            w.plate(c, n + back * (0.16 if (i + j) % 2 else -0.16), out + back * slant, ((width - 40) / rows * 0.84, 6, long / cols * 0.84), GLASS if (i * 2 + j) % 7 else team)
    return n


def pair(w):
    # his body: from the top of the heart, over the left shoulder and down to her neck at the point
    his = smooth([P2(70, 640), P2(-180, 1010), P2(-760, 900), P2(-900, 330), P2(-560, -260), P2(-120, -830)])
    hers = smooth([P2(200, -800), P2(700, -420), P2(1000, 200), P2(860, 830), P2(330, 1050), P2(150, 640)])
    tail(w, his[18:], 66, HE, "his body")
    tail(w, hers[14:], 66, SHE, "her body")
    ahead = W.unit(his[4] - his[20])
    fore(w, his[2] + ahead * 10 + P2(40, 60), P2(0.80, 0.32, 0.25), P2(-0.25, 1, 0.1), HE, 1.45)
    fore(w, P2(60, -860), P2(-0.35, -0.55, 0.45), P2(0.9, -0.5, 0.1), SHE, 1.45)
    # the wings
    a = his[2] + P2(20, 105)
    for m in (-1, 1):
        for q, (lean, chord) in enumerate(((0.42, 160), (-0.28, 205))):
            wing(w, a + P2(-46 * q, 6, 48 * m), P2(lean, 0.30 - 0.26 * q, m), P2(-1, 0.1, 0), 640 - 45 * q, chord, HE, 7 + q + 3 * m)
    a = P2(150, -880)
    for m in (-1, 1):
        for q, (lean, chord) in enumerate(((-0.30, 160), (0.42, 205))):
            wing(w, a + P2(44 * q, 26 * q, 48 * m), P2(lean + 0.1, -0.14 + 0.32 * q, m), P2(0.75, 0.65, 0), 610 - 45 * q, chord, SHE, 17 + q + 3 * m)
    for q in (30, 70, 110):
        w.sow(his[q] * 1.0 + N * 66, N, W.LEDGE)
        w.sow(hers[q] * 1.0 - N * 66, -N, W.LEDGE)


def water(w):
    """The pool below them is the core: rings from every touch of her tail, spreading and crossing."""
    drops = [W.unit(P2(*q)) for q in ((0, 1, 0.3), (0.8, 0.3, 0.6), (-0.7, -0.2, 0.7), (0.2, -0.9, 0.5), (0.4, 0.1, -0.9), (-0.8, 0.6, -0.3), (-0.3, -0.6, -0.8), (0.9, -0.4, -0.4))]
    w.part = "ripple"
    for k, d in enumerate(drops):
        u, v = W.tangent_pair(d)
        for q in range(1, 6):
            a = 0.115 * q
            n = max(6, int(math.tau * math.sin(a) * 440 / 34))
            for i in range(n):
                f = (i + 0.5 * (q % 2)) * math.tau / n
                o = u * math.cos(f) + v * math.sin(f)
                p = d * math.cos(a) + o * math.sin(a)
                if any(math.acos(float(np.clip(p @ e, -1, 1))) < a - 0.02 for j, e in enumerate(drops) if j != k):
                    continue
                w.plate(p * 440, p + o * 0.45, np.cross(d, o), (19 - 2 * q, 7, math.tau * math.sin(a) * 440 / n * 0.86), W.BLUE if q == 3 else W.TEAMS[(k + q // 2) % 3])
    for k, d in enumerate(D.scatter(np.random.default_rng(5), 44, 0.37)):
        w.sow(d * 424, d, (W.BED, W.CLIMB)[k % 2])


def reeds(w):
    """A few short reeds, so that the loop of the heart stays open."""
    rng = np.random.default_rng(SEED)
    rm = D.Room(w)
    done = []
    for _ in range(6000):
        d = W.unit(rng.normal(size=3))
        if any(d @ e > math.cos(0.42) for e in done):
            continue
        top = rng.uniform(620, 860)
        g = W.unit(np.cross(d, Y) + 1e-6)
        P = [W.unit(d + g * 0.22 * t * t) * (440 + (top - 440) * t) for t in np.linspace(0, 1, 14)]
        if not all(rm.free(p, 60, 14) for p in P[1:]):
            continue
        k = len(done)
        t = W.TEAMS[k % 3]
        w.part = "reed"
        w.rod(P, 17, 9, 39, lambda i, n: W.BLUE if i % 5 == 4 else t, normal=g, taper=lambda s: 1.25 - 0.75 * s)
        w.part = "blade"
        for i, m in ((4, 1), (7, -1), (10, 1)):
            z = W.unit(P[i] - P[i - 1])
            o = W.unit(np.cross(z, g) * m + z * 1.1)
            w.rod(B.bezier([P[i], P[i] + o * 60, P[i] + o * 110 + np.cross(z, g) * m * 40], 6), 17, 5, 27, t, normal=np.cross(o, g), taper=lambda s: 1.2 - 0.9 * s)
        done.append(d)
        rm.see()
        if len(done) >= 16:
            break


def hearts(w):
    """The rest of the brood, small and far off, every pair a heart of its own with two pairs of wings."""
    rng = np.random.default_rng(SEED + 3)
    rm = D.Room(w)
    w.part = "small heart"
    n = 0
    for d in D.scatter(rng, 90, 0.30):
        G = rng.uniform(0.75, 1.25)
        p = d * rng.uniform(640, 1080)
        if not rm.free(p, 92 * G, 30):
            continue
        z = W.unit(rng.normal(size=3))
        x, y = W.tangent_pair(z)
        q = [(16 * math.sin(t) ** 3, 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) for t in np.linspace(0.25, math.tau - 0.25, 23)]
        P = [p + (x * a + y * b) * 3.7 * G for a, b in q]
        he, she = W.TEAMS[n % 3], W.TEAMS[(n + 1) % 3]
        for half, t in ((P[:12], he), (P[11:], she)):
            w.rod(half, 12 * G, 11 * G, 21, lambda i, m, t=t: W.BLUE if i % 4 == 3 else t, normal=z)
        for c, t, up in ((p + y * 24 * G, he, 1), (p - y * 64 * G, she, -1)):
            for m in (-1, 1):
                for k in (0, 1):
                    g = W.unit(z * m + y * up * (0.55 - 0.7 * k) + x * 0.25 * up)
                    w.plate(c + g * 36 * G, W.unit(np.cross(g, x)), g, (15 * G, 4, 50 * G), W.TEAMS[(n + 2) % 3])
        rm.see()
        n += 1
        if n >= 32:
            break


def around(w):
    """The rest of the pond, tipped up on every side of them: pads, with a bud here and there."""
    e = setting.Empty(w, N, 460)
    for k, p in enumerate(e.places(24, 120, 300)):
        setting.lilypad(w, p, W.unit(W.unit(p) + 0.5 * W.unit(np.array([math.sin(1.9 * k), math.cos(2.7 * k), math.sin(0.8 * k + 1)]))), 96 + 40 * ((k * 0.618) % 1), W.TEAMS[k % 2], W.BLUE, W.TEAMS[2] if k % 3 == 0 else None, 1.7 * k)


def build(w):
    pair(w)
    water(w)
    reeds(w)
    hearts(w)
    detail.paint(w, ripple=W.BLUE, reed=W.BLUE, blade=W.TEAMS[0], wing=W.TEAMS[2], **{"small heart": W.TEAMS[2], "his body": W.TEAMS[0], "her body": W.TEAMS[1]})
    B.first(w, "blade")
    B.plots(w, W.BASKET, 9, air=(600, 820))
    B.plots(w, W.WATER, 9, air=(700, 1080))
    B.plots(w, W.LEDGE, 6, parts=("reed",))
    around(w)
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (N * 1240 + X * 60).tolist(), "target": [0, 0, 0], "fov": 96},
    "side": {"pos": (W.unit(N * 0.55 + X * 0.9 + Y * 0.3) * 1240).tolist(), "target": (Y * 200).tolist(), "fov": 88},
    "his face": {"pos": P2(520, 760, 480).tolist(), "target": P2(60, 780, 0).tolist(), "fov": 80},
    "loop": {"pos": P2(-620, 60, 330).tolist(), "target": P2(-560, 820, -60).tolist(), "fov": 92},
}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "Horsetail", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.5},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Dragonfly", "Space"), ("Dragonfly", "Charge"), ("Tadpole", "Mass"), ("WaterStrider", "Time"), ("Koi", "Time"))]
HIVES = []
