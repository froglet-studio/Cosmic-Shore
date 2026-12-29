"""A tiger going over the core without a sound, and the long grass closing behind it.

One low line from the nose to the tip of the tail, bent over the core like a hand over a ball. Every paw is set down on purpose. The
stripes run round it the way the grass runs up the wall, which is what they are for.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "tiger"
SEED = 311
NAME = "Long Grass"
DESCRIPTION = "A tiger is stalking over the top of the core. Go under its belly between the four legs, along the great bent back, round the curl of the tail, and lose it in the long grass at the wall."
PARTS = {"nucleus": "Yourmove", "membrane": "Rainforest", "cytoplasm": ("Tracks", "streams"), "sky": "Backbackhesaid"}
ORIGIN = {
    "maker": "a living tiger in living grass, which has seen something",
    "today": "a hunter goes straight at what it wants",
    "needs": "a stalk: a hunter that comes on only while nobody is looking at it, and holds still when they are",
}
Y = W.unit(np.array([-0.14, 0.97, 0.20]))
Z = W.unit(np.array([0.36, 0.0, 0.93]) - Y * (np.array([0.36, 0.0, 0.93]) @ Y))      # the way it is going
X = np.cross(Y, Z)
COAT, PALE, GRASS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=462.0, hi=1130.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


TRUNK = B.Body(B.path(B.bezier([at(0, 330, -780), at(0, 640, -760), at(0, 800, -330), at(0, 800, 170), at(0, 760, 520), at(0, 470, 760)], 90)),
               [(0, 74), (0.12, 148), (0.28, 158), (0.5, 146), (0.72, 172), (0.86, 142), (1, 104)], [(0, 74), (0.12, 146), (0.28, 142), (0.5, 122), (0.72, 156), (0.86, 126), (1, 98)])


def stripe(i, f, turn=0):
    """Whole hoops, every third one, each running a different way down the side, and some forked at the foot."""
    j = (i + turn) // 3
    m = 1 if f > 0 else -1
    far = 1.35 + 0.75 * math.sin(j * 2.4 + m * 0.9)
    if (i + turn) % 3 == 1:
        return abs(f) < far
    return (i + turn) % 3 == 2 and j % 2 == 0 and far - 0.75 < abs(f) < far + 0.35


def coat(n, turn=0.0, belly=2.25):
    def f_(s, f, i, k):
        if stripe(i, f, int(turn)):
            return W.BLUE
        return PALE if abs(f) > belly else COAT
    return f_


def limb(w, pts, size, rows, part="leg", pane=34, n=6, turn=0.0, belly=9.0, lo=500.0):
    body = B.Body(B.path(np.array([hold(p, lo) for p in B.bezier(pts, 50)])), size)
    w.part = part
    body.lay(w, rows, pane, coat(n, turn, belly), thick=15, stagger=0.5, fill=0.89)
    return body


def paw(w, c, go, m):
    """Broad and soft, four toes spread, set flat on the core."""
    o = W.unit(c)
    go = W.unit(go - o * (go @ o))
    b = np.cross(go, o)
    w.part = "paw"
    for k in range(4):
        a = (k - 1.5) * 0.33
        g = go * math.cos(a) + b * math.sin(a)
        P = [W.unit(c + g * L) * (472 + 24 * math.sin(math.pi * min(1, L / 118))) for L in (14, 42, 70, 98, 122)]
        w.rod(P, 33, 30, 25, PALE, normal=W.unit, taper=lambda t: 0.85 + 0.35 * math.sin(math.pi * t))
        w.part = "claw"
        w.plate(W.unit(c + g * 146) * 474, o, g, (9, 11, 24), W.BLUE)
        w.part = "paw"


def tiger(w):
    w.part = "coat"
    TRUNK.lay(w, 46, 35, coat(17), thick=16, stagger=0.5, fill=0.89)
    # hind legs, one drawn up and one pushing; forelegs, one reaching and one bearing weight
    limb_size = lambda a: [(0, a * 1.5), (0.35, a * 1.2), (0.7, a * 0.72), (1, a * 0.66)]
    for m, hip, knee, hock, foot in ((-1, (150, 520, -640), (380, 330, -430), (430, 20, -620), (330, 30, -400)), (1, (150, 480, -700), (360, 60, -700), (380, -260, -760), (300, -350, -480))):
        P = [at(m * x, y, z) for x, y, z in (hip, knee, hock, foot)]
        limb(w, [P[0], P[0] * 0.45 + P[1] * 0.55 + X * m * 40, P[1]], [(0, 122), (0.5, 116), (1, 76)], 10, n=5, turn=m)
        limb(w, [P[1], P[1] * 0.5 + P[2] * 0.5, P[2]], [(0, 74), (0.6, 48), (1, 42)], 9, n=5, turn=m)
        limb(w, [P[2], P[2] * 0.5 + P[3] * 0.5, hold(P[3], 500)], [(0, 42), (1, 44)], 7, n=3, turn=m, lo=490)
        paw(w, P[3], Z - Y * 0.2, m)
    for m, sh, el, wr in ((-1, (170, 560, 470), (330, 250, 640), (260, -60, 800)), (1, (170, 560, 400), (400, 420, 200), (400, 130, 330))):
        P = [at(m * x, y, z) for x, y, z in (sh, el, wr)]
        end = hold(P[2] * 0.9 - Y * 120, 500) if m > 0 else hold(at(-190, -290, 600), 500)
        limb(w, [P[0], (P[0] + P[1]) / 2 + X * m * 40, P[1]], [(0, 104), (0.6, 84), (1, 64)], 10, n=5, turn=m + 2)
        limb(w, [P[1], (P[1] + P[2]) / 2, P[2], end], [(0, 62), (0.5, 50), (1, 48)], 13, n=6, turn=m + 2, lo=495)
        paw(w, end, Z * 0.7 - Y * 0.8, m)
    tail = [at(0, 340, -780), at(30, 40, -1000), at(60, -420, -980), at(40, -820, -700), at(-10, -960, -240), at(-80, -760, 120), at(-160, -560, -60)]
    limb(w, tail, [(0, 62), (0.2, 42), (0.8, 36), (0.95, 36), (1, 20)], 46, part="tail", n=16, lo=560)
    for s in (0.22, 0.5):
        w.sow(TRUNK.at(s, 0, 14), TRUNK.out(s, 0), W.LEDGE)
    face(w)


def face(w):
    """Low and level, looking past whoever is looking at it."""
    look = W.unit(at(0.10, -0.34, 0.94))
    up = W.unit(Y - look * (Y @ look))
    side = np.cross(up, look)
    c = at(0, 505, 800)
    skull = B.Body(B.path([c - look * 105, c, c + look * 105, c + look * 190], 40), [(0, 140), (0.3, 206), (0.6, 180), (0.85, 116), (1, 80)], [(0, 136), (0.3, 176), (0.6, 142), (0.85, 98), (1, 70)], back=up)
    w.part = "head"

    def dom(s, f, i, k):
        a = abs(f)
        if s > 0.74:
            return PALE if a > 0.8 else COAT
        if a > 2.0:
            return PALE
        if s < 0.62 and (abs(a - 0.30 - 0.5 * s) < 0.09 or 0.9 < a < 1.7 and i % 3 == 0):
            return W.BLUE
        return COAT
    skull.lay(w, 14, 29, dom, thick=15, stagger=0.5, fill=0.89)
    front = c + look * 197
    w.part = "nose"
    for k in range(3):
        w.plate(front + up * (34 - 15 * k) + look * (10 - 3 * k), look, side, (14, 13, 58 - 18 * k), PALE if k else W.BLUE)
    w.part = "muzzle"
    for m in (-1, 1):
        p = front + side * m * 34 - up * 22
        w.ring(p, look, 20, 27, 26, 7, PALE)
        w.part = "whisker"
        for k in range(5):
            g = W.unit(side * m + look * (0.35 - 0.12 * k) + up * (0.24 - 0.13 * k))
            w.rod([p + side * m * 20 + g * L - up * 0.0009 * L * L for L in np.linspace(12, 250, 6)], 6, 6, 44, W.BLUE, normal=up, taper=lambda t: 1.2 - 0.6 * t)
        w.part = "eye"
        e, o = skull.at(0.66, m * 0.86, 5), W.unit(skull.out(0.66, m * 0.86) + look * 0.9)
        w.plate(e + o * 14, o, up, (13, 11, 24), W.BLUE)
        w.ring(e + o * 7, o, 24, 18, 14, 10, GRASS, face="axis")
        w.ring(e, o, 44, 17, 13, 15, PALE, face="axis")
        w.part = "ear"
        r0 = skull.at(0.20, m * 0.72, 2)
        g = W.unit(up + side * m * 0.45 - look * 0.25)
        n = W.unit(look + side * m * 0.35)
        n = W.unit(n - g * (n @ g))
        b = np.cross(g, n)
        for i in range(4):
            r = 18 + 23 * i
            cnt = 4 + 3 * i
            for q in range(cnt):
                a = -1.75 + 3.5 * (q + 0.5) / cnt
                d = g * math.cos(a) + b * math.sin(a)
                w.plate(r0 + g * 62 + d * r + n * 6 * i, W.unit(n - d * 0.35), d, (3.5 * r / cnt * 0.86, 11, 18), PALE if i < 2 else W.BLUE if i == 3 else COAT)
    w.part = "ruff"
    for m in (-1, 1):
        for i in range(3):
            for k in range(7):
                f = m * (1.15 + 0.24 * k)
                s = 0.30 + 0.09 * i
                p, o = skull.at(s, f, 6), skull.out(s, f)
                g = W.unit(o * 0.8 - look * 0.8 - up * 0.2)
                w.plate(p + g * 46, W.unit(o - g * (o @ g)), g, (31, 10, 84), W.BLUE if k == 3 else PALE)


def grass(w):
    """Blades from the wall, taller than the tiger, all combed over the way it went."""
    rm = D.Room(w)
    w.part = "grass"
    lens = W.unit(at(1080, 330, 420))                                      # leave the way in clear
    n = 0
    for i, d in enumerate(W.fibonacci(620)):
        h = d @ Y
        if h > 0.34 or d @ lens > 0.60 or not rm.free(d * 1080, 26, 4):
            continue
        g = W.unit(Z * 0.8 + X * 0.25 * math.sin(5 * (d @ X) + 3 * h) - d * (Z @ d) * 0.8)
        L = 330 + 210 * ((i * 0.618) % 1) * (0.7 - h)
        P = [d * (1146 - L * t * (1 - 0.16 * t)) + g * L * 0.34 * t * t for t in np.linspace(0.03, 1, 7)]
        P = [hold(p, 470, 1150) for p in P]
        if not all(rm.free(p, 16, 3) for p in P[2:]):
            continue
        w.rod(P, 36, 10, 70, W.BLUE if n % 6 == 0 else GRASS, normal=g, taper=lambda t: 1.15 - 0.85 * t)
        if n % 16 == 0:
            w.sow(d * 1110, -d, W.CLIMB)
        n += 1
        if n % 12 == 0:
            rm.see()


def build(w):
    tiger(w)
    grass(w)
    B.first(w, "eye", "nose", "muzzle", "whisker", "ear", "claw", "paw", "head")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 4, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(1080, 330, 420).tolist(), "target": at(0, 130, 60).tolist(), "fov": 96},
    "face": {"pos": at(330, 330, 1080).tolist(), "target": at(0, 440, 700).tolist(), "fov": 84},
    "side": {"pos": at(-960, 560, 360).tolist(), "target": at(0, 260, 60).tolist(), "fov": 100},
    "back": {"pos": at(420, 660, -860).tolist(), "target": at(0, 300, 100).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Clover", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "PampasGrass", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "CottonGrass", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Thistledown", "element": "Space", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tiger", "Charge"), ("Tiger", "Mass"), ("Gazelle", "Time"), ("Peafowl", "Space"))]
HIVES = []
