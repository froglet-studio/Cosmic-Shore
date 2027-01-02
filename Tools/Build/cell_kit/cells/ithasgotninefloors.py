"""It goes down and round and it is cold at the bottom.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ithasgotninefloors"
SEED = 3248
NAME = "He Had Got a List of Who Was in Which One"
DESCRIPTION = "He was in the middle of his life and he got lost in a wood. And there was a leopard and a lion and a wolf, all in the way. And then there was a man, and he was a poet and he had been dead for ages, and he said, there is another way out, but it is through the bottom. So they went. And it is like a funnel and it goes down in rings. And in every ring there are people who did something. The ones who fell in love go round and round in a wind. The greedy ones have to lie down in the sleet. There are ones pushing rocks, and ones who are trees. And a man rowed them over a river, and a giant picked them up in his hand and put them down at the next bit. And everybody thinks it is hot. And it is, some of it is. But at the very bottom it is a lake and it is frozen. And they climbed down somebody's hairy leg, and half way down it was up. And they came out and there were stars."
SUBJECT = "Dante's Inferno from the Divine Comedy: the funnel of nine circles of hell going down in rings, Dante and Virgil, the whirlwind of lovers, Charon's boat, the wood of the suicides turned to thorn trees and the frozen lake Cocytus at the bottom"
ORIGIN = {
    "maker": "somebody who was very cross with a lot of people",
    "today": "there is still room on most of the floors",
    "needs": "to know which way is up",
}
ROCK, ICE, FIRE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    ys = [560, 430, 300, 170, 40, -100, -250, -410, -580]; rs = [930, 900, 860, 810, 755, 695, 640, 560, 440]
    def op(a, k): return abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < 1.02 - 0.035 * k      # it is cut open so that you can see in
    for k in range(9):                                                       # it is like a funnel and it goes down in rings
        R, y = rs[k], ys[k]; dm = (ROCK, ICE, ROCK, FIRE, ROCK, FIRE, ICE, ROCK, ICE)[k]; n = round(math.tau * R / 78)
        for i in range(n):
            a = math.tau * (i + 0.5 * (k % 2)) / n
            if op(a, k): continue
            v = P(math.cos(a), 0, math.sin(a)); t0 = P(-v[2], 0, v[0])
            for j in range(2): p = v * (R - 36 - 70 * j) + UP * y; fill(w, p, UP, v, (math.tau * (R - 60 * j) / n * 0.93, 17, 67), W.BLUE if (j == 1 and i % 3 == 0) or (i + j) % 11 == 0 else dm, "it is like a funnel and it goes down in rings", 446, 1130) if 480 < np.linalg.norm(p) < 1112 else None
            for j in range(2): p = v * (R + 4) + UP * (y + 40 + 58 * j); fill(w, p, v, UP, (math.tau * R / n * 0.95, 17, 56), W.BLUE if (i * 3 + j + k) % 8 == 0 else dm if j == 0 else ROCK, "it is like a funnel and it goes down in rings", 446, 1130) if np.linalg.norm(p) < 1112 else None
        for i in range(12 - k // 2):                                         # and there are people in every one
            a = -math.pi / 2 + (1.10 - 0.035 * k) + (math.tau - 2.2 + 0.07 * k) * (i + 0.5) / (12 - k // 2); v = P(math.cos(a), 0, math.sin(a)); c = v * (R - 70) + UP * (y + 14)
            if np.linalg.norm(c) < 520 or k == 8: continue
            if k == 3 and i % 2: ball(c + UP * 34, 36, W.BLUE, "there are ones pushing rocks", 20, 13)
            elif k == 5:
                for m in range(4): fill(w, c + UP * 22 * m, -v, UP, (17, 17, 21), W.BLUE if m == 3 else ROCK, "there are ones who are trees", 446, 1130)
                for g in range(5): b = math.tau * g / 5; d = P(math.cos(b), 0.8, math.sin(b)); fill(w, c + UP * 84 + d * 28, np.cross(d, UP), d, (13, 13, 44), ICE if g % 2 else ROCK, "there are ones who are trees", 446, 1130)
            else: man(w, c, UP, -v, (FIRE, W.BLUE, ICE)[(i + k) % 3] if (FIRE, W.BLUE, ICE)[(i + k) % 3] is not dm else W.BLUE, 0.5, ((0.4, 1.4), (0.5, 1.2)) if i % 2 else ((0.6, 0.4), (0.3, 0.1)), 0.1, part="every one has got people in it who did something")
            if k in (3, 5, 7) and i % 2 == 0:
                for g in range(4): b = math.tau * g / 4; fill(w, c + v * -40 + P(math.cos(b), 0, math.sin(b)) * 14 + UP * 24, P(math.cos(b), 0, math.sin(b)), UP + X * 0.2 * math.sin(i + g), (18, 13, 50), FIRE if g % 2 else W.BLUE, "everybody thinks it is hot", 446, 1130)
    for n in range(26):                                                      # the ones who fell in love go round and round in a wind
        t = n / 25; a = 0.6 + 4.2 * math.pi * t; r = 545 + 40 * math.sin(5 * t); y = -230 + 620 * t; p = P(math.cos(a) * r, y, math.sin(a) * r); p = p * max(1, 520 / np.linalg.norm(p)); d = W.unit(P(-math.sin(a), 0.25, math.cos(a))); o = W.unit(P(math.cos(a), 0, math.sin(a)))
        for g in (-1, 1):
            q = p + UP * g * 17; fill(w, q, o, d, (22, 18, 50), FIRE if g > 0 else W.BLUE, "they go round and round in a wind", 446, 1130); fill(w, q + d * 38, o, d, (18, 18, 18), ICE, "they go round and round in a wind", 446, 1130)
        for j in range(3): fill(w, p - d * (56 + 44 * j) + UP * 12 * math.sin(j + n), o, d, (13, 13, 40), W.BLUE if j == 2 else ICE, "they go round and round in a wind", 446, 1130)
    for i in range(-6, 7):                                                   # at the very bottom it is a lake and it is frozen
        for k in range(-6, 7):
            p = P(66 * i, -770, 66 * k)
            if math.hypot(66 * i, 66 * k) < 430: fill(w, p, UP, P(math.cos(i + k), 0, math.sin(i + k)), (62, 34, 62), W.BLUE if (i + k) % 3 == 0 else ICE, "at the very bottom it is a lake and it is frozen", 446, 1130)
    for n in range(9): a = 0.7 * n; ball(P(math.cos(a) * (180 + 26 * (n % 4)), -735, math.sin(a) * (180 + 26 * (n % 4))), 24, FIRE if n % 2 else W.BLUE, "at the very bottom it is a lake and it is frozen", 13, 13)
    for e in (-1, 1):                                                        # they climbed down somebody's hairy leg
        tube(w, [P(e * 70, -790, 0), P(e * 92, -900, 0), P(e * 80, -1010, -20)], [58, 48, 36], ROCK, "they climbed down somebody's hairy leg", 9, 40, lambda t, g: W.BLUE if g % 4 == 0 else ROCK)
        for i in range(12): a = 2.4 * i; fill(w, P(e * 86 + math.cos(a) * 62, -810 - 15 * i, math.sin(a) * 62), P(-math.sin(a), 0, math.cos(a)), P(math.cos(a), -0.8, math.sin(a)), (13, 13, 40), FIRE, "they climbed down somebody's hairy leg", 446, 1130)
    c = P(-150, -690, -640); f = W.unit(P(0.3, 0, 1)); s = np.cross(UP, f)      # he was a poet and he had been dead for ages
    for g, dm in ((-1, FIRE), (1, W.BLUE)): man(w, c + s * 95 * g, UP, f, dm, 1.5, ((0.8, 1.1), (0.4, 0.3)) if g > 0 else ((0.5, 1.2), (0.5, 1.2)), 0.2, hat=ICE if g > 0 else ROCK, part="he was a poet and he had been dead for ages")
    for i in range(-5, 6):
        for k in range(3): fill(w, c + P(52 * i, -20 - 3 * i * i, 52 * k - 60), UP, X, (49, 14, 49), W.BLUE if (i + k) % 5 == 0 else ROCK, "he got lost in a wood", 446, 1130)
    for (x, z, dm, sz) in ((330, -740, FIRE, 1.1), (560, -600, W.BLUE, 1.0), (-560, -600, ICE, 1.0)):      # there was a leopard and a lion and a wolf
        q = P(x, -700, z); beast(w, q, UP, W.unit(P(-x, 0, -120)), dm, sz, legs=44, neck=(30, 40), ears=16, nose=34, tail=((-24, 4), (-46, 26)), horns=None, trim=ROCK, part="there was a leopard and a lion and a wolf", head_turn=0.0)
        for i in range(-3, 4): fill(w, q + P(44 * i, -14, 0), UP, X, (120, 24, 41), ROCK, "he got lost in a wood", 446, 1130) if np.linalg.norm(q + P(44 * i, -14, 0)) < 1100 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they go round and round in a wind", "he was a poet and he had been dead for ages", "there was a leopard and a lion and a wolf", "there are ones pushing rocks", "there are ones who are trees", "every one has got people in it who did something", "limb", "everybody thinks it is hot", "he got lost in a wood", "they climbed down somebody's hairy leg", "it is like a funnel and it goes down in rings", "at the very bottom it is a lake and it is frozen")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "poet": eye([-420, -420, -1280], [-60, -420, -200], 84),
    "down": eye([0, 1080, -780], [0, -120, 60], 92),
    "under": eye([760, -980, -620], [0, -300, 60], 94),
}
PARTS = {"nucleus": "Walrus", "membrane": "Crazing", "cytoplasm": ("Ash", "even"), "sky": "Undercroft"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Protoceratops", "Charge", 2), ("Rootvole", "Time", 3), ("Echidna", "Mass", 3), ("Crocodile", "Mass", 2), ("Macrochelys", "Space", 4))]
HIVES = []
