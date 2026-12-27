"""It is a giant and there is a boy on the top of him.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "leftabitleftabitstraighton"
SEED = 3554
NAME = "The Boy Told Him When There Was a Step"
DESCRIPTION = "He was so big that he could walk along the bottom of the sea, and his head stuck out. And he had been very rude at a party, and there had been a lot of wine, and somebody had put his eyes out for him. And he did not know where anything was. And he walked, and his feet got wet, and then he heard some hammering. So he went to that. And it was where they did the iron for the gods, and there were all sparks. And there was a boy who worked there, and he was having his sandwiches. And he picked the boy up, and he put him on his shoulders. And he said, which way is the morning. And the boy pointed, and then he remembered, and he said, that way. And they went right over the mountains, and they went right over the sea. And the boy said, left a bit. And he said, mind the island. And they went on until there was not any more world to go on, and it was still dark. And they stood there. And it was quite cold. And then the sun came up, and it was close, and it went all over his face. And he said, oh. And he said, you are only little."
SUBJECT = "The blind giant Orion with Cedalion, the boy from the forge of Hephaestus on Lemnos, standing on his shoulders to guide him to the sunrise, where Helios heals his eyes; Hesiod, Lucian, and Poussin's painting."
ORIGIN = {
    "maker": "a very bad mannered party",
    "today": "they have got to the sea and the boy says straight on",
    "needs": "the sun",
}
SUN, GIANT, SEA = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    gx = 0                                                                    # and he was so big that he could walk on the bottom of the sea
    for e in (-1, 1): tube(w, [P(150 * e, 560, 60), P(430 * e, 510, 60), P(640 * e, 280, 20), P(700 * e, -60, -60 - 60 * (e > 0)), P(520 * e if e < 0 else 760, -330 if e < 0 else 40, -330)], [150, 150, 118, 92, 74], GIANT, "he was so big", 17, 58, lambda t, k: W.BLUE if 0.86 < t < 0.93 or (k * 5 + int(t * 21)) % 37 == 0 else GIANT, 9)
    ball(P(790, 110, -380), 88, GIANT, "he was so big", 34, 14); [tube(w, [P(800 + 28 * g, 170, -400), P(815 + 40 * g, 270, -430)], [22, 15], GIANT, "he was so big", 6, 32) for g in (-1, 0, 1)]
    ball(P(-500, -400, -380), 84, GIANT, "he was so big", 34, 14); rod(P(-560, -780, -420), P(-420, 120, -400), 36, SEA, "he did not know where anything was", 60, 6)
    hc = P(-40, 700, -60); f = W.unit(P(0.25, 0.2, -1)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_); ball(hc, (168, 190, 170), GIANT, "somebody had put his eyes out", 46, 16, lambda q: SEA if q @ u_ > 0.62 or q @ f < -0.2 else GIANT); [[fill(w, hc + f * 172 + s_ * (66 * e + 24 * j) + u_ * (34 - 10 * abs(j)), f, s_, (18, 16, 26), W.BLUE, "somebody had put his eyes out", 446, 1130) for j in (-1, 0, 1)] for e in (-1, 1)]; ball(hc + f * 182 - u_ * 20, (30, 42, 30), GIANT, "somebody had put his eyes out", 20, 12)
    for r in range(5): [fill(w, hc + f * (150 - 8 * r) - u_ * (110 + 52 * r) + s_ * 40 * i, f, u_, (36, 18, 50), W.BLUE if (i + r) % 3 == 0 else SEA, "he had been very rude", 446, 1130) for i in range(-3 + r // 2, 4 - r // 2) if np.linalg.norm(hc + f * (150 - 8 * r) - u_ * (110 + 52 * r) + s_ * 40 * i) > 470]
    bx = P(180, 760, 20)                                                      # and there was a boy, and he put him on his shoulders
    man(w, bx, UP, W.unit(P(0.75, 0, -0.65)), SUN, 1.45, ((1.9, 1.7), (0.4, 0.9)), 0.1, part="he put the boy on his shoulders"); hd(bx + UP * 266 * 1.0, 46, P(0.6, 0, -0.8), SUN, SEA, "he put the boy on his shoulders")
    sc = P(690, 560, -420)                                                    # and then the sun came up
    disc(sc, P(-0.35, -0.25, -1), 150, SUN, "the sun came up", 44, 36, lambda t: W.BLUE if 0.4 < t < 0.6 else SUN); N = W.unit(P(-0.35, -0.25, -1)); a_, b_ = W.tangent_pair(N)
    for i in range(16): q = math.tau * i / 16; v = a_ * math.cos(q) + b_ * math.sin(q); [fill(w, sc + v * (196 + 62 * j), N, v, (40 - 9 * j, 30, 56), W.BLUE if (i + j) % 2 else SUN, "the sun came up", 446, 1130) for j in range(3 if i % 2 else 2) if np.linalg.norm(sc + v * (196 + 62 * j)) < 1115]
    for r in range(9):                                                        # and his feet got wet
        for i in range(-11, 12):
            x = i * 92; z = -800 + 170 * r; y = -560 + 60 * math.sin(i * 0.75 + r * 1.2) - 0.00012 * x * x; p = P(x, y, z)
            if 470 < np.linalg.norm(p) < 1115: fill(w, p, P(-0.45 * math.cos(i * 0.75 + r * 1.2), 1, -0.35), X, (132, 10, 88), W.BLUE if math.sin(i * 0.75 + r * 1.2) > 0.7 else SUN if (i * 2 + r) % 9 == 0 and i > 2 else SEA, "his feet got wet", 446, 1130)
    for e, (x, z) in enumerate(((-230, 40), (330, -60))): tube(w, [P(x, -640, z), P(x + 20, -760, z - 20), P(x, -860, z - 30), P(x, -900, z - 130)], [130, 108, 86, 66], GIANT, "he could walk along the bottom of the sea", 13, 56, lambda t, k: W.BLUE if (k + int(t * 9)) % 9 == 0 else GIANT)
    fg = P(-800, -420, 60); [fill(w, fg + P(math.cos(q) * (190 - 34 * h), -40 + 52 * h, math.sin(q) * (190 - 34 * h)), P(math.cos(q), 0.7, math.sin(q)), P(-math.sin(q), 0, math.cos(q)), (62, 20, 74), W.BLUE if (z + h) % 5 == 0 else SEA if z % 3 == 0 else GIANT, "it was where they did the iron for the gods", 446, 1130) for h in range(4) for z in range(15 - 3 * h) for q in [math.tau * z / (15 - 3 * h)] if np.linalg.norm(fg + P(math.cos(q) * (190 - 34 * h), -40 + 52 * h, math.sin(q) * (190 - 34 * h))) < 1110]
    for n in range(26): a = 2.399 * n; p = fg + P(math.cos(a) * (20 + 7 * n), 180 + 17 * n, math.sin(a) * (20 + 5 * n)); (fill(w, p, P(math.cos(a), 0.3, math.sin(a)), UP, (17, 14, 38), W.BLUE if n % 3 == 0 else SUN, "there were all sparks", 446, 1130) if np.linalg.norm(p) < 1115 else None)
    for n, (x, z) in enumerate(((60, -760), (420, -640), (-260, -690))): c = P(x, -660 - 20 * n, z); tube(w, [c - X * 90, c - UP * 10, c + X * 90], [16, 42, 18], SUN, "mind the island", 8, 40, lambda t, k: W.BLUE if k % 3 == 0 else SUN); rod(c, c + UP * 150, 13, W.BLUE, "mind the island", 40); [fill(w, c + P(20 + 20 * m, 60 + 36 * m, 0), P(0, 0, -1), UP, (76 - 20 * m, 10, 34), W.BLUE if m == 1 else SUN, "mind the island", 446, 1130) for m in range(3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put the boy on his shoulders", "somebody had put his eyes out", "the sun came up", "he had been very rude", "mind the island", "there were all sparks", "he was so big", "it was where they did the iron for the gods")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "giant": eye([0, 160, -2050], [0, 40, 0], 78),
    "boy": eye([420, 780, -1500], [100, 380, 0], 68),
    "forge": eye([-820, -40, -1500], [-240, -80, 0], 74),
}
PARTS = {"nucleus": "Swings", "membrane": "Breakers", "cytoplasm": ("Spark", "even"), "sky": "Heavysea"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lantern", "Charge", 3), ("Crab", "Mass", 2))]
HIVES = []
