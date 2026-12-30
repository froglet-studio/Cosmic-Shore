"""One hydra, eight times over. It walks by turning somersaults, and here is a whole one, set round a ring of water weed like the frames of a film:
it stands, leans, reaches, bends down to hold on with its arms, lets go with its foot, stands on its head, brings the foot over, and rises. The
last frame leads into the first. It is a hollow animal, so each frame is also a tunnel, open at the mouth.
"""
import math

import numpy as np

import bodies as B
import detail as D
import ground as G
import world as W

KEY = "somersault"
SEED = 1744
NAME = "Somersault"
DESCRIPTION = "One hydra, shown eight times, turning a single somersault round the core. Fly the ring in its direction and it moves, frame by frame. It is hollow, so dive in at any mouth and ride the bend, then weave out through its arms."
PARTS = {"nucleus": "Octopus", "membrane": "Bigtent", "cytoplasm": ("Jelly", "even"), "sky": "Lookouts"}
ORIGIN = {
    "maker": "one hydra walking round a stem, and the ring of weed it walks on",
    "today": "the world lays all eight moments, and the small drifters it hunts live among its arms",
    "needs": "a creature that walks by somersaults, so the ring can hold one live animal that steps through all eight",
}
BODY, ARMS, WEED = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
AXIS = W.unit([-0.42, 0.86, 0.29])
_X, _Y = W.tangent_pair(AXIS)
RING, STEM = 508.0, 46.0                                     # the ring of weed, and how thick its stem is
FLOOR = RING + STEM + 14
FRAMES = 8
out = lambda a: _X * math.cos(a) + _Y * math.sin(a)

# Each frame: the middle line of the body from its foot to its mouth, as (steps forward, height), then how far the arms spread and
# which way they reach: 1 away from the mouth's own direction, -1 swept back along the body.
POSES = (
    ([(0, 0), (4, 130), (-6, 270), (0, 400)], 0.95, 0.10),
    ([(0, 0), (-10, 150), (40, 290), (170, 370)], 0.80, 0.35),
    ([(0, 0), (-20, 190), (90, 330), (265, 300)], 0.60, 0.65),
    ([(0, 0), (-10, 220), (120, 350), (270, 250), (285, 95)], 0.95, 0.20),
    ([(-150, 150), (-90, 300), (30, 340), (85, 220), (80, 95)], 0.95, 0.20),
    ([(12, 420), (-8, 310), (8, 200), (0, 95)], 1.05, 0.15),
    ([(190, 160), (150, 310), (40, 345), (-10, 220), (0, 95)], 0.95, 0.20),
    ([(150, 0), (170, 170), (120, 300), (-10, 355)], 0.75, 0.40),
)


def place(a0, forward, high, side=0.0):
    """A point in frame a0: so far forward round the ring, so high above the weed, so far to the side."""
    a = a0 + forward * 1.12 / FLOOR
    return out(a) * (FLOOR + high * 1.22) + AXIS * side


def arm(w, root, first, then, long, k, tip_up):
    """One arm: it leaves along `first`, bends to `then`, tapers, and carries rings of stings like beads."""
    P = [root]
    n = max(8, int(long / 24))
    p = np.array(root, float)
    s = W.unit(np.cross(first, then) + 1e-6 * AXIS)
    for i in range(n):
        t = i / (n - 1)
        d = W.unit(first * (1 - t) ** 1.4 + then * (0.25 + t) + tip_up * 0.55 * t * t + s * 0.32 * math.sin(5.2 * t + 1.9 * k))
        q = p + d * long / n
        r = np.linalg.norm(q)
        if r > 1150:
            q = q * (1150 / r)
        if r < 520:
            q = q * (520 / r)
        p = q
        P.append(p)
    w.part = "arm"
    w.rod(P, 32, 25, 25, lambda i, m: W.BLUE if i % 3 == 2 else ARMS, normal=lambda p: p, taper=lambda t: 1.15 - 0.65 * t)
    w.part = "sting"
    L = W.resample(np.array(P), 50)
    for i in range(1, len(L) - 1):
        go = W.unit(L[i + 1] - L[i - 1])
        x, y = W.tangent_pair(go)
        for j in range(4):
            b = j * math.tau / 4 + 0.8 * i
            o = x * math.cos(b) + y * math.sin(b)
            w.plate(L[i] + o * (31 - 13 * i / len(L)), np.cross(o, go), o, (8, 7, 17), ARMS)


def hydra(w, k):
    a0 = k * math.tau / FRAMES
    pts, spread, reach = POSES[k]
    P = B.bezier([place(a0, f, h) for f, h in pts], 70) if len(pts) < 5 else G.smooth(np.array([place(a0, f, h) for f, h in pts]), 70)
    size = lambda t: 50 + 44 * min(1.0, 2.6 * t) ** 1.5 + 9 * math.sin(math.pi * t) - 14 * max(0, t - 0.86) / 0.14
    ref = AXIS
    w.part = "body"
    G.loft(w, P, [size(t) for t in np.linspace(0, 1, 70)], lambda i, j, m, n: W.BLUE if i % 5 == 4 else BODY, step=25, thick=7, count=15, ref=ref,
           skip=lambda i, j, m, n: i % 5 != 4 and (j + 2 * i) % 15 in (0, 1))
    foot, down = P[0], W.unit(P[0] - P[4])
    w.part = "foot"
    x, y = W.tangent_pair(down)
    for j in range(12):
        b = j * math.tau / 12
        o = x * math.cos(b) + y * math.sin(b)
        w.plate(foot + o * 48 + down * 4, down, o, (25, 9, 34), W.BLUE if j % 3 == 0 else BODY)
    mouth, go = P[-1], W.unit(P[-1] - P[-4])
    x = AXIS
    y = W.unit(np.cross(go, x))
    x = np.cross(y, go)
    w.part = "lip"
    for j in range(14):                                          # a cone of lips, open in the middle
        b = (j + 0.5) * math.tau / 14
        o = x * math.cos(b) + y * math.sin(b)
        w.plate(mouth + go * 22 + o * 74, W.unit(o + go * 0.6), W.unit(go - o * 0.5), (28, 8, 48), W.BLUE if j % 2 else BODY)
    grip = 3 <= k <= 6                                            # holding on: the arms lie along the weed
    for j in range(7):
        b = (j + 0.25) * math.tau / 7
        o = x * math.cos(b) + y * math.sin(b)
        root = mouth - go * 16 + o * 92
        first = W.unit(o + go * reach)
        up = W.unit(root)
        if grip:
            side = W.unit(o - up * float(o @ up))
            arm(w, root, first, W.unit(side - up * 0.10), 310 + 40 * math.sin(3 * j + k), j, up * 0.5)
        else:
            arm(w, root, first, W.unit(o * spread + go * (reach - 0.15) - up * 0.25), 410 + 60 * math.sin(3 * j + k), j, up * 0.2)
    if k in (0, 5):                                               # young ones, budding from its side
        for t, s in ((0.42, 1), (0.30, -1)):
            i = int(t * 69)
            bud(w, P[i] + AXIS * s * size(t), W.unit(AXIS * s + W.unit(P[i]) * 0.45), 150 if s > 0 else 105)
    w.sow(P[35] + AXIS * 120, AXIS, W.WATER)


def bud(w, root, go, long):
    w.part = "young"
    path = [root + go * long * t for t in np.linspace(0, 1, 10)]
    G.loft(w, np.array(path), [24 + 14 * math.sin(math.pi * min(1, t + 0.15)) for t in np.linspace(0, 1, 10)], lambda i, j, m, n: W.BLUE if i % 3 == 2 else BODY, step=19, thick=7, count=8, ref=W.unit(np.cross(go, root)))
    x, y = W.tangent_pair(go)
    for j in range(6):
        o = x * math.cos(j * math.tau / 6) + y * math.sin(j * math.tau / 6)
        tip = root + go * long
        w.rod([tip + o * 34 * math.sin(1.6 * t) * 2.2 + go * (10 + 95 * t - 40 * t * t) for t in np.linspace(0, 1, 6)], 11, 9, 22, ARMS, normal=o, taper=lambda t: 1.2 - 0.6 * t)


def weed(w):
    """The ring it walks on, and long blades from the ring to both sides that close over the core like two cages."""
    w.part = "stem"
    P = np.array([out(a) * RING + AXIS * 16 * math.sin(4 * a) for a in np.linspace(0, math.tau, 150)])
    G.loft(w, P, [STEM + 5 * math.cos(16 * t * math.tau) for t in np.linspace(0, 1, 150)], lambda i, j, m, n: W.BLUE if i % 9 == 0 else WEED, step=38, thick=7, count=9, ref=AXIS,
           skip=lambda i, j, m, n: i % 9 and (j + i // 3) % 11 == 0)
    rng = np.random.default_rng(SEED)
    for k in range(18):
        s = 1 if k % 2 == 0 else -1
        a = k * math.tau / 18
        turn = 0.75 + 0.20 * math.sin(2.2 * k)
        far = 0.62 + 0.16 * math.sin(1.7 * k + 1)
        line = []
        for t in np.linspace(0, 1, 34):
            lat = s * (0.10 + far * t)
            b = a + turn * t * t
            r = 530 + 330 * t ** 1.25 + 34 * math.sin(6 * t + k)
            line.append((out(b) * math.cos(lat) + AXIS * math.sin(lat)) * min(r, 1120))
        L = W.resample(np.array(line), 35)
        n = len(L) - 1
        w.part = "blade"
        for i in range(n):
            t = i / n
            go, c = W.unit(L[i + 1] - L[i]), (L[i] + L[i + 1]) / 2
            u = W.unit(W.unit(c) - go * float(W.unit(c) @ go))
            side = np.cross(go, u)
            q = 0.8 * math.sin(3 * t + k)                         # the blade twists as it goes
            f, g = side * math.cos(q) + u * math.sin(q), u * math.cos(q) - side * math.sin(q)
            wide = 46 * (1 - t) ** 0.6 + 8
            for m in (-1, 1):
                w.plate(c + f * m * (wide / 4 + 5), g, go, (wide / 2, 5, 32), WEED)
                if i % 2 == 0:
                    w.plate(c + f * m * (wide / 2 + 12), g, W.unit(go + f * m * 1.1), (5, 5, 21), WEED)
            w.plate(c, g, go, (7, 13, 33), W.BLUE)
        i = int(rng.integers(6, max(7, n - 4)))
        w.sow(L[i] + W.unit(L[i]) * 26, W.unit(L[i]), (W.BED, W.LEDGE)[k % 2])


def catch(w):
    """What it hunts, drifting between the frames, and a floor of green cells on the core."""
    w.part = "floor"
    pts = W.fibonacci(300)
    for i, d in enumerate(pts):
        if i % 4 == 0:
            continue
        w.plate(d * 442, d, W.tangent_pair(d)[0], (34, 6, 34), W.BLUE if i % 5 == 0 else WEED if d @ AXIS > 0 else ARMS)
    for k, d in enumerate(W.fibonacci(48)):
        w.sow(d * 428, d, (W.CLIMB, W.BASKET)[k % 2])
    rng = np.random.default_rng(SEED + 1)
    room = D.Room(w)
    w.part = "prey"
    n = 0
    for _ in range(5000):
        d = W.unit(rng.normal(size=3))
        c = d * rng.uniform(640, 1120)
        if not room.free(c, 62):
            continue
        go = W.unit(rng.normal(size=3))
        x, y = W.tangent_pair(go)
        for i, f in enumerate(W.fibonacci(16)):
            w.plate(c + (x * f[0] * 0.75 + y * f[1] + go * f[2] * 1.5) * 19, W.unit(x * f[0] / 0.75 + y * f[1] + go * f[2] / 1.5), go + 1e-3 * x, (12, 5, 17), W.BLUE if i % 4 == 0 else WEED)
        for s in (-1, 1):
            w.rod([c + go * 24 + y * s * 40 * t + go * (12 * t - 34 * t * t) for t in np.linspace(0, 1, 5)], 5, 5, 19, W.BLUE, normal=x)
            w.plate(c - go * 44 + y * s * 8, x, W.unit(-go + y * s * 0.35), (5, 5, 30), W.BLUE)
        room.see()
        n += 1
        if n >= 44:
            break


def build(w):
    weed(w)
    for k in range(FRAMES):
        hydra(w, k)
    catch(w)
    B.plots(w, W.LEDGE, 8, parts=("blade",))


_n = lambda v: [int(round(x)) for x in v]
SHOTS = {
    "whole": {"pos": _n(W.unit(AXIS * 0.995 + out(2.4) * 0.10) * 1172), "target": [0, 0, 0], "fov": 104},
    "standing": {"pos": _n(place(0.0, -60, 330, 640)), "target": _n(place(0.0, 40, 200, 0)), "fov": 100},
    "headstand": {"pos": _n(place(5 * math.tau / 8, 60, 330, -640)), "target": _n(place(5 * math.tau / 8, 0, 200, 0)), "fov": 100},
    "ring": {"pos": _n(out(0.35) * 1165 + AXIS * 60), "target": _n(out(1.5) * 560), "fov": 104},
}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.8},
    {"species": "Tendril", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Radiolarian", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Frogspawn", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.8},
    {"species": "Anemone", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Mass"), ("Copepod", "Charge"), ("Salp", "Time"), ("Glasscud", "Space"), ("Spore", "Space"))]
HIVES = []
