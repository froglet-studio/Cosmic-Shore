"""A kitten asleep on its feet across a ball of yarn, and the ball is the core.

It has climbed on top and let its legs hang down both sides. The yarn is wound over and under in five directions, and the loose end has
got away: it wanders all round the lower half of the cell in curls, past the smaller balls that rolled off first.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "kitten"
SEED = 161
NAME = "Ball of Yarn"
DESCRIPTION = "A great kitten lies across the core, which is its ball of yarn. Skim the windings, duck between its paws, and follow the loose end as it curls away below."
PARTS = {"nucleus": "Windings", "membrane": "Itwaslikethat", "cytoplasm": ("Catflap", "even"), "sky": "Bedroom"}
ORIGIN = {
    "maker": "a vine that winds itself into a ball to roll to better ground, and a young hunter that has caught it",
    "today": "creatures hunt to eat, and nothing ever plays",
    "needs": "play: a young creature that chases what rolls away from it and lets it go again",
}
Y = W.unit(np.array([0.22, 0.94, -0.26]))
Z = W.unit(np.array([-0.40, 0.0, 0.92]) - Y * (np.array([-0.40, 0.0, 0.92]) @ Y))      # from tail to head
X = np.cross(Y, Z)
FUR, PALE, YARN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def arc(deg, r, x=0.0):
    a = math.radians(deg)
    return (Z * math.cos(a) + Y * math.sin(a)) * r + X * x


BODY = B.Body(lambda s: arc(158 - 112 * s, 716 + 20 * math.sin(math.pi * s)),
              [(0, 96), (0.14, 196), (0.36, 226), (0.62, 200), (0.84, 186), (1, 136)],
              [(0, 90), (0.14, 158), (0.36, 180), (0.62, 164), (0.84, 158), (1, 126)])
TAIL = B.Body(B.path([arc(156, 730), arc(178, 800), arc(196, 1010), arc(172, 1130), arc(150, 1110), arc(146, 960), arc(160, 930)]),
              [(0, 70), (0.4, 60), (0.8, 54), (0.95, 40), (1, 18)])
HC = arc(35, 800)
LOOK = W.unit(X * 0.88 + Z * 0.44 - Y * 0.10)      # over its shoulder, at whoever flies up
CROWN = W.unit(Y - LOOK * (Y @ LOOK))
SIDE = np.cross(CROWN, LOOK)
HEAD = B.Body(lambda s: HC + LOOK * (-190 + 370 * s), [(0, 120), (0.20, 226), (0.46, 276), (0.72, 244), (0.85, 186), (0.94, 118), (1, 30)],
              [(0, 112), (0.20, 204), (0.46, 236), (0.72, 206), (0.85, 152), (0.94, 92), (1, 24)], back=CROWN)


def limb(w, pts, sizes, rows, pane, dom):
    b = B.Body(B.path(pts, 50), sizes)
    b.lay(w, rows, pane, dom, thick=9, stagger=0.5)
    return b


def paw(w, c, up, go, size):
    """Four round toes and the pad behind them."""
    s = np.cross(up, go)
    B.Body(lambda t: c + go * size * (-0.8 + 1.7 * t), [(0, size * 0.55), (0.5, size * 0.86), (1, size * 0.5)], back=up).lay(w, 4, 40, PALE, thick=12, stagger=0.5)
    for k in range(4):
        g = W.unit(go + s * (k - 1.5) * 0.42)
        p = c + go * size * 0.55 + s * (k - 1.5) * size * 0.46
        w.rod([p + g * 8, p + g * 50, p + g * 84 - up * 20], 38, 34, 36, PALE, normal=up)


def kitten(w):
    w.part = "fur"
    B.tufts(w, BODY, 38, 56, lambda s, f, i, k: PALE if abs(f) > 2.1 else (W.BLUE if i % 6 in (4,) and abs(f) < 1.7 else FUR), seed=1)
    w.part = "tail"
    B.tufts(w, TAIL, 24, 48, lambda s, f, i, k: PALE if s > 0.86 else W.BLUE if i % 5 == 4 else FUR, along=1, out=0.14, seed=2)
    w.part = "head"
    B.tufts(w, HEAD, 20, 44, lambda s, f, i, k: PALE if abs(f) > 2.1 else (W.BLUE if s < 0.62 and k % 6 == 0 and abs(f) < 1.2 else FUR), out=0.06, thick=9, skip=lambda s, f, i, k: s > 0.74, seed=3)
    HEAD.lay(w, 7, 40, lambda s, f, i, k: PALE if s > 0.93 or abs(f) > 2.0 else FUR, thick=13, first=0.72, last=1.0, fill=0.94)
    tip = HEAD.at(1.0, 0, 0)
    w.part = "muzzle"
    for m in (-1, 1):                                    # two round cheeks under the nose, and the chin
        c = tip + SIDE * m * 44 - CROWN * 44 - LOOK * 14
        B.Body(lambda t: c + LOOK * (-52 + 104 * t), [(0, 30), (0.3, 56), (0.65, 52), (1, 22)], back=CROWN).lay(w, 4, 32, PALE, thick=11, stagger=0.5)
    B.Body(lambda t: tip - CROWN * 98 + LOOK * (-70 + 90 * t), [(0, 28), (0.5, 38), (1, 18)], back=CROWN).lay(w, 3, 30, PALE, thick=11)
    tip = tip + LOOK * 40
    w.part = "nose"
    for x, y, a in ((0, 6, 66), (0, -18, 44), (0, -40, 20)):
        w.plate(tip + CROWN * y, LOOK, CROWN, (a, 24, 23), W.BLUE)
    for m in (-1, 1):
        w.part = "eye"                                   # wide open: a yarn-coloured ring round a tall slit
        p, o = HEAD.at(0.83, m * 0.86, 14), W.unit(HEAD.out(0.83, m * 0.86) * 0.7 + LOOK)
        u = W.unit(CROWN - o * (CROWN @ o))
        w.ring(p + o * 12, o, 47, 30, 13, 13, YARN, face="axis")
        w.ring(p + o * 6, o, 74, 17, 13, 16, W.BLUE, face="axis")
        for h in (-22, 0, 22):
            w.plate(p + o * 20 + u * h, o, u, (26 - abs(h) * 0.5, 12, 21), W.BLUE)
        w.part = "ear"
        c, z, o, b = HEAD.frame(0.30)
        root = HEAD.at(0.60, m * 0.66, -14)
        g = W.unit(o * 0.90 + b * m * 0.44 - z * 0.06)
        side = W.unit(np.cross(g, z))
        face = W.unit(np.cross(side, g))
        face = face if face @ z > 0 else -face
        for i in range(6):
            t = i / 5
            half = 118 * (1 - t) ** 0.85 + 11
            n = 3 if i < 3 else 2 if i < 5 else 1
            for k in range(n):
                q = ((k + 0.5) / n - 0.5) * 2
                w.plate(root + g * (18 + 43 * i) + side * q * half * (1 - 0.5 / n) - face * 34 * q * q, face + side * q * 0.4, g, (2 * half / n * 0.88, 12, 42), PALE if n == 3 and k == 1 else FUR)
        w.part = "whisker"
        for k in range(4):
            a = tip - LOOK * 30 - CROWN * (24 + 16 * k) + SIDE * m * 92
            g = W.unit(SIDE * m + CROWN * (0.42 - 0.26 * k) + LOOK * 0.10)
            w.rod([a + g * 230 * t - CROWN * 40 * t * t for t in np.linspace(0, 1, 6)], 7, 7, 44, PALE, normal=LOOK)
        w.part = "leg"
        stripe = lambda s, f, i, k: PALE if s > 0.84 else W.BLUE if i % 4 == 3 else FUR
        P = [BODY.at(0.90, m * 1.35, -40), arc(24, 640, m * 470), arc(-14, 610, m * 420), arc(-34, 560, m * 250)]
        limb(w, P, [(0, 98), (0.4, 76), (0.8, 58), (1, 50)], 14, 40, stripe)
        up = W.unit(P[-1])
        go = W.unit(arc(-124, 1, -m * 0.3) - up * (up @ arc(-124, 1, -m * 0.3)))
        paw(w, W.unit(P[-1] + go * 40) * 580, up, go, 66)
        P = [BODY.at(0.14, m * 1.35, -50), arc(150, 640, m * 500), arc(186, 640, m * 480), arc(212, 570, m * 280)]
        limb(w, P, [(0, 122), (0.4, 104), (0.75, 66), (1, 52)], 14, 44, stripe)
        up = W.unit(P[-1])
        go = W.unit(arc(302, 1, -m * 0.2) - up * (up @ arc(302, 1, -m * 0.2)))
        paw(w, W.unit(P[-1] + go * 40) * 582, up, go, 70)


def ball(w, c, R, axes, strands, gap, wide, pane, dom, step):
    """Bundles of windings, each bundle lying over the one before."""
    for j, ax in enumerate(axes):
        u, v = W.tangent_pair(ax)
        r = R + j * step
        for i in range(strands):
            h = (i - (strands - 1) / 2) * gap
            q = math.sqrt(max(1, r * r - h * h))
            n = max(8, int(round(math.tau * q / pane)))
            for k in range(n):
                a = (k + 0.5 * (i % 2)) * math.tau / n
                o = u * math.cos(a) + v * math.sin(a)
                p = c + ax * h + o * q
                w.plate(p, p - c, v * math.cos(a) - u * math.sin(a), (wide, step * 0.62, math.tau * q / n * 0.90), dom(j, i, k) if callable(dom) else dom)


def yarn(w):
    rng = np.random.default_rng(SEED)
    w.part = "yarn"
    axes = [W.unit(X * a + Y * b + Z * c) for a, b, c in ((1, 0.2, 0.1), (0.1, 0.3, 1), (-0.5, 1, 0.4), (0.8, -0.3, -0.9), (0.7, 0.8, -0.2))]
    ball(w, np.zeros(3), 463, axes, 9, 42, 33, 70, lambda j, i, k: W.BLUE if i in (0, 8) and k % 2 else YARN, 17)
    w.part = "loose end"
    P = []
    for t in np.linspace(0, 1, 900):
        a = 0.6 + 3.1 * math.tau * t
        lat = -0.62 + 0.42 * math.sin(2.35 * math.tau * t + 0.8)
        r = 540 + 480 * min(1, t * 6) ** 0.7 + 60 * math.sin(5 * math.tau * t)
        c = math.tau * 17 * t
        curl = 78 * min(1, t * 8)
        d = (X * math.cos(a) + Z * math.sin(a)) * math.cos(lat) + Y * math.sin(lat)
        e = X * -math.sin(a) + Z * math.cos(a)
        P.append(d * (r + curl * math.sin(c) * 0.6) + e * curl * math.cos(c) + np.cross(d, e) * curl * math.sin(c))
    P = W.resample(np.array(P), 26)
    for m in (0, math.pi):                               # two strands laid round each other
        T = np.gradient(P, axis=0)
        Q = []
        for i, (p, t) in enumerate(zip(P, T)):
            u, v = W.tangent_pair(W.unit(t))
            up = W.unit(p - t * (p @ t) / (t @ t))
            sd = np.cross(W.unit(t), up)
            Q.append(p + (up * math.cos(i * 0.42 + m) + sd * math.sin(i * 0.42 + m)) * 14)
        w.rod(np.array(Q), 19 if m else 25, 15 if m else 21, 44, YARN if m else PALE, normal=lambda p: p)
    curls(w, rng)
    rm = D.Room(w)
    n = 0
    w.part = "small ball"
    for d in D.scatter(rng, 170, 0.22):
        R = rng.uniform(74, 116)
        c = d * rng.uniform(860, 1000)
        if (d @ X > 0.35 and d @ Y > -0.25) or not rm.free(c, R + 34, 20):
            continue
        ax = W.tangent_pair(d)
        ball(w, c, R * 0.80, [ax[0], W.unit(ax[1] + d * 0.5), W.unit(d - ax[0] * 0.6)], 5, R * 0.22, R * 0.17, R * 0.42, (PALE, FUR, PALE, PALE, YARN)[n % 5], R * 0.09)
        e = ax[0] * math.cos(n) + ax[1] * math.sin(n)    # its own loose end
        T = [c + (e * math.cos(q * 5) + np.cross(d, e) * math.sin(q * 5)) * R * (1.08 + 0.5 * q) - d * R * q * 0.6 for q in np.linspace(0, 1, 18)]
        w.rod(T, 14, 12, 34, (PALE, FUR, PALE, PALE, YARN)[n % 5], normal=d)
        w.sow(c - d * R * 1.12, -d, W.BASKET)
        rm.see()
        n += 1
        if n >= 13:
            break


def curls(w, rng):
    """Snipped ends of yarn, sprung into coils, floating wherever the kitten batted them."""
    w.part = "snip"
    rm = D.Room(w)
    n = 0
    for d in D.scatter(rng, 160, 0.20):
        c = d * rng.uniform(640, 1010)
        if n >= 22 or not rm.free(c, 88, 10):
            continue
        u, v = W.tangent_pair(W.unit(rng.normal(size=3)))
        a = np.cross(u, v)
        w.rod([c + a * 130 * (t - 0.5) + (u * math.cos(15 * t) + v * math.sin(15 * t)) * 36 * (0.5 + t) for t in np.linspace(0, 1, 40)], 14, 12, 27, (PALE, FUR, PALE)[n % 3], normal=a)
        n += 1


def build(w):
    kitten(w)
    yarn(w)
    B.first(w, "eye", "muzzle", "ear")
    B.plots(w, W.BED, 9, air=(560, 640))
    B.plots(w, W.CLIMB, 9, air=(560, 700))
    B.plots(w, W.BASKET, 6, air=(700, 1050))
    B.plots(w, W.WATER, 9, air=(620, 1060))
    B.plots(w, W.LEDGE, 9, air=(700, 1080))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (X * 1130 + Z * 300 + Y * 330).tolist(), "target": (Y * 190 + Z * 60).tolist(), "fov": 98},
    "face": {"pos": (X * 1010 + Z * 560 + Y * 400).tolist(), "target": HC.tolist(), "fov": 92},
    "back": {"pos": (-Z * 900 + Y * 660 + X * 420).tolist(), "target": (Y * 200).tolist(), "fov": 94},
    "under": {"pos": (Z * 420 - Y * 960 - X * 420).tolist(), "target": (Y * 120).tolist(), "fov": 92},
}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Time"), ("Silkmoth", "Space"), ("Rootvole", "Time"), ("Rootvole", "Mass"), ("Ladybird", "Charge"), ("Grasshopper", "Space"))]
HIVES = []
