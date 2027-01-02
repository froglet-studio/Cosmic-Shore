"""It is a dark room and there is a street in it and it is upside down.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itcomesinthroughthelittleholeandtheskyisonthefloor"
SEED = 3627
NAME = "He Pretended to Be Mad and They Shut Him in With It"
DESCRIPTION = "He had said something silly. He had said that he could stop the river flooding. And the king said, go on then. And he went up the river, and it was a very big river, and there were some very big old things next to it, and he thought, the people who did those would have done it if you could. And you could not go back and say that to this king. And so he pretended to be mad. And they shut him in a room, and it was ten years. And it was dark. And there was a little hole in the wall. And one day he was looking at the other wall and there was a man on it. And he was walking along, and he was upside down. And there was a donkey, and that was upside down. And the sky was on the bottom. And everybody had always said that you see because something comes out of your eyes and goes and has a feel. And he thought, no. It comes in. It comes off everything, and it goes in straight lines, and it comes in through the hole and they cross over. And he got some lamps, and he hung them up outside, and he covered them up one at a time. And he wrote it all down, and it was seven books. And then the king died, and he was better straight away."
SUBJECT = "Ibn al-Haytham, Alhazen, feigning madness in Cairo after failing to dam the Nile for Caliph al-Hakim, and his Book of Optics with the camera obscura and the hanging lamps."
ORIGIN = {
    "maker": "a man who was not really mad",
    "today": "there is a donkey on the wall now",
    "needs": "the sun to move round",
}
BEAM, ROOM, STREET = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None, th=16):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, th, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    def rows(c, R, s, th, part, col, keep=lambda q: True, ax=UP, sx=X):         # a ball or an egg, laid in rows like bricks
        R = np.array(R, float); sz = np.cross(sx, ax); n = max(4, round(math.pi * R.mean() / s))
        for m in range(n):
            ph = math.pi * (m + 0.5) / n; k = max(4, round(math.tau * R.mean() * math.sin(ph) / s))
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; l = np.array([math.sin(ph) * math.sin(a), math.cos(ph), -math.sin(ph) * math.cos(a)])
                if not keep(l): continue
                g = lambda v: sx * v[0] + ax * v[1] + sz * v[2]
                e = np.array([math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)]) * R; fill(w, c + g(l * R), W.unit(g(l / R)), W.unit(g(e)), (math.tau * R.mean() * math.sin(ph) / k * 0.95, th, math.pi * np.linalg.norm(e) / n * 0.96), col(l, m, i), part, 446, 1130)
    def hd(c, R, f, skin, hair, part, long=0.0):
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
        ball(c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u_ > 0.45 or q @ f < -0.05 else skin)
        [ball(c + f * R * 0.95 + s_ * R * 0.36 * e + u_ * R * 0.14, R * 0.15, W.BLUE, part, 14, 11) for e in (-1, 1)]
        [fill(w, c + f * R * (1.04 - 0.06 * abs(e)) + s_ * R * 0.17 * e - u_ * R * (0.4 - 0.07 * abs(e)), f, s_, (R * 0.12, 12, R * 0.17), W.BLUE, part, 446, 1130) for e in (-1, 0, 1)]
        if long: [tube(w, [c + s_ * e * R * 0.95 + u_ * R * 0.3, c + s_ * e * R * 1.15 - u_ * R * long * 0.5, c + s_ * e * R * (1.0 + 0.3 * long) - u_ * R * long], [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40) for e in (-1, 1)]
    bk = 640                                                                  # and they shut him in a room and it was dark: you are in it, and the core is the light
    for i in range(-6, 7):
        for j in range(-5, 6):
            x = 118 * i; y = 118 * j
            p = P(x, y, bk - 0.00022 * (x * x + y * y)); far = np.linalg.norm(p) < 1100 and np.linalg.norm(p) > 500
            sky = j < -1; top = j >= 2
            (fill(w, p, -Z, X, (112, 15, 112), W.BLUE if sky and (i + j) % 2 else STREET if top else ROOM if (i * 2 + j) % 5 == 0 else W.BLUE, "the sky was on the bottom", 446, 1130) if far else None)
    for n, x in enumerate((-520, -300, -60, 190, 430)):                       # there was a street on the other wall and it was upside down
        h = (330, 250, 380, 270, 330)[n]; wd = 150
        for m in range(round(h / 62)):
            for v in range(3): p = P(x + (v - 1) * 52, 330 - 62 * m, bk - 96); (fill(w, p, -Z, UP, (47, 18, 56), W.BLUE if v == 1 and m % 2 else STREET, "there was a street on the other wall", 446, 1130) if 500 < np.linalg.norm(p) < 1100 else None)
        [fill(w, P(x + 40 * e, 330 - h - 22, bk - 96), -Z, P(e, 1.1, 0), (42, 18, 104), BEAM if n % 2 else STREET, "there was a street on the other wall", 446, 1130) for e in (-1, 1)]
    man(w, P(-420, 470, bk - 230), -UP, X, BEAM, 1.9, ((0.6, -0.3), (-0.4, -0.2)), 1.2, part="there was a man and he was upside down"); hd(P(-420, 470 - 365, bk - 230), 60, X, W.BLUE, BEAM, "there was a man and he was upside down")
    beast(w, P(150, 560, bk - 210), -UP, X, STREET, 1.9, part="there was a donkey and that was upside down", trim=W.BLUE)
    for r in range(4):                                                        # a little hole in the wall, and it comes in in straight lines and crosses over
        for z_ in range(8 + 0 * r):
            a = math.tau * (z_ + 0.5) / 8; o = P(math.cos(a) * 1.25, math.sin(a), 0); s0 = P(0, 0, -560) + o * (26 + 10 * r); s1 = P(0, 0, bk - 130) + o * 560; L = s1 - s0
            if r: continue
            for m in range(17): t = (m + 0.5) / 17; p = s0 + L * t; d = W.unit(L); (fill(w, p, W.unit(np.cross(d, P(-o[1], o[0], 0))), d, (30 + 44 * t, 14, np.linalg.norm(L) / 17 * 0.9), W.BLUE if m % 4 == 3 else BEAM, "it goes in straight lines and it comes in through the hole", 446, 1130) if 440 < np.linalg.norm(p) < 1106 else None)
    for r in range(5): R = 92 + 92 * r; k = round(math.tau * R / 84); [fill(w, P(math.cos(a) * R, math.sin(a) * R, -760 + 20 * r), -Z, P(-math.sin(a), math.cos(a), 0), (84, 20, math.tau * R / k * 0.92), W.BLUE if (j + 2 * r) % 5 == 0 else ROOM, "there was a little hole in the wall", 446, 1130) for j in range(k) for a in [math.tau * j / k] if (r < 1 or math.sin(a) > 0.1 or abs(math.cos(a)) > 0.75) and r in (0, 4)]
    for i in range(-6, 7):
        for j in range(-6, 5): p = P(122 * i, -760, 122 * j); (fill(w, p, UP, X, (116, 13, 116), W.BLUE if (i + j) % 2 else ROOM, "they shut him in and it was dark", 446, 1130) if np.linalg.norm(p) < 1100 else None)
    for e in (-1, 1):
        for i in range(-5, 5):
            for j in range(-5, 5): p = P(800 * e, 118 * j, 118 * i); (fill(w, p, -X * e, UP, (112, 14, 112), W.BLUE if (i * 3 + j) % 4 == 0 else ROOM, "they shut him in and it was dark", 446, 1130) if np.linalg.norm(p) < 1100 and (i + j) % 2 == 0 else None)
    me = P(-250, -740, -330); sit(w, me, W.unit(P(0.5, 0.5, 0.7)), BEAM, 2.0, ((1.3, 1.6), (1.2, 1.3)), "he wrote it all down and it was seven books"); hh = me + UP * 282; hd(hh, 64, P(0.5, 0.4, 0.7), W.BLUE, STREET, "he wrote it all down and it was seven books", 1.4)
    for n in range(7): fill(w, P(100, -734 + 24 * n, -560) + X * 14 * math.sin(2.1 * n), UP, W.unit(P(1, 0, 0.2 * math.sin(n * 1.7))), (128, 22, 176), (STREET, BEAM, W.BLUE)[n % 3], "he wrote it all down and it was seven books", 446, 1130)
    for n in range(5):                                                        # and he got some lamps, and he covered them up one at a time
        c = P(-560 + 280 * n, 560 + 60 * (n % 2), -520); (ball(c, 48, BEAM if n != 2 else ROOM, "he hung up some lamps and he covered them up one at a time", 22, 14), rod(c + UP * 60, c + UP * 250, 13, W.BLUE, "he hung up some lamps and he covered them up one at a time", 60)) if np.linalg.norm(c + UP * 250) < 1120 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he wrote it all down and it was seven books", "there was a man and he was upside down", "there was a donkey and that was upside down", "it goes in straight lines and it comes in through the hole")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "room": eye([120, 40, -1950], [0, -20, 0], 80),
    "wall": eye([-260, 220, -900], [60, 160, 640], 90),
    "him": eye([420, -300, -1650], [-120, -480, -100], 66),
}
PARTS = {"nucleus": "Iris", "membrane": "Trellis", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Argyroneta", "Time", 4), ("Chelodina", "Space", 4), ("Egret", "Charge", 4), ("Kingfisher", "Time", 3), ("Mudskipper", "Mass", 4))]
HIVES = []
