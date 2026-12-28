"""It is a tent and there is a letter in it for you.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasaflagandtheydidnotneedtogoinandlook"
SEED = 3615
NAME = "They Left Him Some Socks and a Letter for the King"
DESCRIPTION = "There were five of them, and there were some dogs, and they had been going for fifty seven days. And there was nothing there. It was white and it was flat, and it went on being flat. And they had a thing to look at the sun with, and they looked at it all day, and it went round and it did not go up and it did not go down. And so that was it. And they all held on to the flag, all five of them with their hands on it, because nobody wanted to be the one. And they had a cigar. And they had brought a little tent, and it was a spare one, and it was so small, and they had sewn a note in it, it said, welcome to ninety. And they put it up, and it had got one pole, and there was a flag on the top. And they put some things in it that they did not want to carry home, and there were some mitts, and there were some socks. And there was a letter in there for their king. And there was another letter, and it was to the other man, and it said, you will probably be the next one here, could you post this. And they tied the door shut. And they went home. And he was next. And he did have it on him. And the tent is still there, and it is a long way down in the snow now, and it has moved."
SUBJECT = "Roald Amundsen's small tent Polheim, left at the South Pole in December 1911 with a letter to King Haakon and a note to Robert Falcon Scott."
ORIGIN = {
    "maker": "five of them, and some dogs",
    "today": "there is somebody coming, a long way off",
    "needs": "somebody to post it",
}
TENT, DOG, FLAG = W.TEAMS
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
    for z_ in range(6):                                                       # and they put it up, and it had got one pole: the core is what is in it
        a0 = math.tau * z_ / 6 + math.pi / 6; a1 = a0 + math.tau / 6; A = P(math.cos(a0) * 900, -520, math.sin(a0) * 900); B = P(math.cos(a1) * 900, -520, math.sin(a1) * 900); T = P(0, 900, 0); front = z_ == 3 or z_ == 4
        n = W.unit(np.cross(B - A, T - A)); n = n if n @ (A + B) > 0 else -n
        for r in range(13):
            t = (r + 0.5) / 13; k = max(1, round(9 * (1 - t)))
            for j in range(k):
                u = (j + 0.5) / k; p = A * (1 - t) * (1 - u) + B * (1 - t) * u + T * t; mid = abs(p[0]) < 560 * (1 - t) + 130 and p[2] < 0
                if front and mid and t < 0.72: continue
                (fill(w, p, n, T - (A + B) / 2, (np.linalg.norm(B - A) * (1 - t) / k * 0.93, 8, 126), W.BLUE if (j + r) % 6 == 0 or r == 0 else TENT, "they had brought a little tent and it was a spare one", 446, 1130) if 488 < np.linalg.norm(p) < 1106 else None)
    for e in (-1, 1):                                                         # the door, and it is tied back for now
        for r in range(8): t = (r + 0.5) / 11; c = P(e * (760 - 560 * t), -480 + 118 * r, -640 + 520 * t); [fill(w, c + P(e * 50 * v, 0, -50 * v), W.unit(P(-e * 0.7, 0, -0.7)), UP, (78, 13, 108), W.BLUE if v and r % 2 else TENT, "they tied the door shut", 446, 1130) for v in (0, 1) if 488 < np.linalg.norm(c + P(e * 50 * v, 0, -50 * v)) < 1104]
    rod(P(0, 880, 0), P(0, 1100, 0), 26, FLAG, "there was a flag on the top", 50); [fill(w, P(60 + 66 * i, 1010 + 0 * i + 56 * v, -30 * math.sin(i * 1.2)), P(0.3 * math.cos(i * 1.2), 0, -1), X, (52, 34, 62), W.BLUE if v == 0 or i == 1 else FLAG, "there was a flag on the top", 446, 1130) for i in range(5) for v in (-1, 0, 1) if np.linalg.norm(P(60 + 66 * i, 1010 + 56 * v, 0)) < 1108]
    for i in range(-8, 9):                                                    # it was white and it was flat and it went on being flat
        for j in range(-8, 9): x = 122 * i; z = 122 * j; p = P(x, -640 + 22 * math.sin(i * 1.1 + j * 0.6), z); (fill(w, p, P(0.10 * math.cos(i * 1.1 + j * 0.6), 1, 0), X, (118, 13, 104), DOG if (i * 2 + j * 3) % 8 == 0 else W.BLUE, "it was white and it was flat and it went on being flat", 446, 1130) if np.linalg.norm(p) < 1106 else None)
    fl = P(-560, -600, -560)                                                  # and they all held on to the flag, all five of them
    rod(fl, fl + UP * 640, 26, FLAG, "they all held on to the flag because nobody wanted to be the one", 60, 4); [fill(w, fl + P(40 + 62 * i, 560 + 52 * v + 12 * math.sin(i), 0), P(0.3 * math.cos(i), 0, -1), X, (49, 34, 59), W.BLUE if v == 0 or i == 1 else FLAG, "they all held on to the flag because nobody wanted to be the one", 446, 1130) for i in range(4) for v in (-1, 0, 1)]
    for n in range(5): a = math.tau * n / 5 + 0.5; c = fl + P(math.cos(a) * 170, 0, math.sin(a) * 120); g = W.unit(fl - c); (man(w, c, UP, g, (DOG, FLAG, TENT, DOG, FLAG)[n], 1.6, ((1.4, 1.5), (1.4, 1.8)), 0.1, part="there were five of them"), hd(c + UP * 306, 58, g, W.BLUE, (FLAG, DOG, FLAG, DOG, DOG)[n], "there were five of them")) if np.linalg.norm(c) < 1080 else None
    for n in range(6):                                                        # and there were some dogs
        c = P(330 + 170 * (n % 3), -540, -640 + 200 * (n // 3) - 40 * (n % 3)); f = W.unit(P(0.9, 0.05, -0.35)); (beast(w, c, UP, f, DOG, 0.85, part="there were some dogs", trim=W.BLUE) if np.linalg.norm(c) < 1040 else None)
    lt = P(20, -520, -640); [fill(w, lt + P(60 * i, 0, 44 * j), P(0, 1, -0.4), X, (42, 15, 57), FLAG if i == 0 and j == 0 else W.BLUE, "there was a letter in there for their king", 446, 1130) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a letter in there for their king", "there was a flag on the top", "they all held on to the flag because nobody wanted to be the one", "there were five of them", "there were some dogs")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tent": eye([0, 200, -2050], [0, 60, 0], 82),
    "flag": eye([-900, 60, -1500], [-300, -160, -160], 68),
    "dogs": eye([640, -120, -1650], [180, -220, -80], 72),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Penguins", "cytoplasm": ("Mitten", "even"), "sky": "Icebergs"}
FLORA = [
    {"species": "Baobab", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saguaro", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
    {"species": "DesertRose", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Time", 4), ("Deathstalker", "Charge", 4), ("Myrmeleon", "Space", 4), ("Chameleon", "Mass", 3), ("Camel", "Time", 2))]
HIVES = []
