"""It is a ship and you do not want to know what it is made of.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "trimthembeforeyougo"
SEED = 3334
NAME = "Everybody Has Given Them Ten"
DESCRIPTION = "It is not finished yet. That is the good news. And it is going to be the biggest one there has ever been, and it is for the end of everything, and the giants are coming on it. And there was a lot of wood, and they did not use any. And they are little and they are all the same shape, and they go on like tiles, and each one is about as big as your fingernail. And that is because. So when somebody dies, you have got to do their nails first. You have to cut them right down. Because if you forget then they get them. And that is another ten. And twenty if they get his shoes off. So your gran would do it, and she would count, and she would put them in the fire and stop there until they had gone. And they are up to the top row now. And there is a giant for steering it, and he has got his hand on the thing already. And then the sea is going to come up over everywhere, and it will float. And the wolf will be off his lead. And the snake will come up on the beach. And a cockerel will go, and it will be a red one, and that is how you will know. And it is only waiting for the last few. So it is up to you. It is not very often that you can put off the end of the world with some scissors."
SUBJECT = "Naglfar, the ship made from dead men's untrimmed fingernails that will sail at Ragnarok in Norse myth, steered by the giant Hrym, with Fenrir the wolf, the Midgard serpent and the red cockerel"
ORIGIN = {
    "maker": "somebody very patient",
    "today": "there are only a few to go",
    "needs": "a pair of scissors",
}
NAIL, GIANT, SNAKE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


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
    """A thick thing with a bend in it. bands says what colour it is, by how far along and which plate round."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


def sit(w, c, f, dom, k, arms, part, face=True):
    """Somebody sitting down, legs over the edge. c is the seat."""
    f = W.unit(np.array(f, float))
    s = np.cross(UP, f)
    w.part = part
    T.limb(w, [c + UP * 12 * k, c + UP * 46 * k, c + UP * 84 * k], 27 * k, dom, 20 * k)
    for j, e in enumerate((-1, 1)):
        T.limb(w, [c + s * 15 * k * e + UP * 12 * k, c + (s * 17 * e + f * 58) * k + UP * 12 * k, c + (s * 18 * e + f * 66) * k - UP * 52 * k], 13 * k, dom, 19 * k)
        x, y = arms[j]
        T.limb(w, [c + (s * 30 * e + UP * 78) * k, c + (s * 44 * e + f * 26 * x + UP * (62 + 34 * y)) * k, c + (s * 44 * e + f * 66 * x + UP * (76 + 66 * y)) * k], 10 * k, dom, 18 * k)
    hd = c + UP * 124 * k + f * 3 * k
    for q in W.fibonacci(34):
        w.plate(hd + q * 29 * k, q, W.tangent_pair(q)[0], (17 * k, 11, 17 * k), W.BLUE if q @ f > 0.2 else dom)
    for e in (-1, 1):
        w.plate(hd + (f * 31 + s * 11 * e + UP * 5) * k + f * 6, f, s, (9 * k, 11, 9 * k), dom)
    return hd


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)

    def ball(c, R, dom, part, s=42, th=13, col=None, keep=None):
        R = np.array(R if hasattr(R, "__len__") else (R, R, R), float)
        for q in W.fibonacci(max(8, int(12.6 * (R.mean() / s) ** 2))):
            if keep is None or keep(q):
                fill(w, c + q * R, q / R, W.tangent_pair(W.unit(q / R))[0], (s * 0.94, th, s * 0.94), col(q) if col else dom, part, 446, 1130)

    def rod(a, b, size, dom, part, step=44, band=0):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        k = max(1, round(L / step))
        n = Z if abs(d[2]) < 0.8 else UP
        for i in range(k):
            fill(w, a + d * L * (i + 0.5) / k, n, d, (size, size, L / k * 0.92), W.BLUE if band and i % band == band - 1 else dom, part, 446, 1130)

    def disc(c, n, R, dom, part, s=46, th=11, col=None):
        n = W.unit(np.array(n, float))
        a, b = W.tangent_pair(n)
        m = max(1, round(R / s))
        for h in range(m + 1):
            rr = R * h / m
            k = max(1, round(math.tau * rr / s))
            for i in range(k):
                v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
                fill(w, c + v * rr, n, np.cross(n, v) if h else a, (s * 0.92, th, math.tau * rr / k * 0.92 if h else s), col(h / m) if col else dom, part, 446, 1130)
    half = lambda t: 500 * max(0.02, 1 - abs(t) ** 2.8) ** 0.6                 # each one is about as big as your fingernail
    nl = 0
    for r in range(8):
        th = 0.16 + 0.205 * r
        for i in range(-13 + r // 3, 14 - r // 3):
            for g in (-1, 1):
                t = (i + 0.5 * (r % 2)) / 13.6; b = half(t); lift = 330 * abs(t) ** 3
                p = P(t * 940, -340 - 420 * math.sin(th) + lift, g * b * math.cos(th * 0.92) - 20)
                if not 470 < np.linalg.norm(p) < 1085: continue
                n = W.unit(P(0.9 * t * abs(t), -math.sin(th) * 0.9 - 0.12, g * math.cos(th))); al = W.unit(P(1, 0.8 * t * abs(t), -g * 0.55 * t * abs(t))); al = W.unit(al - n * (al @ n)); dn = np.cross(n, al); dn = dn if dn[1] < 0 else -dn
                c = NAIL if (i * 2 + r) % 7 else SNAKE; nl += 1
                fill(w, p + n * 10, n + dn * 0.25, dn, (60, 16, 50), c, "they go on like tiles", 446, 1130); fill(w, p + n * 16 + dn * 36, n + dn * 0.4, al, (17, 16, 46), W.BLUE, "they go on like tiles", 446, 1130)
    for i in range(-11, 12): t = i / 13.6; b = half(t); [fill(w, P(t * 940, -320 + 330 * abs(t) ** 3, g * (b + 6) - 20), P(0, 0.3, g), X, (34, 34, 66), W.BLUE if i % 4 == 0 else GIANT, "they are up to the top row now", 446, 1130) for g in (-1, 1)]
    for g in (-1, 1):
        nk = [P(g * 860, -150, -20), P(g * 960, 20, -20), P(g * 940, 190, -20), P(g * 850, 290, -20 - 30 * g)] if g < 0 else [P(860, -150, -20), P(950, 0, -20), P(960, 150, -20)]
        tube(w, nk, [50, 46, 42, 48][:len(nk)], NAIL, "it is going to be the biggest one", 10, 44, lambda t, k: W.BLUE if k % 3 == 0 else NAIL)
    hd = P(-770, 310, -80); ball(hd, (92, 60, 58), NAIL, "it is going to be the biggest one", 30, 14); [fill(w, hd + P(-20 + 0 * q, 20, q * 58), Z * q, X, (26, 14, 30), SNAKE, "it is going to be the biggest one", 446, 1130) for q in (-1, 1)]; [fill(w, hd + P(100 + 26 * m, -22 - 6 * m, q * 22), Z, P(1, -0.2, 0), (24 - 6 * m, 14, 28), W.BLUE, "it is going to be the biggest one", 446, 1130) for m in range(3) for q in (-1, 1)]
    c = P(690, -260, -160); man(w, c, UP, P(-0.8, 0, -0.55), GIANT, 3.0, ((1.0, 0.9), (0.9, 0.2)), part="there is a giant for steering it")
    for m in range(4): [fill(w, c + UP * (182 * 3 - 60 - 40 * m) + W.unit(P(-0.8, 0, -0.55)) * (92 - 4 * m) + W.unit(P(-0.55, 0, 0.8)) * q * 34, P(-0.8, 0, -0.55), UP, (31, 18, 40), W.BLUE if (m + q) % 2 else SNAKE, "there is a giant for steering it", 446, 1130) for q in (-1, 0, 1)]
    rod(P(600, 70, -380), P(820, -640, -480), 24, SNAKE, "he has got his hand on the thing already", 50, 4); [fill(w, P(810 + 12 * q, -660 - 56 * m, -480), -Z, UP, (50, 18, 52), W.BLUE if m == 2 else SNAKE, "he has got his hand on the thing already", 446, 1130) for m in range(3) for q in (-1, 1)]
    sn = [P(-900, -560, -140), P(-760, -770, -330), P(-520, -860, -480), P(-260, -760, -640), P(-20, -830, -640), P(240, -900, -520), P(500, -810, -520), P(700, -700, -440)]      # and the snake will come up on the beach
    tube(w, sn, [24, 52, 66, 74, 74, 70, 60, 50], SNAKE, "and the snake will come up on the beach", 13, 44, lambda t, k: W.BLUE if k % 4 == 0 else SNAKE)
    h1 = P(760, -600, -500); ball(h1, (70, 50, 62), SNAKE, "and the snake will come up on the beach", 26, 13); [fill(w, h1 + P(-30, 40, 34 * q - 0), P(-0.3, 0.6, q), X, (20, 14, 24), NAIL, "and the snake will come up on the beach", 446, 1130) for q in (-1, 1)]
    sc = P(-250, -500, -780)                                                  # you can put it off with some scissors
    for g in (-1, 1):
        d = W.unit(P(0.30 * g, 1, 0.1)); s = P(1, 0, 0); [fill(w, sc + d * (30 + 48 * m), -Z, d, (34 - 5 * m, 20, 46), W.BLUE, "with some scissors", 446, 1130) for m in range(5)]
        lo = sc - d * 120 - X * g * 16; [fill(w, lo + P(math.cos(b) * 50, math.sin(b) * 64, 0), P(math.cos(b), math.sin(b), 0), P(-math.sin(b) * 50, math.cos(b) * 64, 0), (22, 18, 32), GIANT, "with some scissors", 446, 1130) for b in [math.tau * i / 11 for i in range(11)]]
    fill(w, sc - Z * 20, -Z, UP, (30, 22, 30), SNAKE, "with some scissors", 446, 1130)
    wf = P(250, -690, -720); beast(w, wf - UP * 60, UP, P(-0.9, 0, -0.3), GIANT, 1.2, 80, (52, 40), 30, 52, ((-40, 10), (-60, 20)), None, None, "the wolf will be off his lead")
    ck = hd + P(-60, 90, 0); ball(ck + UP * 20, (40, 32, 28), SNAKE, "a cockerel will go", 18, 11); [fill(w, ck + P(34, 62 + 0 * m, 0) + P(math.cos(b), math.sin(b), 0) * 20, Z, P(math.cos(b), math.sin(b), 0), (18, 12, 22), NAIL, "a cockerel will go", 446, 1130) for m in (0,) for b in (0.3, 1.2, 2.1)]; [fill(w, ck + P(-44 - 14 * m, 40 + 24 * m, 0), Z, P(-0.5, 1, 0), (24, 12, 34), SNAKE if m % 2 else W.BLUE, "a cockerel will go", 446, 1130) for m in range(3)]
    for i in range(90): a = i * W.GOLDEN; r = 800 * math.sqrt((i + 0.5) / 90); p = P(math.cos(a) * r, -930 + 16 * math.sin(i), math.sin(a) * r * 0.8); fill(w, p, UP + P(0.3 * math.sin(i * 1.7), 0, 0.2 * math.cos(i)), X, (96, 22, 96), W.BLUE if i % 4 == 0 else GIANT, "the sea is going to come up", 446, 1130) if np.linalg.norm(p) < 1112 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "with some scissors", "a cockerel will go", "the wolf will be off his lead", "there is a giant for steering it", "limb", "he has got his hand on the thing already")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tiles": eye([-300, -260, -1420], [-60, -480, 0], 66),
    "giant": eye([1040, 300, -1140], [440, 60, 0], 82),
    "prow": eye([-1100, 420, -960], [-460, 0, 0], 82),
}
PARTS = {"nucleus": "Mindyourback", "membrane": "Seaserpent", "cytoplasm": ("Shaving", "even"), "sky": "Hornsforeverything"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Scallop", "Charge", 4), ("CoconutCrab", "Time", 4), ("Angelfish", "Space", 3), ("Starfish", "Mass", 3), ("Parthenope", "Mass", 4))]
HIVES = []
