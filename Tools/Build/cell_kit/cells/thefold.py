"""One chain, folded. It is drawn the way chemists draw it: where it coils it is a broad ribbon wound in a spring, where it runs straight it is a
flat arrow, and in between it is a plain cord. Eight arrows stand side by side as a barrel over one pole. Then ten coils lean this way and
that round the middle, and at the far pole six arrows lie together in a twisted sheet. The whole fold exists to hold the core.
"""
import math

import numpy as np

import bodies as B
import detail as D
import ground as G
import world as W

KEY = "thefold"
SEED = 1951
NAME = "The Fold"
DESCRIPTION = "One endless ribbon, folded round the core to hold it. Dive down the barrel of arrows, come up inside a coil and spiral through it, then follow the cord to the next, all the way to the twisted sheet at the far side."
PARTS = {"nucleus": "Accordion", "membrane": "Galleon", "cytoplasm": ("Helix", "streams"), "sky": "Parting"}
ORIGIN = {
    "maker": "a living cell somewhere, which made this chain and let it fold itself; the core is what it was made to hold",
    "today": "the world lays it folded",
    "needs": "a thing that folds itself: a loose chain that finds its shape when a pilot leaves it alone, and springs open when it is cut",
}
COIL, ARROW, CORD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]       # coils; arrows; the cord between, and the rings laid on the core
POLE = W.unit([0.38, 0.80, -0.46])
_U, _V = W.tangent_pair(POLE)
HELICES, HR = 10, 98.0
round_ = lambda a: _U * math.cos(a) + _V * math.sin(a)


def arrow(w, line, face, wide=66, barb=1.65):
    """A flat strand along `line` that ends in an arrow head. `face(i)` is the way its flat side looks at point i."""
    p = W.resample(np.asarray(line, float), 25)
    n = len(p) - 1
    w.part = "arrow"
    for i in range(n):
        t = (n - 1 - i) / 6.0
        width = wide if t > 1 else wide * barb * max(0.10, t + 0.08)
        go, c = W.unit(p[i + 1] - p[i]), (p[i] + p[i + 1]) / 2
        f = face(i / max(1, n - 1))
        side = W.unit(np.cross(go, f))
        rim = 7.0
        inner = max(6.0, width - 2 * rim)
        for q in (-0.25, 0.25):
            w.plate(c + side * q * inner, np.cross(side, go), go, (inner / 2 - 1.5, 9, 22), ARROW)
        for s in (-1, 1):
            w.plate(c + side * s * (width / 2 - rim / 2), np.cross(side, go), go, (rim - 1, 12, 22), W.BLUE)
    return p[0], p[-1]


def coil(w, a, b):
    """A ribbon wound in a spring from a to b, its flat side to the axis. Returns where it starts and ends."""
    z = W.unit(b - a)
    long = float(np.linalg.norm(b - a))
    x = W.unit(np.cross(z, a))
    y = np.cross(z, x)
    turns = long / 124
    n = int(turns * 23)
    out = []
    w.part = "coil"
    for i in range(n):
        th = turns * math.tau * i / n
        o, e = x * math.cos(th) + y * math.sin(th), -x * math.sin(th) + y * math.cos(th)
        c = a + z * long * i / n + o * HR
        go = W.unit(e * HR * math.tau * turns + z * long)
        up = W.unit(np.cross(o, go))
        w.part = "coil"
        grow = min(1.0, 0.35 + i / 9, 0.35 + (n - 1 - i) / 9)
        for q in (-13, 13):
            w.plate(c + up * q * grow, o, go, (24 * grow, 5, 23), COIL)
        for s in (-1, 1):
            w.plate(c + up * s * 30 * grow, o, go, (6, 10, 23), W.BLUE)
        if i % 7 == 3:
            side_chain(w, c + o * 12, o, i // 7)
        out.append(c)
    return out[0], out[-1]


def side_chain(w, p, out, k):
    """What sticks out of the chain: a jointed stalk that ends in a flat ring, a fork or a knob."""
    w.part = "side chain"
    x, y = W.tangent_pair(out)
    lean = W.unit(out + x * 0.45 * math.sin(2.1 * k) + y * 0.45 * math.cos(1.7 * k))
    q = p + out * 24
    w.rod([p, q], 6, 6, 20, W.BLUE)
    r = q + lean * 24
    w.rod([q + lean * 3, r], 6, 6, 20, W.BLUE)
    if k % 3 == 0:
        ring(w, r + lean * 18, np.cross(lean, y), 15, CORD, "side chain")
    elif k % 3 == 1:
        for s in (-1, 1):
            f = W.unit(lean + y * 0.8 * s)
            w.plate(r + f * 13, x, f, (8, 8, 18), CORD)
    else:
        for d in W.fibonacci(6):
            w.plate(r + lean * 8 + d * 8, d, W.tangent_pair(d)[0], (9, 5, 9), CORD)


def ring(w, c, n, r, dom, part):
    """Six short bars in a flat hexagon."""
    w.part = part
    x, y = W.tangent_pair(W.unit(n))
    for k in range(6):
        a = (k + 0.5) * math.tau / 6
        o, e = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        w.plate(c + o * r * 0.87, n, e, (r * 0.36, r * 0.36, r * 0.84), dom)


def cord(w, *points):
    path = G.smooth(np.array(points, float), 30)
    w.part = "cord"
    w.rod(path, 21, 21, 25, lambda i, n: W.BLUE if i % 4 == 3 else CORD, normal=lambda p: p)


def barrel(w):
    """Eight arrows round a way down to the core, every second one pointing back out, all of them leaning."""
    ends = []
    for k in range(8):
        def at(t, k=k):
            b = k * math.tau / 8 + 0.62 * (t - 0.5)
            r = 172 - 26 * math.sin(math.pi * t)
            return POLE * (545 + 520 * t) + round_(b) * r
        ts = np.linspace(0, 1, 40)[:: 1 if k % 2 == 0 else -1]
        line = [at(t) for t in ts]
        face = lambda s, k=k: round_(k * math.tau / 8 + 0.62 * ((s if k % 2 == 0 else 1 - s) - 0.5))
        ends.append(arrow(w, line, face, wide=80, barb=1.42))
        for i in range(6, 36, 6):                                 # what holds each to the next: short bars across the gap
            p, q = at(i / 39), at(i / 39, k + 1)
            m, g = (p + q) / 2, W.unit(q - p)
            w.part = "bond"
            w.plate(m + W.unit(m - POLE * float(m @ POLE)) * 13, m - POLE * float(m @ POLE), g, (6, 5, 34), W.BLUE)
    for k in range(7):                                            # tight turns from one to the next, outside at one end and inside at the other
        a, b = ends[k][1], ends[k + 1][0]
        out = W.unit((a + b) / 2 - POLE * float((a + b) / 2 @ POLE))
        far = POLE * (58 if k % 2 == 0 else -44)
        cord(w, a, a + far * 0.8 + out * 16, b + far * 0.8 + out * 16, b)
    return ends[-1][1]


def sheet(w):
    """Six arrows side by side over the far pole, each turned a little on from the last, so the sheet is a saddle."""
    ends = []
    for k in range(6):
        off = (k - 2.5) * 96
        twist = (k - 2.5) * 0.17
        go, side = round_(0.4 + twist), round_(0.4 + twist + math.pi / 2)
        line = []
        for t in np.linspace(-1, 1, 40)[:: 1 if k % 2 == 0 else -1]:
            d = -POLE * 830 + side * off + go * 350 * t
            line.append(W.unit(d) * (830 + 40 * t * (k - 2.5) / 2.5 + 26 * math.cos(2 * t)))
        ends.append(arrow(w, line, lambda s, L=line: W.unit(L[min(39, int(s * 39))]), wide=72))
    for k in range(5):
        a, b = ends[k][1], ends[k + 1][0]
        far = W.unit(ends[k][1] - ends[k][0]) * 74
        cord(w, a, a + far, b + far, b)
    return ends[0][0]


def coils(w, start):
    """Ten coils round the middle, leaning in turn to either side, and the cord from each to the next."""
    last = start
    for k in range(HELICES):
        a = k * math.tau / HELICES + 0.25
        m = round_(a) * (770 if k % 2 == 0 else 850) + POLE * 40 * math.sin(3 * k)
        along = W.unit(POLE * (-1 if k % 2 == 0 else 1) + np.cross(POLE, round_(a)) * 0.42)
        along = W.unit(along - W.unit(m) * float(along @ W.unit(m)))
        long = 285 - 26 * (k % 3)
        p, q = m - along * long, m + along * long
        s, e = coil(w, p, q)
        mid = W.unit(last + s) * max(np.linalg.norm(last), np.linalg.norm(s), 780) * 1.12
        mid *= min(1.0, 1120 / np.linalg.norm(mid))
        cord(w, last, last * 0.55 + mid * 0.45, mid, s * 0.55 + mid * 0.45, s)
        w.sow(m + W.unit(m) * (HR + 40), m, W.LEDGE)
        w.sow(m, W.unit(np.cross(along, m)), W.WATER)
        last = e
    return last


def bed(w):
    """The pocket that holds the core: flat rings laid edge to edge on it, and water caught between, each drop a bent three."""
    pts = W.fibonacci(150)
    for i, d in enumerate(pts):
        if d @ POLE > 0.93:
            continue
        ring(w, d * 440, d, 31, W.BLUE if i % 5 == 0 else (CORD, CORD, ARROW, COIL)[i % 4], "pocket")
        if i % 3 == 0:
            w.sow(d * 424, d, (W.BED, W.CLIMB, W.BASKET)[i // 3 % 3])
    rng = np.random.default_rng(SEED)
    room = D.Room(w)
    n = 0
    w.part = "water"
    for _ in range(6000):
        c = W.unit(rng.normal(size=3)) * rng.uniform(540, 1130)
        if not room.free(c, 44):
            continue
        x, y = W.tangent_pair(W.unit(rng.normal(size=3)))
        for d in W.fibonacci(8):
            w.plate(c + d * 11, d, W.tangent_pair(d)[0], (12, 5, 12), CORD)
        for s in (-1, 1):
            h = W.unit(y + x * s * 1.25)
            w.plate(c + h * 25, x, h, (9, 9, 12), W.BLUE)
        room.see()
        n += 1
        if n >= 95:
            break


def build(w):
    out = barrel(w)
    end = coils(w, out)
    start = sheet(w)
    mid = W.unit(end + start) * 1010
    cord(w, end, end * 0.5 + mid * 0.5, mid, start * 0.5 + mid * 0.5, start)
    bed(w)


_n = lambda v: [int(round(x)) for x in v]
SHOTS = {
    "whole": {"pos": _n(W.unit(round_(0.55) + POLE * 0.62) * 1160), "target": _n(-round_(0.55) * 60), "fov": 108},
    "barrel": {"pos": _n(POLE * 1168 + round_(1.0) * 60), "target": _n(POLE * 500), "fov": 88},
    "coil": {"pos": _n(round_(0.25) * 860 + POLE * 262 - np.cross(POLE, round_(0.25)) * 118), "target": _n(round_(0.25) * 860 - POLE * 100 + np.cross(POLE, round_(0.25)) * 42), "fov": 96},
    "sheet": {"pos": _n(-POLE * 1090 + round_(2.2) * 380), "target": _n(-POLE * 760), "fov": 92},
}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.9},
    {"species": "Tendril", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Radiolarian", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Frogspawn", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.8},
    {"species": "Anemone", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Phage", "Time"), ("Phage", "Mass"), ("Spore", "Space"), ("Wisp", "Space"), ("Glasscud", "Space"))]
HIVES = []
