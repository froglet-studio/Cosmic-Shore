"""The core beats inside a heart. Its wall is two sheets of muscle wound opposite ways round it, as a real one is, with gaps
between the strands wide enough to fly; at the top it opens through two valves into the great pipes.

One valve is two leaves held by cords from the wall below, like a pair of parachutes. The other is three pockets, and past it
the main pipe climbs, arches over and comes down behind. Two frilled ears sit either side, and the wall's own vessels fork
over it to the tip.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "heart"
SEED = 82
NAME = "Great Heart"
DESCRIPTION = "The core beats at the bottom of a giant heart. Drop through the cords of one valve, race the strands of muscle round the chamber, and shoot out through the other valve and over the arch."
PARTS = {"nucleus": "Bud", "membrane": "Cilia", "cytoplasm": ("Drop", "clumps"), "sky": "Abyss"}
ORIGIN = {
    "maker": "a creature so large that this is all of it that ever came into the cell",
    "today": "a crystal is called a heart, and holds still",
    "needs": "a heart that beats: a pull inward and a push outward that every vessel near it feels",
}
UP = W.unit(np.array([0.24, 0.90, -0.36]))
_U, _V = W.tangent_pair(UP)
BASE = 0.60                                      # the wall stops where a direction leans this far up


def wall(d, out=0.0):
    h = d @ UP
    return d * (552 + 330 * max(0, -h) ** 2.0 + 26 * math.sin(2 * math.atan2(d @ _V, d @ _U)) * (1 - h * h) + out)


def muscle(w):
    for sheet, (pitch, out, apart, wide) in enumerate(((0.95, 0, 0.098, 45), (-0.80, 62, 0.165, 44))):
        def field(d):
            round_ = np.cross(UP, d) + 1e-9
            rise = UP - d * (d @ UP)
            return W.unit(W.unit(round_) + W.unit(rise + 1e-9) * pitch)
        lines = D.streams(field, apart, step=0.035, longest=90, shortest=7, seed=3 + sheet, stop=lambda d: d @ UP > BASE or d @ UP < -0.97)
        w.part = "strand" if sheet == 0 else "outer strand"
        for k, line in enumerate(lines):
            mid = line[len(line) // 2]
            a = (math.atan2(mid @ _V, mid @ _U) / math.tau + 0.5) * 9 + 0.9 * (mid @ UP)
            dom = W.TEAMS[int(a + sheet) % 3]
            P = [wall(d, out) for d in line]
            w.rod(P, wide, 7, 43, lambda i, n, k=k: W.BLUE if (i + k) % 10 == 9 else dom, normal=lambda p: p, taper=lambda t: 0.55 + 0.45 * math.sin(math.pi * min(1, max(0, t))) ** 0.5)


def tube(w, path, size, name, rows, team, first=0.0, last=1.0, pane=40, open_=0.33):
    body = B.Body(path, size)
    w.part = name
    body.lay(w, rows, pane, lambda s, f, i, k: W.BLUE if i % 6 == 5 else W.TEAMS[(team + i // 6) % 3], thick=8, first=first, last=last,
             skip=lambda s, f, i, k: (i % 6 in (1, 2, 3)) and k % 4 == 0)
    return body


MITRAL, AORTIC = UP * 0.80 + _U * -0.50, UP * 0.80 + _U * 0.46


def pipes(w):
    a = W.unit(AORTIC)
    P = [a * 575, a * 760, a * 1010 + _U * 40, UP * 1085 - _U * 90 + _V * 60, UP * 930 - _U * 420 + _V * 420, UP * 420 - _U * 420 + _V * 860, -UP * 260 - _U * 260 + _V * 1000, -UP * 640 - _U * 60 + _V * 840]
    curve = B.bezier(P, 200)
    arch = lambda s: curve[min(199, max(0, int(s * 199)))] * (1 - (s * 199) % 1) + curve[min(199, int(s * 199) + 1)] * ((s * 199) % 1)
    body = tube(w, arch, lambda s: 104 - 30 * s + 22 * math.exp(-((s - 0.045) / 0.04) ** 2), "aorta", 42, 0)
    for k, s in enumerate((0.36, 0.42, 0.48)):               # three branches off the top of the arch
        c, z, o, b = body.frame(s)
        Q = [c + o * 80, c + o * 130 + b * 20 * (k - 1), c + o * 190 + b * 60 * (k - 1)]
        tube(w, lambda t, Q=B.bezier(Q, 30): Q[min(29, int(t * 29))], 33, "branch", 4, k, pane=30)
        if k != 1:
            w.sow(c + o * 60 + b * 105, b, W.LEDGE)
    p = W.unit(UP * 0.72 + _V * -0.62)
    P2 = B.bezier([p * 600, p * 800, UP * 900 - _V * 420 + _U * 120, UP * 820 - _V * 260 + _U * 520, UP * 700 + _V * 80 + _U * 800], 100)
    tube(w, lambda s: P2[min(99, int(s * 99))] + (P2[min(99, int(s * 99) + 1)] - P2[min(99, int(s * 99))]) * ((s * 99) % 1), lambda s: 84 - 14 * s, "trunk", 21, 1)
    return a


def valves(w, a):
    """Three pockets under the arch; two hung leaves on the other side, and the cords that keep them from turning out."""
    u, v = W.tangent_pair(a)
    w.part = "pocket"
    for m in range(3):
        for i in range(5):
            for j in range(5):
                f = (m + (j + 0.5) / 5) * math.tau / 3
                sag = math.sin(math.pi * (j + 0.5) / 5)
                r = 92 - 62 * (i / 4) * sag
                p = a * (610 + 19 * i - 26 * sag * (1 - i / 4)) + (u * math.cos(f) + v * math.sin(f)) * r
                w.plate(p, W.unit((u * math.cos(f) + v * math.sin(f)) + a * 0.5 * sag), a - (u * math.cos(f) + v * math.sin(f)) * 0.7 * sag, (32, 5, 18), W.BLUE if i == 4 else W.TEAMS[m])
    b = W.unit(MITRAL)
    u, v = W.tangent_pair(b)
    w.part = "leaf ring"
    w.ring(b * 606, b, 150, 24, 14, 26, lambda k, n: W.BLUE if k % 4 == 3 else W.TEAMS[(k // 9) % 3], face="axis")
    feet = [wall(W.unit(b * 0.15 + u * 0.95 * m + v * 0.10 - UP * 0.25), -14) for m in (-1, 1)]
    for m in (-1, 1):
        w.part = "leaf"
        for i in range(5):
            for j in range(9):
                f = (j + 0.5) / 9 * math.pi - math.pi / 2
                r = 132 - 21 * i
                o = u * m * math.cos(f) + v * math.sin(f)
                w.plate(b * (598 - 21 * i) + o * r, W.unit(o + b * 0.8), b - o, (math.pi * r / 9 * 0.84, 5, 24), W.TEAMS[(0 if m > 0 else 1) + (i > 2)])
        w.part = "cord"
        foot = feet[(m + 1) // 2]
        for j in range(8):
            f = (j + 0.5) / 8 * math.pi - math.pi / 2
            p = b * 508 + (u * m * math.cos(f) + v * math.sin(f)) * 40
            if np.linalg.norm(p) < 450:
                p = W.unit(p) * 450
            q = [p, (p + foot) / 2, foot]
            q = [x if np.linalg.norm(x) > 446 else W.unit(x) * 446 for x in B.bezier(q, 9)]
            w.rod(q, 6, 6, 33, W.TEAMS[(j // 3) % 3], normal=b)


def ears(w):
    """The two frilled ears: puffed bags of folded skin, open at the front."""
    for m in (-1, 1):
        c = W.unit(UP * 0.52 + _U * 0.62 * m - _V * 0.45 * m)
        x, y = W.tangent_pair(c)
        w.part = "ear"
        for i in range(10):
            th = (i + 0.7) / 10.5 * 1.9
            n = max(6, int(math.tau * 170 * math.sin(th) / 40))
            for k in range(n):
                f = k * math.tau / n + 0.2 * i
                if math.cos(f - 1.2) > 0.82 and i > 3:
                    continue
                puff = 1 + 0.10 * math.sin(7 * f) * math.sin(th)
                d = c * math.cos(th) + (x * math.cos(f) + y * math.sin(f)) * math.sin(th)
                p = c * 800 + d * np.array([165.0]) * puff
                w.plate(p, d, np.cross(c, d) + 1e-6 * x, (32, 7, math.tau * 165 * math.sin(th) / n * 0.86), W.BLUE if i == 9 else W.TEAMS[int(f / math.tau * 7) % 3])
        w.sow(c * 990, c, W.LEDGE)


def vessels(w):
    """The wall's own supply: three stems from the base that fork down over the outside to the tip."""
    rng = np.random.default_rng(SEED)
    w.part = "vessel"
    todo = [(W.unit(UP * 0.55 + _U * math.cos(a) + _V * math.sin(a)), 0, 19.0, k) for k, a in enumerate((0.5, 2.5, 4.4))]
    while todo:
        d, bend, thick, k = todo.pop()
        run = [d]
        for i in range(60 if thick > 15 else 24):
            down = W.unit(-UP + d * (d @ UP) + 1e-9)
            side = np.cross(d, down)
            d = W.unit(d + (down + side * (bend + 0.35 * math.sin(0.35 * i + k))) * 0.045)
            run.append(d)
            if d @ UP < -0.93:
                break
            if thick > 9 and i % 9 == 7:
                todo.append((d, float(rng.choice([-1, 1])) * rng.uniform(0.8, 1.4), thick * 0.6, k))
        w.rod([wall(q, 98) for q in run], thick, thick * 0.8, 33, W.TEAMS[k] if thick > 9 else W.TEAMS[(k + 1) % 3], normal=lambda p: p, taper=lambda t: 1.1 - 0.5 * t)


def ground(w):
    """The core is wrapped in a net of short crossed bundles, the way the inside of the wall is."""
    w.part = "net"
    pts = W.fibonacci(170)
    for k, d in enumerate(pts):
        for j in np.argsort(-(pts @ d))[1:4]:
            if j < k:
                continue
            e = pts[j]
            m = W.unit(d + e)
            g = W.unit(e - d)
            t = W.TEAMS[int((math.atan2(m @ _V, m @ _U) / math.tau + 0.5) * 6 + 0.8 * (m @ UP)) % 3]
            for q in (-0.036, 0.0, 0.036):
                w.plate(W.unit(m + g * q) * (432 + 7 * (1 - abs(q) / 0.036)), m, g, (15 if q else 21, 9, 14), W.BLUE if q == 0 and k % 3 == 0 else t)
        if k % 4 == 0:
            w.sow(d * 424, d, (W.BED, W.CLIMB)[k // 4 % 2])


def blood(w):
    """Dished discs riding the stream: down through one valve, round the chamber, up and out over the arch."""
    w.part = "disc"
    rng = np.random.default_rng(SEED + 2)
    rm = D.Room(w)
    n = 0
    for _ in range(6000):
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(640, 1120)
        if not rm.free(p, 34, 10):
            continue
        ax = W.unit(d * 0.6 + rng.normal(0, 0.6, 3))
        w.ring(p, ax, 17, 11, 11, 7, W.TEAMS[n % 3], face="axis")
        w.add(p, W.frame(W.tangent_pair(ax)[0], ax), (15, 4, 15), W.TEAMS[n % 3])
        rm.see()
        n += 1
        if n >= 120:
            break


def build(w):
    a = pipes(w)
    valves(w, a)
    muscle(w)
    ears(w)
    vessels(w)
    ground(w)
    blood(w)
    B.first(w, "branch", "cord")
    B.plots(w, W.LEDGE, 8, parts=("outer strand",))
    B.plots(w, W.BASKET, 9, parts=("aorta", "trunk"))
    B.plots(w, W.WATER, 9, air=(700, 1090))
    blue, violet, gold = W.TEAMS
    paint = {"strand": gold, "outer strand": gold, "pocket": gold, "aorta": violet, "branch": violet, "disc": violet, "net": violet,
             "leaf": violet, "trunk": blue, "ear": blue, "vessel": blue, "cord": blue, "leaf ring": blue}
    D.paint(w, **paint)
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (-_V * 1700 + UP * 650 + _U * 500).tolist(), "target": (UP * 90).tolist(), "fov": 62},
    "arch": {"pos": (UP * 1100 + _U * 1150 + _V * 700).tolist(), "target": (UP * 640).tolist(), "fov": 70},
    "inside": {"pos": (W.unit(_U * 0.8 - UP * 0.3 + _V * 0.5) * 505).tolist(), "target": (W.unit(_U * -0.1 - UP * 0.1 + _V) * 520).tolist(), "fov": 98},
    "tip": {"pos": (-UP * 1500 - _V * 800).tolist(), "target": [0, 0, 0], "fov": 62},
}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Ivy", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tadpole", "Time"), ("Tadpole", "Mass"), ("Wisp", "Charge"), ("Spore", "Time"), ("Ray", "Time"), ("Swift", "Space"))]
HIVES = []
