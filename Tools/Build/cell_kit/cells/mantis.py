"""An orchid mantis on its flower, with the core caught between its folded arms.

It is hard to say where the plant stops: the legs have grown petals, the abdomen is a bud curled up over the back, and it waits in the
middle of the bloom looking like the best part of it. Smaller blooms hang round about. One in three is not a flower.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "mantis"
SEED = 163
NAME = "Not a Flower"
DESCRIPTION = "The best flower in the cell is a mantis, and it is holding the core. Cross the great petals, thread the toothed arms, and look twice at every bloom you pass."
PARTS = {"nucleus": "Butterflybush", "membrane": "Rainforest", "cytoplasm": ("Feather", "even"), "sky": "Skeps"}
ORIGIN = {
    "maker": "a living mantis that has looked like a flower for so long that the flowers grow round it",
    "today": "a plant and a creature can always be told apart",
    "needs": "a creature that looks like a plant until something comes close enough",
}
Y = W.unit(np.array([0.10, 0.97, 0.22]))
Z = W.unit(np.array([0.62, 0.0, 0.78]) - Y * (np.array([0.62, 0.0, 0.78]) @ Y))      # the way it faces
X = np.cross(Y, Z)
BODY, PETAL, ARM = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]


def P3(x, y, z):
    return X * x + Y * y + Z * z


def petal(w, root, go, up, long, wide, team, curl=0.25, cup=0.22, rows=9, pane=52, edge=True):
    """A broad petal: it leaves root along go, bends toward up as it runs, and is dished across."""
    go = W.unit(go)
    up = W.unit(up - go * (up @ go))
    side = np.cross(up, go)
    for i in range(rows):
        t = (i + 0.5) / rows
        half = wide * math.sin(math.pi * (0.10 + 0.82 * t)) ** 0.75
        a = curl * t
        g = go * math.cos(2 * a) + up * math.sin(2 * a)
        n = np.cross(g, side)
        n = n if n @ up > 0 else -n
        c = root + (go * math.cos(a) + up * math.sin(a)) * long * t
        m = max(1, int(round(2 * half / pane)))
        for k in range(m):
            q = ((k + 0.5) / m - 0.5) * 2
            p = c + side * half * q + n * cup * half * q * q
            w.plate(p, n - side * q * cup * 1.6, g + side * q * 0.25 * (0.5 - t), (2 * half / m * 0.88, 10, long / rows * 0.88), W.BLUE if edge and i == rows - 1 else team)
    return c


def bloom(w):
    """The flower it sits on, open under and behind the core: three sepals and two great wings of petals."""
    w.part = "petal"
    for a, long, wide, y in ((0.0, 520, 230, -0.50), (1.30, 560, 270, -0.32), (-1.30, 560, 270, -0.32), (2.45, 560, 240, -0.42), (-2.45, 560, 240, -0.42)):
        o = Z * math.cos(a) + X * math.sin(a)
        root = W.unit(o * 0.62 - Y * 0.80) * 480
        tip = petal(w, root, o * 0.95 + Y * y * 0.4, Y, long, wide, PETAL, curl=0.36, rows=11, pane=56)
        for k in (-1, 0, 1):                             # veins, standing a little proud
            s = np.cross(Y, o) * k
            P = [root + (o * math.cos(0.36 * t) + Y * math.sin(0.36 * t) + Y * y * 0.35) * long * t + s * wide * 0.42 * math.sin(math.pi * t) + Y * 17 for t in np.linspace(0.08, 0.86, 14)]
            w.rod(P, 13, 11, 44, W.BLUE, normal=Y)
        w.sow(tip, Y, W.LEDGE)
    w.part = "cushion"
    for j in range(5):
        for k in range(12 + 5 * j):
            a = (k + 0.5 * (j % 2)) * math.tau / (12 + 5 * j)
            d = W.unit(-Y * math.cos(0.18 + 0.20 * j) + (X * math.cos(a) + Z * math.sin(a)) * math.sin(0.18 + 0.20 * j))
            w.plate(d * (446 + 5 * j), d, np.cross(d, Y), (30, 9, 44), PETAL if j % 2 else BODY)


THORAX = B.Body(B.path([P3(0, -150, -600), P3(0, 260, -700), P3(0, 640, -420), P3(0, 760, -60)], 60),
                [(0, 88), (0.3, 70), (0.62, 88), (0.8, 74), (1, 44)], [(0, 74), (0.3, 58), (0.62, 66), (0.8, 58), (1, 38)])
BUD = B.Body(B.path([P3(0, -120, -590), P3(0, -330, -900), P3(0, 160, -1130), P3(0, 460, -900), P3(0, 330, -760)], 70),
             [(0, 78), (0.25, 160), (0.5, 176), (0.75, 124), (1, 26)], [(0, 70), (0.25, 126), (0.5, 130), (0.75, 92), (1, 20)])
HC = P3(0, 800, 40)


def insect(w):
    w.part = "thorax"
    THORAX.lay(w, 20, 40, lambda s, f, i, k: W.BLUE if i % 6 == 5 else BODY, thick=9, stagger=0.5)
    w.part = "abdomen"
    BUD.lay(w, 22, 52, lambda s, f, i, k: W.BLUE if i % 4 == 3 else BODY, thick=10, stagger=0.5)
    w.part = "head"                                      # a wide flat triangle, tipped down to look at the core
    look = W.unit(Z * 0.72 - Y * 0.55)
    up = W.unit(Y - look * (Y @ look))
    for i in range(7):
        t = i / 6
        half = 26 + 118 * t ** 1.1
        n = max(1, int(round(2 * half / 44)))
        for s in (-1, 1):
            for k in range(n):
                q = ((k + 0.5) / n - 0.5) * 2
                w.plate(HC + up * (-120 + 34 * i) + X * half * q + look * s * 44 * (1 - 0.45 * q * q), look * s + X * q * 0.5, up, (2 * half / n * 0.88, 9, 31), BODY)
    for m in (-1, 1):
        w.part = "eye"                                   # tall pointed eyes at the corners
        c = HC + up * 98 + X * m * 146
        ax = W.unit(up * 0.80 + X * m * 0.60)
        for i in range(6):
            t = i / 5
            r = 58 * math.sin(math.pi * (0.16 + 0.76 * t)) ** 0.8
            w.ring(c + ax * (-62 + 34 * i), ax, r, 30, 9, max(5, int(r / 6.2)), W.BLUE if i in (2, 5) else ARM, face="out")
        w.part = "feeler"
        w.rod([HC + up * (100 + 250 * t) + X * m * (30 + 230 * t * t) + look * (20 + 210 * t) for t in np.linspace(0, 1, 16)], 13, 11, 34, W.BLUE, normal=look, taper=lambda t: 1.1 - 0.6 * t)
        w.part = "arm"                                   # out from the shoulder, forward round the core, then the shin folded back
        s = THORAX.at(0.80, m * 1.5, -10)
        elbow = P3(m * 620, 520, 60)
        wrist = P3(m * 430, -20, 700)
        B.Body(B.path([s, P3(m * 330, 800, -40), elbow], 40), [(0, 58), (0.6, 64), (1, 60)]).lay(w, 9, 40, ARM, thick=14, stagger=0.5)
        femur = B.Body(B.path([elbow, P3(m * 760, 300, 420), wrist], 40), [(0, 62), (0.35, 92), (0.8, 60), (1, 42)], [(0, 46), (0.35, 58), (0.8, 42), (1, 34)])
        femur.lay(w, 15, 40, lambda q, f, i, k: W.BLUE if i % 5 == 4 else ARM, thick=14, stagger=0.5)
        shin = B.path([wrist, P3(m * 250, 250, 640), P3(m * 330, 420, 440)], 40)
        B.Body(shin, [(0, 44), (0.5, 34), (1, 12)]).lay(w, 11, 34, ARM, thick=13, stagger=0.5)
        w.part = "tooth"                                 # teeth on both, so that they shut like a trap
        for i in range(9):
            t = 0.12 + 0.80 * i / 8
            a, b = femur.path(1 - t), shin(t)
            g = W.unit(b - a)
            w.rod([a + g * 40, a + g * (92 + 26 * (i % 2))], 15, 13, 30, W.BLUE, normal=X, taper=lambda t: 1.1 - 0.5 * t)
            if i % 2:
                w.rod([b - g * 28, b - g * 70], 13, 11, 24, W.BLUE, normal=X)
        w.part = "leg"                                   # four walking legs, each with a petal grown on its thigh
        for j, (y1, z1, y2, z2) in enumerate(((320, -260, -470, 240), (120, -760, -560, -420))):
            hip = THORAX.at(0.36 - 0.2 * j, m * 1.6, -8)
            knee = P3(m * (820 - 60 * j), y1, z1)
            foot = P3(m * (520 - 90 * j), y2, z2)
            B.Body(B.path([hip, knee * 0.86 + Y * 160, knee], 40), [(0, 44), (1, 32)]).lay(w, 12, 34, lambda q, f, i, k: W.BLUE if i % 6 == 5 else BODY, thick=8, stagger=0.5)
            B.Body(B.path([knee, knee * 0.96 - Y * 190, foot], 40), [(0, 31), (1, 15)]).lay(w, 13, 30, lambda q, f, i, k: W.BLUE if i % 6 == 5 else BODY, thick=8, stagger=0.5)
            w.part = "lobe"
            mid = (hip + knee) / 2 + Y * 60
            petal(w, mid - Y * 40, -Y * 0.95 + X * m * 0.42, X * m, 330, 150, PETAL, curl=-0.10, cup=0.18, rows=6, pane=48)
            w.part = "leg"


def small_bloom(w, d, G, kind, turn):
    """A flower on a bent stem, or a small mantis passing for one."""
    c = d * 965
    up = -d
    u, v = W.tangent_pair(d)
    w.part = "small bloom"
    own = PETAL if kind else BODY
    n = 5
    for k in range(n):
        a = turn + k * math.tau / n
        o = u * math.cos(a) + v * math.sin(a)
        petal(w, c + o * 20 * G, o + up * 0.35, up, (118 if k % 2 else 96) * G, 47 * G, own, curl=0.24, rows=4, pane=44 * G)
    if kind:
        for q in range(7):
            a = q * math.tau / 7
            o = u * math.cos(a) + v * math.sin(a)
            w.rod([c + o * 12 * G, c + o * 26 * G + up * 44 * G], 10 * G, 9 * G, 24 * G, W.BLUE if q % 2 else ARM, normal=o)
        P = [c - up * 8, c + d * 90 + u * 46 * G, d * 1165 + u * 20 * G]
        w.part = "stem"
        w.rod(B.bezier(P, 12), 15 * G, 13 * G, 33, BODY, normal=v)
        w.sow(c + up * 58 * G, up, W.BASKET)
        return
    w.part = "small mantis"
    at = lambda f, s, h: c + (u * f + v * s + up * h) * G
    B.Body(lambda s: at(-60 + 100 * s, 0, 34 + 60 * s), [(0, 20 * G), (0.4, 15 * G), (1, 10 * G)], back=up).lay(w, 6, 20 * G, ARM, thick=7, stagger=0.5)
    w.rod([at(-56, 0, 36), at(-96, 0, 66), at(-84, 0, 112)], 35 * G, 29 * G, 28 * G, ARM, normal=v, taper=lambda t: 1.1 - 0.6 * t)
    for m in (-1, 1):
        w.plate(at(52, 15 * m, 110), u, v * m + up * 0.5, (21 * G, 15 * G, 30 * G), W.BLUE)
        w.rod([at(34, 9 * m, 88), at(74, 34 * m, 96), at(92, 22 * m, 62), at(78, 14 * m, 94)], 14 * G, 12 * G, 25 * G, ARM, normal=v)
        for j in range(2):
            w.rod([at(-10 - 30 * j, 14 * m, 54), at(6 - 60 * j, 66 * m, 66), at(14 - 80 * j, 92 * m, 14)], 11 * G, 10 * G, 27 * G, ARM, normal=up)


def build(w):
    bloom(w)
    insect(w)
    rng = np.random.default_rng(SEED)
    rm = D.Room(w)
    n = 0
    for d in D.scatter(rng, 150, 0.22):
        G = rng.uniform(0.95, 1.3)
        if d @ W.unit(Z + Y * 0.45) > 0.72 or not rm.free(d * 980, 128 * G, 16):
            continue
        small_bloom(w, d, G, n % 3, rng.uniform(0, math.tau))
        rm.see()
        n += 1
        if n >= 26:
            break
    B.first(w, "tooth")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, parts=("petal",))
    B.plots(w, W.LEDGE, 5, parts=("abdomen", "lobe"))
    B.plots(w, W.WATER, 9, air=(620, 1060))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P3(330, 560, 1050).tolist(), "target": P3(0, 170, -60).tolist(), "fov": 98},
    "face": {"pos": P3(-520, 330, 1060).tolist(), "target": P3(0, 440, -60).tolist(), "fov": 88},
    "side": {"pos": P3(1180, 260, -240).tolist(), "target": P3(0, 40, -180).tolist(), "fov": 92},
    "arms": {"pos": P3(60, 330, 820).tolist(), "target": P3(240, 160, 420).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Rosette", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mantid", "Time"), ("Mantid", "Charge"), ("Bee", "Time"), ("Dragonfly", "Space"), ("Beetle", "Mass"), ("Wisp", "Time"))]
HIVES = []
