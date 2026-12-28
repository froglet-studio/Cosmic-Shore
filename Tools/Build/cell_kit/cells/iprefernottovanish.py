"""It is a grin and there used to be a cat round it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "iprefernottovanish"
SEED = 3149
NAME = "The Tail Goes First"
DESCRIPTION = "It was up in a tree. And she said, which way should I go, and it said, where do you want to get to, and she said that she did not mind. And it said then it does not matter then. And it kept on going and coming back, and she said could you not do it so quickly, it makes me giddy. So it did it slowly. It started at the end of the tail. And it went all the way up and the last bit was the grin, and that stayed for a bit after everything else had gone. And she said that she had seen lots of cats without a grin. And then it came back at the croquet, and it was only the head. And the king did not like how it was looking at him. And he said, off with its head. And the man who does it said, you can't. You have to have a body to cut it off from. And the king said that if it has got a head then it can be cut off. And they had a big row about it, and they had to fetch somebody out of prison. And by the time they had sorted it out it had gone. And that is a good way to win. And some people did it to a real thing. It was a very tiny one, a bit of an atom, and it went one way round and its spin went the other way round. So the cat was on one side and the grin was on the other. And they called it after him. And I can not tell you how. I have had it explained to me by two people."
SUBJECT = "The Cheshire Cat vanishing until only the grin is left, Lewis Carroll, quantum Cheshire cat, neutron experiment"
ORIGIN = {
    "maker": "a cat, and she said that it made her giddy",
    "today": "it has got as far as the ears",
    "needs": "a body, if you want to cut it off",
}
CAT, COURT, GRIN = W.TEAMS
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
    for row in (0, 1):                                                       # the last bit was the grin
        for i in range(27):
            a = math.pi * (1.06 + 0.88 * (i + 0.5) / 27)
            o = P(math.cos(a) * 1.22, math.sin(a) * 0.92 + 0.02, 0)
            lift = 0.0009 * (o[0] * 540) ** 2 * 0.35
            q = o * (520 + 92 * row) + UP * lift - Z * (330 - 0.55 * abs(o[0]) * 330)
            fill(w, q, -Z + X * o[0] * 0.8, P(o[0], o[1], 0), (56 + 7 * row, 26, 84), W.BLUE if (i + row) % 2 else GRIN, "a grin", 446, 1130)
    for e in (0, 1):
        for i in range(30):
            a = math.pi * (1.04 + 0.92 * (i + 0.5) / 30)
            o = P(math.cos(a) * 1.22, math.sin(a) * 0.92 + 0.02, 0)
            q = o * (464 if e == 0 else 672) + UP * 0.0003 * (o[0] * 540) ** 2 - Z * (300 - 0.55 * abs(o[0]) * 330)
            fill(w, q, -Z, P(-math.sin(a) * 1.22, math.cos(a) * 0.92, 0), (30, 30, 62), CAT, "a grin", 446, 1130)
    for e in (-1, 1):                                                        # and it was looking at him
        c = P(330 * e, 440, -330); n = W.unit(P(0.25 * e, 0.10, -1)); a, b = W.unit(np.cross(UP, n)), UP
        for m in range(3):
            R = 150 - 44 * m
            k = round(math.tau * R / 42)
            for i in range(k):
                g = math.tau * i / k
                fill(w, c + n * 10 * m + a * math.cos(g) * R + b * math.sin(g) * R * 0.78, n, -a * math.sin(g) + b * 0.78 * math.cos(g), (40, 20, 39), (CAT, GRIN, GRIN)[m] if i % 5 else W.BLUE, "it was looking at him", 446, 1130)
        for i in range(-2, 3):
            fill(w, c + n * 40 + b * 30 * i, n, b, (34 - 8 * abs(i), 18, 28), W.BLUE, "it was looking at him", 446, 1130)
        for m in range(6):                                                   # it has got as far as the ears
            wd = 190 - 30 * m
            for i in (-1, 0, 1):
                q = P(e * (440 + 26 * m), 620 + 44 * m, -160) + X * i * wd * 0.33
                if np.linalg.norm(q) < 1085:
                    fill(w, q, -Z, UP + X * e * 0.3, (wd * 0.31, 20, 42), GRIN if i == 0 and m < 4 else (W.BLUE if m == 5 else CAT), "the ears", 446, 1130)
        for k in range(4):
            d = W.unit(P(e, 0.30 - 0.20 * k, -0.15))
            for i in range(5):
                q = P(560 * e, 60 - 50 * k, -330) + d * (30 + 62 * i) - UP * 3 * i * i
                if np.linalg.norm(q) < 1085:
                    fill(w, q, UP, d, (12, 12, 56), W.BLUE, "whiskers", 446, 1130)
    for i in range(-3, 4):
        for j in range(3 - abs(i) // 2):
            fill(w, P(40 * i, 500 + 0 * j - 36 * j + 30, -330), -Z, UP, (37, 20, 33), GRIN if abs(i) < 2 else CAT, "a nose", 446, 1130)
    for i, q in enumerate(W.fibonacci(560)):                                 # it started at the end of the tail
        v = q * P(700, 620, 520) + Z * 150
        t = (q[2] + 0.45) / 1.45
        if t < 0.0 or np.linalg.norm(v) < 480 or ((i * 0.618) % 1) < 0.15 + 0.95 * t:
            continue
        k = 1 - 0.55 * t
        fill(w, v, q, UP - q * q[1] + X * 0.01, (74 * k, 14, 78 * k), W.BLUE if ((i * 0.7549) % 1) < 0.3 else CAT, "it went slowly", 446, 1130)
    tp = [P(120, -330, 600), P(480, -480, 680), P(820, -300, 520), P(900, 60, 330), P(760, 360, 260), P(820, 560, 200)]
    for i in range(5):
        for m in range(5):
            if (i * 5 + m) % 3 == 0 and i > 1 or i > 3 and m % 2:
                continue
            q = tp[i] + (tp[i + 1] - tp[i]) * (m + 0.5) / 5
            d = W.unit(tp[i + 1] - tp[i]); a, b = W.tangent_pair(d)
            for k in range(7):
                g = math.tau * k / 7
                v = a * math.cos(g) + b * math.sin(g)
                r = 66 - 7 * i
                if np.linalg.norm(q + v * r) < 1085:
                    fill(w, q + v * r, v, d, (math.tau * r / 7 * 0.9, 13, 60 - 6 * i), W.BLUE if m % 2 else CAT, "the tail goes first", 446, 1130)
    def bough(pts, r, part):                                                 # it was up in a tree
        tube(w, pts, r, COURT, part, 9, 56, lambda t, g: W.BLUE if int(t * 6) % 5 == 4 else COURT)
    bough([P(-1000, -330, -60), P(-700, -500, -180), P(-250, -590, -230), P(250, -590, -200), P(640, -540, -60)], [92, 84, 74, 62, 44], "a tree")
    bough([P(-880, -760, 100), P(-900, -400, 60), P(-920, 0, 60), P(-860, 460, 100)], [110, 96, 84, 66], "a tree")
    for k in range(30):
        a = k * W.GOLDEN
        q = P(-860 + 230 * math.cos(a) * ((k * 0.7549) % 1) ** 0.5, 540 + 170 * math.sin(3 * k), 90 + 260 * math.sin(a) * ((k * 0.7549) % 1) ** 0.5)
        if 480 < np.linalg.norm(q) < 1050:
            fill(w, q, P(math.cos(a), 1, math.sin(a)), P(math.sin(k), 0.2, math.cos(k)), (56, 13, 84), W.BLUE if k % 4 == 0 else COURT, "a tree", 446, 1130)
    for (x, z, k, d, up, kd) in ((-250, -700, 1.55, COURT, 1.5, "K"), (30, -760, 1.45, GRIN, 0.4, "Q"), (330, -680, 1.6, COURT, 1.2, "X")):   # off with its head
        c = P(x, -842, z); f = W.unit(P(-x * 0.2, 0, -1)) if kd == "Q" else W.unit(P(-x, 0, 0.4 * -z)); s = np.cross(UP, f)
        man(w, c, UP, f, d, k, ((0.7, up), (0.4, 0.3)), 0.2, part="they had a big row about it")
        hd = c + UP * k * 184
        if kd != "X":
            for i in range(9):
                g = math.tau * i / 9
                v = P(math.cos(g), 0, math.sin(g))
                fill(w, hd + v * 50 + UP * (50 + 12 * (i % 2)), v, UP, (31, 13, 38 + 24 * (i % 2)), GRIN if kd == "K" else W.BLUE, "they had a big row about it", 446, 1130)
            for m in range(5):
                for i in range(10):
                    g = math.tau * i / 10
                    v = P(math.cos(g), 0, math.sin(g)); r = 48 + 12 * m
                    fill(w, c + UP * (210 - 36 * m) + v * r, v, UP, (math.tau * r / 10 * 0.9, 13, 34), W.BLUE if m == 4 else d, "they had a big row about it", 446, 1130)
        else:
            rod(c + UP * 60 + f * 90, c + UP * 430 + f * 120, 18, W.BLUE, "an axe", 42)
            for i in range(4):
                fill(w, c + UP * 390 + f * (150 + 30 * i), s, UP, (24, 18, 66 + 26 * i), GRIN if i < 3 else W.BLUE, "an axe", 446, 1130)
    for i in range(-15, 16):
        for k in range(-14, 14):
            q = P(64 * i, -868, 64 * k)
            if np.linalg.norm(q) < 1105 and (i // 2 + k // 2) % 2:
                fill(w, q, UP, X, (59, 13, 59), W.BLUE if (i + k) % 5 == 0 else GRIN, "the croquet", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was looking at him", "a grin", "a nose", "whiskers", "an axe", "they had a big row about it", "limb", "the ears", "a tree", "the tail goes first", "it went slowly", "the croquet")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "row": eye([60, -420, -1220], [30, -640, -560], 90),
    "side": eye([-1060, 260, -420], [0, 60, 0], 98),
    "back": eye([420, 360, 1030], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Bestseat", "membrane": "Paperdolls", "cytoplasm": ("Catflap", "even"), "sky": "Vigil"}
FLORA = [
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Whale", "Space", 2), ("Mantid", "Charge", 4), ("Acherontia", "Mass", 4), ("Shieldbug", "Time", 4), ("Chauliodus", "Mass", 4))]
HIVES = []
