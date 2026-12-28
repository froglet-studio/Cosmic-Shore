"""A worm in the soil, and a fungus that ropes them.

The fungus is only thread, too thin to see, and most of the time it lives on dead wood. But when there are worms about it ties itself into loops, each made
of three cells on a short stalk, and waits. A worm goes through one as it would go through any gap. The three cells feel it, and in a tenth of a second they
swell to three times their size. After that it is a race the worm has never won, although it will leave wearing the rope if it is strong enough.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "lasso"
SEED = 1109
NAME = "One Size Fits All"
DESCRIPTION = "Threads of fungus in the soil, tied into loops, and a worm that has just put its head through one. Every open loop is a hoop to fly through. Follow the thread from one to the next, dive in at the worm's mouth and out at any gap in its side. Two loops have already gone off, and you can see how much they swell."
ORIGIN = {
    "maker": "a fungus short of nitrogen",
    "today": "it is laid whole, a tenth of a second after the first loop went off",
    "needs": "a plant that ties loops in the way of passing creatures, and shuts one when something goes through",
}
THREAD, WORM, LOOP = W.TEAMS
AX = W.unit([0.42, 0.22, 0.88])
X, Y = W.tangent_pair(AX)
GIRTH = 98.0


def crawl(t):
    """A worm swims by bending: one wave after another, all the way down it."""
    a = 0.35 + 4.75 * t
    b = 0.50 * math.sin(3.05 * a + 0.4)
    r = 745 + 75 * math.sin(2.1 * a)
    return ((X * math.cos(a) + Y * math.sin(a)) * math.cos(b) + AX * math.sin(b)) * r


BODY = W.resample(np.array([crawl(t) for t in np.linspace(0, 1, 400)]), 46)
CAUGHT = (int(len(BODY) * 0.135), int(len(BODY) * 0.60))


HEAD = W.unit(BODY[CAUGHT[0]])
GO = W.unit(BODY[2] - BODY[CAUGHT[0]])
LENS = W.unit(HEAD + 0.34 * AX + 0.20 * GO)                               # where the main picture is taken from


def thick(i):
    """Blunt at the head, drawn to a hair at the tail, and nipped where a loop has it."""
    t = i / (len(BODY) - 1)
    g = GIRTH * min(1, 0.55 + 7 * t) * min(1, (1.03 - t) / 0.34) ** 0.8
    for c in CAUGHT:
        g *= 1 - 0.36 * math.exp(-((i - c) / 1.7) ** 2)
        g *= 1 + 0.14 * math.exp(-((abs(i - c) - 4.5) / 1.8) ** 2)
    return g


def tube(w, P, radius, n, dom, thick_=11, share=0.86, twist=0.0, close=False, bulge=None):
    """A skin of plates round a line. `radius` may be a function of the way along, 0 to 1."""
    P = np.asarray(P, float)
    m = len(P)
    T = [W.unit((P[(i + 1) % m] - P[(i - 1) % m]) if close else P[min(i + 1, m - 1)] - P[max(i - 1, 0)]) for i in range(m)]
    x = W.tangent_pair(T[0])[0]
    for i in range(m if close else m - 1):
        c = (P[i] + P[(i + 1) % m]) / 2
        step = np.linalg.norm(P[(i + 1) % m] - P[i])
        u = W.unit(P[(i + 1) % m] - P[i])
        x = W.unit(x - u * (x @ u))
        y = np.cross(u, x)
        r = radius(i / max(m - 1, 1)) if callable(radius) else radius
        for k in range(n):
            a = math.tau * k / n + twist * i
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(c + o * r, o, u, (2 * r * math.tan(math.pi / n) * share, thick_, step * 0.92), dom)


def noose(w, c, axis, root, wide, fat, swollen=False):
    """Three cells in a ring, on a stalk of two more, tied to the thread at `root`."""
    down = W.unit((root - c) - axis * ((root - c) @ axis))
    side = np.cross(axis, down)
    w.part = "swollen" if swollen else "loop"
    for g in range(3):
        a0 = math.tau * (g + 0.5) / 3
        S = np.linspace(-0.93, 0.93, 9 if not swollen else 8) * math.pi / 3
        P = [c + (down * math.cos(a0 + s) + side * math.sin(a0 + s)) * wide for s in S]
        tube(w, P, lambda t: fat * (0.62 + 0.38 * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.7), 6, LOOP, thick_=12)
    w.part = "joint"
    for g in range(3):
        a0 = math.tau * g / 3
        o = down * math.cos(a0) + side * math.sin(a0)
        w.ring(c + o * wide, -down * math.sin(a0) + side * math.cos(a0), fat * 0.72, 11, 13, 9, W.BLUE, fill=0.95)
    w.part = "stalk"
    foot = c + down * (wide + fat)
    if np.linalg.norm(root - foot) > 40:
        tube(w, W.resample(np.array([foot, root]), 33), 24, 6, LOOP, thick_=11)


def build(w):
    # where the worm is, and the open loops well clear of it
    far = lambda p: np.linalg.norm(BODY - p, axis=1).min()
    seats = []
    for j, r in enumerate((905, 640, 960, 610)):
        for d in W.fibonacci(80 + 7 * j):
            p = d * r
            if far(p) > 330 and all(np.linalg.norm(p - q) > 465 for q in seats) and len(seats) < 15 and not (r > 800 and d @ LENS > 0.80):
                seats.append(p)
    # order them so that the thread runs from each to the nearest
    order, left = [seats[0]], seats[1:]
    while left:
        k = min(range(len(left)), key=lambda i: np.linalg.norm(left[i] - order[-1]))
        order.append(left.pop(k))
    # the worm: a hoop at a time, with a way out between bands wherever it bends
    w.part = "worm"
    x = W.tangent_pair(W.unit(BODY[1] - BODY[0]))[0]
    for i in range(1, len(BODY) - 1):
        u = W.unit(BODY[i + 1] - BODY[i - 1])
        x = W.unit(x - u * (x @ u))
        y = np.cross(u, x)
        g = thick(i)
        n = 12 if g > 60 else 8 if g > 26 else 5
        gate = i % 11 in (7, 8) and min(abs(i - c) for c in CAUGHT) > 3
        w.part = "worm"
        for k in range(n):
            if gate and k % 6 != 0:
                continue
            a = math.tau * k / n
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(BODY[i] + o * g, o, u, (2 * g * math.tan(math.pi / n) * 0.88, 13, 40), W.BLUE if k % 6 == 0 and n == 12 else WORM)
        if i % 11 in (6, 9) and g > 40 and min(abs(i - c) for c in CAUGHT) > 3:
            w.part = "band"
            w.ring(BODY[i] + u * (23 if i % 11 == 6 else -23), u, g + 9, 8, 14, 22, W.BLUE, fill=0.95)
    # its mouth: six lips
    w.part = "lips"
    u = W.unit(BODY[0] - BODY[2])
    x, y = W.tangent_pair(u)
    for k in range(6):
        a = math.tau * k / 6
        o = x * math.cos(a) + y * math.sin(a)
        for s in range(3):
            w.plate(BODY[1] + u * (30 + 24 * s) + o * (62 - 3 * s - 5 * s * s), W.unit(o + u * 0.25 * s), u, (46 - 9 * s, 15, 24), WORM)
    # the loops that went off, and the ones still waiting
    ends = []
    for c in CAUGHT:
        t = W.unit(BODY[c + 1] - BODY[c - 1])
        out = W.unit(BODY[c] - t * (BODY[c] @ t))
        root = BODY[c] + out * 262
        root *= min(1, 1120 / np.linalg.norm(root))
        noose(w, BODY[c], t, root, 124, 58, True)
        ends.append(root)
    roots = []
    for i, p in enumerate(order):
        d = W.unit(p)
        nxt = order[(i + 1) % len(order)]
        go = W.unit((nxt - p) - d * ((nxt - p) @ d))
        out = 1 if np.linalg.norm(p) > 760 else -1
        root = p + d * out * 205 if np.linalg.norm(p + d * out * 205) > 455 else d * 455
        root = W.unit(root) * min(np.linalg.norm(root), 1125)
        noose(w, p, go, root, 128, 29)
        roots.append(root)
    # the thread, cell after cell, from root to root, keeping off the worm and out of the loops
    chain = list(roots)
    for e in ends:
        k = min(range(len(chain)), key=lambda i: np.linalg.norm(chain[i] - e))
        chain.insert(k + 1, e)
    w.part = "thread"
    lines = []
    for i in range(len(chain)):
        a, b = chain[i], chain[(i + 1) % len(chain)]
        lines.append((a, b))
    for i, a in enumerate(roots):                                              # and side threads, off to the wall
        q = W.unit(W.unit(a) + 0.55 * W.tangent_pair(a)[i % 2] * (1 if i % 3 else -1)) * 1140
        lines.append((a, q))
    for i, (a, b) in enumerate(lines):
        da, db, ra, rb = W.unit(a), W.unit(b), np.linalg.norm(a), np.linalg.norm(b)
        side = np.cross(da, db)
        ang = math.acos(max(-1, min(1, float(da @ db))))
        if ang < 0.05:
            continue
        P = []
        for t in np.linspace(0, 1, 40):
            q = W.unit((math.sin((1 - t) * ang) * da + math.sin(t * ang) * db) / math.sin(ang) + side * 0.12 * math.sin(math.tau * t) + side * 0.07 * math.sin(3 * math.pi * t + i))
            P.append(q * (ra + (rb - ra) * t))
        P = np.array(P)
        for _ in range(30):
            for j in range(1, 39):
                near = BODY[np.argmin(np.linalg.norm(BODY - P[j], axis=1))]
                gap = np.linalg.norm(P[j] - near)
                if gap < 190:
                    P[j] = P[j] + (P[j] - near) / max(gap, 1) * (190 - gap) * 0.5
                rr = np.linalg.norm(P[j])
                P[j] = P[j] / rr * min(max(rr, 455), 1135)
            P[1:-1] = 0.5 * P[1:-1] + 0.25 * (P[:-2] + P[2:])
        P = W.resample(P, 45)
        w.part = "thread"
        slim = 21 if i < len(chain) else 15
        tube(w, P, slim, 5, THREAD, thick_=10, twist=0.12)
        w.part = "wall"
        for j in range(3, len(P) - 2, 5):
            w.ring(P[j], W.unit(P[j + 1] - P[j - 1]), slim + 11, 10, 9, 7, W.BLUE, fill=0.95)
    # at the end of every side thread, its own spores in a bunch, each two cells, one larger than the other
    for i in range(len(roots)):
        a, q = lines[len(chain) + i]
        o = -W.unit(q)
        x, y = W.tangent_pair(o)
        for g in range(8):
            b = W.GOLDEN * g
            lean = 0.25 + 0.95 * (g / 8)
            e = W.unit(o * math.cos(lean) + (x * math.cos(b) + y * math.sin(b)) * math.sin(lean))
            m1, m2 = W.tangent_pair(e)
            for h, (r0, wide_) in enumerate(((52, 13), (76, 19), (104, 20), (128, 12))):
                w.part = "spore"
                for k in range(4):
                    z = math.tau * k / 4 + 0.6 * h
                    v = m1 * math.cos(z) + m2 * math.sin(z)
                    w.plate(q * 0.97 + e * r0 + v * wide_, v, e, (2 * wide_ * 0.80, 9, 23), LOOP if i % 2 else THREAD)
    # crumbs hanging in the threads
    w.part = "crumb"
    for i, d in enumerate(W.fibonacci(110)):
        c = d * (560 + 560 * ((i * 0.618) % 1))
        if far(c) < 175 or min(np.linalg.norm(c - q) for q in order) < 210 or d @ LENS > 0.88:
            continue
        for e in W.fibonacci(6):
            w.plate(c + e * 19, e, W.tangent_pair(e)[0], (22, 10, 22), W.BLUE if i % 3 else THREAD)
    # the soil: crumbs of all sizes round the core, and flakes of old leaf
    w.part = "soil"
    for i, d in enumerate(W.fibonacci(46)):
        big = 48 + 34 * ((i * 0.618) % 1)
        c = d * (448 + big * 0.55)
        for e in W.fibonacci(int(8 + big / 7)):
            q = c + e * big * (1 + 0.12 * math.sin(5 * e[0] + i))
            if np.linalg.norm(q) > 424 and e @ d > -0.3:
                w.plate(q, W.unit(e + 0.12 * W.tangent_pair(e)[0]), W.tangent_pair(e)[1], (big * 0.68, 10, big * 0.68), THREAD if i % 4 == 0 else W.BLUE)
    k = 0
    for i, d in enumerate(W.fibonacci(24)):
        w.sow(d * 520, d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "swollen", "loop", "joint", "lips", "band", "wall")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(LENS * 1168, HEAD * 330, 108, AX),
    "mouth": eye(W.unit(BODY[0] + GO * 260 + HEAD * 420) * 1130, BODY[CAUGHT[0]], 92, AX),
    "back": eye(W.unit(-HEAD + 0.45 * AX) * 1165, HEAD * -200, 104, AX),
    "hoops": eye(W.unit(-HEAD * 0.6 - AX * 0.75 + GO * 0.2) * 1150, AX * -180, 104, GO),
}
PARTS = {"nucleus": "Shewonitatthefair", "membrane": "Potholers", "cytoplasm": ("Toadwood", "knot"), "sky": "Fairyring"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Charge", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Haircap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Time"), ("Tardigrade", "Mass"), ("Centipede", "Charge"), ("Rootvole", "Space"), ("Spore", "Time"))]
HIVES = []
