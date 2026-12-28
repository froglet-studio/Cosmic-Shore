"""It is a stove and there is somebody in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadgotridoftheroomandhisfeetandhewasstillthere"
SEED = 3620
NAME = "He Got In Because It Was Cold and He Came Out With an Idea"
DESCRIPTION = "He was in the army, and it was winter, and there was not anybody to fight. And it was snowing. And there was a room, and it had one of those big stoves in, with the tiles on, and it was as big as a cupboard. And he says that he was shut up in the stove. And people say he means the room. And he does not say that. And he was in there all day by himself, and he thought, what if none of it is there. And so he had a go. And he got rid of the snow, and he got rid of the horse. And he got rid of the table. And he had a bit of wax, and it smelled of honey, and it melted, and so he got rid of that. And he got rid of his hands. And he thought, there might be somebody very clever, and he is playing a trick on me, and he is doing all of it. And so he got rid of everything. And there was still somebody going round getting rid of things. And he thought, hang on. That is me. And he was very pleased. And then he went to sleep and he had three dreams, and there was a wind, and there was a melon. And there was a fly on the ceiling another time, and he worked out how you say where it is."
SUBJECT = "Rene Descartes shut up in a stove-heated room near Ulm on 10 November 1619, doubting everything but his own thinking, with the three dreams, the melon and the wax."
ORIGIN = {
    "maker": "a man who only wanted to be warm",
    "today": "he is getting rid of the table",
    "needs": "one more log",
}
TILE, COAT, EMBER = W.TEAMS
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
    for r in range(14):                                                       # and it had one of those big stoves in, with the tiles on: the core is him, and he is thinking
        y = -700 + 104 * r; hw = 640 if r not in (0, 1, 12, 13) else 700
        for side in range(4):
            q = math.pi / 2 * side; o = P(math.cos(q), 0, math.sin(q)); t = P(-math.sin(q), 0, math.cos(q))
            for i in range(-6, 7):
                p = o * hw + t * i * hw / 6.5 + UP * y; door = side == 3 and math.hypot(i * hw / 6.5, max(0, abs(y + 10) - 60)) < 520
                if door: continue
                (fill(w, p, o, t, (98, 26 if r in (0, 1, 12, 13) else 7, hw / 6.5 * 0.93), COAT if r in (1, 12) else W.BLUE if (i + r) % 2 == 0 else TILE, "it had the tiles on and it was as big as a cupboard", 446, 1130) if 488 < np.linalg.norm(p) < 1106 else None)
                (fill(w, p + UP * 0 - o * 30, -o, t, (40, 12, 40), EMBER, "it was nice in there", 446, 1130) if (i + r) % 2 == 0 and r not in (0, 1, 12, 13) and np.linalg.norm(p - o * 30) > 492 and side != 3 else None)
    for i in range(-4, 5):
        for j in range(-4, 5): p = P(118 * i, 700, 118 * j); (fill(w, p, UP, X, (112, 10, 112), W.BLUE if (i + j) % 3 == 0 else TILE, "it had the tiles on and it was as big as a cupboard", 446, 1130) if np.linalg.norm(p) < 1104 else None)
    for r in range(6): [fill(w, P(math.cos(q) * 130, 750 + 60 * r, 150 + math.sin(q) * 130), P(math.cos(q), 0, math.sin(q)), UP, (90, 26, 56), W.BLUE if r % 3 == 2 else COAT, "there was smoke coming out of the top", 446, 1130) for z_ in range(9) for q in [math.tau * z_ / 9] if np.linalg.norm(P(math.cos(q) * 130, 780 + 60 * r, 150 + math.sin(q) * 130)) < 1108]
    for j in range(26):                                                       # the hole that he got in by
        a = math.tau * j / 26; [fill(w, P(math.cos(a) * (560 + 56 * v), -10 + math.sin(a) * (590 + 50 * v), -690 - 24 * v), P(math.cos(a) * 0.4, math.sin(a) * 0.4, -1), P(-math.sin(a), math.cos(a), 0), (52, 34, 128), W.BLUE if (j + v) % 5 == 0 else EMBER if v == 0 else COAT, "he got in and he shut the door", 446, 1130) for v in (0, 1) if np.linalg.norm(P(math.cos(a) * (560 + 56 * v), -10 + math.sin(a) * (590 + 50 * v), -690 - 24 * v)) < 1108]
    for r in range(8):
        for v in range(3): c = P(780 + 66 * v, -330 + 96 * r, -640 + 34 * v * 1 - 60); (fill(w, c, W.unit(P(-0.75, 0, -0.66)), UP, (92, 30, 62), W.BLUE if v == 1 and r in (3, 4) else COAT, "he got in and he shut the door", 446, 1130) if np.linalg.norm(c) < 1106 else None)
    for n in range(17):                                                       # embers, down under his feet
        a = math.radians(-160 + 140 * n / 16); b = P(math.cos(a) * 520, -560 - 30 * (n % 2), -330 + math.sin(a) * 150); [fill(w, b + UP * 54 * m + X * 22 * math.sin(m * 1.4 + n), P(0, 0.1, -1), UP + X * 0.4 * math.cos(m * 1.4 + n), (60 - 14 * m, 24, 56), W.BLUE if m == 2 else EMBER, "it was nice in there", 446, 1130) for m in range(2 + n % 2)]
    ho = P(-620, -640, -640); beast(w, ho, UP, W.unit(P(0.75, 0.1, -0.55)), W.BLUE, 1.35, part="he got rid of the snow and he got rid of the horse", trim=COAT)   # it is going: it is nearly all gone
    tb = P(560, -800, -520); [fill(w, tb + P(76 * i, 0, 72 * j), UP, X, (68, 22, 72), (EMBER if (i + j) % 2 else W.BLUE), "he got rid of the table", 446, 1130) for i in (-2, -1, 0, 1) for j in (-1, 0, 1) if (i, j) not in ((1, -1), (1, 0), (0, -1)) and np.linalg.norm(tb + P(76 * i, 0, 72 * j)) < 1104]; [rod(tb + P(-130, -20, z_), tb + P(-130, -150, z_), 22, EMBER, "he got rid of the table", 44) for z_ in (-60, 60) if np.linalg.norm(tb + P(-130, -150, z_)) < 1104]
    ml = P(40, -790, -640); ball(ml, (118, 100, 108), TILE, "there was a wind and there was a melon", 44, 16, lambda q: W.BLUE if int((math.atan2(q[2], q[0]) + 4) * 4) % 3 == 0 else TILE)
    for i in range(-8, 9):
        for j in range(-8, 8): x = 122 * i; z = 118 * j; p = P(x, -920 + 0 * i, z); (fill(w, p, P(0.08 * math.sin(i * 1.3), 1, 0.08 * math.cos(j)), X, (112, 13, 114), W.BLUE if (i + j) % 3 else TILE, "it was snowing", 446, 1130) if np.linalg.norm(p) < 1106 and math.hypot(x, z) > 160 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he got rid of the snow and he got rid of the horse", "there was a wind and there was a melon", "he got rid of the table", "it was nice in there")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "stove": eye([0, 100, -2050], [0, 0, 0], 82),
    "door": eye([560, 200, -1650], [40, 20, -160], 70),
    "horse": eye([-620, -360, -1650], [-160, -240, -160], 70),
}
PARTS = {"nucleus": "Campfires", "membrane": "Drizzle", "cytoplasm": ("Snowflake", "even"), "sky": "Winterroom"}
FLORA = [
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owl", "Space", 2), ("Waxwing", "Space", 3), ("Elasmotherium", "Mass", 2), ("Mammuthus", "Charge", 2), ("Nyctosaurus", "Time", 4))]
HIVES = []
