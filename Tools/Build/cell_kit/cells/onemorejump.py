"""A trampoline at the bottom of a jump: the mat pulled down into a deep cup by the core, every spring round the frame stretched towards it, the poles and the net leaning in, and three odd socks still in the air.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "onemorejump"
SEED = 2347
NAME = "Just One More Jump"
DESCRIPTION = "This is the bottom. This is as far down as it goes, the core has come out of the sky and the whole of the mat has gone down with it, and all of the springs are pulled out long and thin and pointing at the same place, and for one very small moment nobody weighs anything, they weigh about nine times too much. Fly between the springs, underneath, where the lost things are. There is a ball. There is a shoe from last summer. The net is leaning in to look. Now it is going to give it all back. Up over the fence, up where you can see into next door, they have got a paddling pool. Tea has been on the table for ten minutes. Yes. Yes, coming. Just one more jump. That one did not count."
ORIGIN = {
    "maker": "a boy who watched the people in the circus fall off, and liked that part best",
    "today": "after school, too cold for it, no coats",
    "needs": "something that lets you go down a long way and is very cross about it",
}
MAT, SPRING, NET = (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])
N = W.unit([0.08, 0.98, 0.17])                                               # the frame, on a lawn that is not quite level
U, V = W.tangent_pair(N)
RIM = 990.0
LEVEL = 130.0                                                                # the height of the frame


def rd(f):
    return U * math.cos(f) + V * math.sin(f)


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def sag(r):
    """How deep the mat is, r out from the middle: it wraps the bottom of the core, then runs up nearly straight to the springs."""
    if r < 330:
        return -math.sqrt(500 ** 2 - r * r)
    y0 = -math.sqrt(500 ** 2 - 330 ** 2)
    t = (r - 330) / (800 - 330)
    return y0 + (LEVEL - 70 - y0) * (1 - (1 - t) ** 1.55)


def slope(r):
    return (sag(r + 2) - sag(r - 2)) / 4


def build(w):
    r = 30.0
    rows = []
    while r < 790:                                                           # the mat, in rings that are further apart where it is pulled
        step = 66 / math.hypot(1, slope(r))
        rows.append((r + step / 2, step))
        r += step
    for i, (r, step) in enumerate(rows):
        m = max(6, int(math.tau * r / 72))
        s = slope(r)
        for j in range(m):
            f = math.tau * (j + 0.5 * (i % 2)) / m
            d = rd(f)
            p = d * r + N * sag(r)
            cross = min(abs(math.sin(2 * f)) * r, 400) < 34                  # a white cross, worn away in the middle
            if ok(p):
                w.part = "mat"
                w.plate(p, N - d * s, d + N * s, (math.tau * r / m * 0.93, 7, 61), W.BLUE if cross and r > 200 or i == len(rows) - 1 else MAT)
    K = 44
    for k in range(K):                                                       # the springs, pulled long, each a real coil
        f = math.tau * k / K
        d = rd(f)
        a, b = d * 806 + N * sag(796), d * (RIM - 14) + N * LEVEL
        g = W.unit(b - a)
        u, v = W.tangent_pair(g)
        L = np.linalg.norm(b - a)
        pts = [a + g * L * t + (u * math.cos(t * 40) + v * math.sin(t * 40)) * 17 * min(1, 8 * t, 8 * (1 - t)) for t in np.linspace(0, 1, 34)]
        w.part = "spring"
        w.rod([p for p in pts if ok(p, 455, 1140)], 15, 15, 24, W.BLUE if k % 11 == 0 else SPRING)
    m = 80
    for j in range(m):                                                       # the frame, a thick pipe
        f = math.tau * j / m
        d = rd(f)
        for h in range(5):
            q = math.tau * h / 5
            n = d * math.cos(q) + N * math.sin(q)
            p = d * RIM + N * LEVEL + n * 25
            if ok(p):
                w.part = "frame"
                w.plate(p, n, np.cross(N, d), (29, 12, math.tau * RIM / m * 0.93), W.BLUE if j % 10 == 0 else NET)
    for k in range(8):                                                       # legs, and the poles that hold the net, leaning in
        f = math.tau * (k + 0.5) / 8
        d = rd(f)
        for i in range(9):
            p = d * (RIM - 6 - 22 * i) + N * (LEVEL - 60 - 64 * i)
            if ok(p):
                w.part = "leg"
                w.plate(p, d, N * 0.95 - d * -0.32, (42, 20, 58), NET)
        for i in range(12):
            t = i / 11
            p = d * (RIM + 10 - 560 * t ** 1.8) + N * (LEVEL + 60 + 800 * t)
            if ok(p):
                w.part = "pole"
                w.plate(p, d, N * 800 - d * 1008 * max(0.02, t) ** 0.8, (40, 34, 66 + 30 * t), W.BLUE if i in (0, 11) else SPRING)
    for k in range(40):                                                      # the net, two ways across
        for s in (-1, 1):
            f0 = math.tau * k / 40
            if 0.95 < (f0 % math.tau) < 2.0:                                 # the way in, unzipped
                continue
            pts = []
            for t in np.linspace(0.03, 0.80, 11):
                f = f0 + s * 0.42 * t
                pts.append(rd(f) * (RIM - 26 - 560 * t ** 1.8) + N * (LEVEL + 60 + 800 * t))
            w.part = "net"
            w.rod([p for p in pts if ok(p, 470, 1140)], 12, 9, 56, NET)
    for q, g, col in (((330, 470, 520), (0.3, 0.8, 0.5), SPRING), ((-420, 620, 260), (-0.6, 0.5, 0.4), W.BLUE), ((60, 760, 360), (0.8, -0.3, 0.4), MAT)):
        q, g = np.array(q, float), W.unit(g)                                 # the socks
        u, v = W.tangent_pair(g)
        for i in range(6):
            bend = max(0, i - 2)
            c = q + g * 30 * min(i, 3) + u * 32 * bend
            ax = W.unit(g if i < 3 else u + g * 0.3)
            a, b = W.tangent_pair(ax)
            for j in range(5):
                h = math.tau * j / 5
                p = c + (a * math.cos(h) + b * math.sin(h)) * (24 if i < 5 else 14)
                if ok(p):
                    w.part = "sock"
                    w.plate(p, a * math.cos(h) + b * math.sin(h), ax, (27, 10, 28), W.BLUE if i in (0, 5) and col != W.BLUE else NET if i in (0, 5) else col)
    rng = np.random.default_rng(SEED)
    for i in range(420):                                                     # the lawn, paler where it never gets any sun
        r, f = 47 * math.sqrt(i), i * 2.39996
        p = np.array([r * math.cos(f), -800 + 0.00009 * r * r - 60, r * math.sin(f)])
        if ok(p, 650):
            shade = r < 520
            g = W.unit(UP + rng.normal(size=3) * 0.35)
            w.part = "lawn"
            w.plate(p, UP, [math.cos(f), 0, math.sin(f)], (66, 7, 66), W.BLUE if shade else NET)
            if not shade and i % 2:
                w.part = "grass"
                w.plate(p + g * 44, W.tangent_pair(g)[0], g, (12, 9, 62), NET)
    c = np.array([210.0, -760.0, -160.0])                                    # the ball that was lost
    for d in W.fibonacci(30):
        if ok(c + d * 78):
            w.part = "ball"
            w.plate(c + d * 78, d, W.tangent_pair(d)[0], (43, 12, 43), W.BLUE if abs(d[1]) < 0.25 else SPRING)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "mat", "spring", "frame", "pole", "leg", "sock", "ball", "net", "lawn", "grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


_d = rd(1.47)
SHOTS = {
    "whole": eye(_d * 1010 + N * 470, N * -90, 116),
    "springs": eye(_d * 900 - N * 330 + rd(3.0) * 300, N * -60 + rd(3.0) * 300, 106),
    "under": eye(rd(4.2) * 860 - N * 620, N * -200, 110),
    "above": eye(N * 1090 + _d * 130, [0, 0, 0], 114),
}
PARTS = {"nucleus": "Teacups", "membrane": "Hurdles", "cytoplasm": ("Playroom", "globes"), "sky": "Tallclocks"}
FLORA = [
    {"species": "Hibiscus", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 2), ("Starling", "Space", 4), ("Hare", "Time", 4), ("Beetle", "Charge", 4))]
HIVES = []
