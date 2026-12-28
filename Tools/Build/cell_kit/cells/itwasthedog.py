"""It is all hooks on that side, and it is all loops on the other side.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasthedog"
SEED = 2970
NAME = "The Dog Came Home Covered in Them"
DESCRIPTION = "He had been up the mountain with the dog, and when they got back the dog was covered in burrs. And you know what they are like. They took ages. Anybody else would have been cross, and he was cross, but then he had a look at one. He had got a microscope. And it was all hooks. It was hundreds of little hooks, and the dog was all loops. So he thought, that is a zip. It took him ten years, nobody would make it for him, and then a man in Lyon did it, on a tiny loom. One side is hooks and one side is loops, and they do not even have to aim. They stick you to the wall with it in space. It sounds like that because they are all letting go, one at a time, very fast."
SUBJECT = "Velcro, hook and loop fastener: George de Mestral, burdock burrs in his dog's fur seen under a microscope in 1941, nylon hooks and loops"
ORIGIN = {
    "maker": "a dog who went up a mountain, and a man who had a look instead of being cross",
    "today": "somebody is pulling it, and they are all letting go one at a time",
    "needs": "a side that is all hooks and a side that is all loops",
}
LOOPS, BURR, HOOKS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
    P = [np.array(p, float) for p in pts]
    q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            q.append((0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), i + t))
    q.append((P[-1], len(P) - 1.0))
    L = [0.0]
    for (a, _), (b, _) in zip(q, q[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = max(1, round(L[-1] / step))
    for k in range(m):
        s = L[-1] * (k + 0.5) / m
        i = min(len(q) - 2, int(np.searchsorted(L, s)) - 1)
        i = max(0, i)
        f = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        p = q[i][0] * (1 - f) + q[i + 1][0] * f
        u = q[i][1] * (1 - f) + q[i + 1][1] * f
        ax = W.unit(q[i + 1][0] - q[i][0])
        r = float(np.interp(u, range(len(radii)), radii))
        x = W.unit(np.cross(ax, np.array([0.35, 0.1, -0.93])))
        y = np.cross(ax, x)
        for e in range(n):
            g = math.tau * (e + 0.5 * (k % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)

FLOOR = -600.0


def tape(u):
    """The top one. It is still stuck down on that side, and it is coming up and over on this one."""
    P = [np.array(p, float) for p in ((-960, -540, 0), (-640, -520, 0), (-330, -510, 0), (60, -540, 0), (470, -430, 0), (720, -110, 0), (740, 260, 0), (520, 590, 0), (150, 720, 0), (-230, 650, 0))]
    i = min(len(P) - 2, int(u))
    f = u - i
    a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)


def build(w):
    for q in W.fibonacci(96):                                                # the burr. There were hundreds of them, all over him
        x, y = W.tangent_pair(q)
        a = W.unit(x * math.cos(q[0] * 9) + y * math.sin(q[0] * 9))
        for m in range(4):
            fill(w, q * (454 + 37.0 * m), np.cross(q, a), q, (22 - 3 * m, 17, 34), BURR, "burr", 430, 1172)
        for m in range(4):                                                   # and every one of them has got a hook on the end
            g = math.pi * (m + 0.5) / 4
            fill(w, q * (596 + 27 * math.sin(g)) + a * 27 * (1 - math.cos(g)), np.cross(q, a), q * math.cos(g) + a * math.sin(g), (13, 13, 20), W.BLUE if m == 3 else BURR, "burr", 430, 1172)
    n = 58
    for i in range(n):                                                       # the side with the hooks
        u = 3.05 + 5.90 * (i + 0.5) / n
        p, t = tape(u), W.unit(tape(u + 0.02) - tape(u - 0.02))
        o = np.cross(Z, t)
        long = np.linalg.norm(tape(u + 2.95 / n) - tape(u - 2.95 / n))
        for j in range(-6, 7):
            fill(w, p + Z * 58.0 * j, o, t, (53, 17, long * 0.92), HOOKS if abs(j) < 6 else W.BLUE, "tape", 455, 1172)
            if j % 2 == i % 2 and abs(j) < 6:
                for m in range(5):
                    g = 0.62 * m
                    fill(w, p + Z * 58.0 * j + o * (18 + 52 * math.sin(g)) + t * 34 * (1 - math.cos(g)), Z, o * math.cos(g) + t * math.sin(g), (12, 13, 28), HOOKS, "hook", 440, 1172)
    for i in range(-16, 17):                                                 # and the side with the loops
        for j in range(-15, 16):
            x, z = 63.0 * i, 63.0 * j
            p = np.array([x, FLOOR - 46, z])
            fill(w, p, UP, X, (59, 9, 59), LOOPS, "ground", 455, 1150)
            if (i + j) % 2 == 0:
                g0 = (i * 0.7549 + j * 0.5698) % 1 * 2.2 - 1.1
                a = np.array([math.cos(g0), 0, math.sin(g0)])
                for m in range(7):
                    g = math.pi * (m + 0.5) / 7
                    fill(w, p + a * 38 * math.cos(g) + UP * (8 + 74 * math.sin(g)), np.cross(a, UP), -a * math.sin(g) * 38 + UP * 74 * math.cos(g), (12, 14, 30), LOOPS if (i * 3 + j) % 5 else W.BLUE, "loops", 455, 1165)
    beast(w, np.array([-700.0, -520.0, -470.0]), UP, np.array([0.75, 0, -0.65]), BURR, 1.75, legs=66, neck=(44, 54), ears=26, nose=36, tail=((-22, 20), (-30, 62)), part="dog")
    for i in range(16):                                                      # he does not mind. He had a very nice walk
        g = i * W.GOLDEN
        p = np.array([-700.0, -520 + 175, -470.0]) + np.array([90 * math.cos(g), 34 + 24 * math.sin(3 * g), 78 * math.sin(g)])
        for q in W.fibonacci(8):
            fill(w, p + q * 14, np.cross(q, UP) + 0.01 * X, q, (7, 7, 20), W.BLUE, "stuck on him", 455, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "dog", "stuck on him", "limb", "burr", "hook", "tape", "loops", "ground")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1165], [0, -40, 0], 114),
    "dog": eye([-420, -260, -1060], [-640, -360, -440], 88),
    "loops": eye([240, -330, -880], [-60, -640, 0], 100),
    "over": eye([-640, 900, -380], [160, 100, 0], 104),
}
PARTS = {"nucleus": "Onceroundtheblock", "membrane": "Fishingvillage", "cytoplasm": ("Burr", "even"), "sky": "Sierra"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Ocotillo", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crane", "Space", 2), ("Butterfly", "Time", 4), ("Beetle", "Time", 3))]
HIVES = []
