"""He is in a boat and he is going down the drain.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadhadthemfloodsevenriversintoit"
SEED = 3893
NAME = "He Did the Drains Himself and Then He Went Along in a Boat"
DESCRIPTION = "It is a boat and it is under the road. And he was the emperor's best friend and he could have had any job. And he said that he would do the drains. And nobody could believe it. And he had them all cleaned out, he let seven rivers go down there all at once, and it all came out, there was a lot of it. And there were some spoons. And then when it was clean he got in a boat, and somebody rowed him, and he went all the way along underneath with a light, and he looked at the ceiling. And it was so big that a cart with hay on could go down there. And he came out at the end in the river, and everybody was there. And he did five hundred fountains as well. And it is still going, it is two thousand years, and it is still the drain."
SUBJECT = "Marcus Agrippa rows through the Cloaca Maxima in 33 BC after cleaning the sewers of Rome, seven streams flushed, aedile, fountains, outlet on the Tiber"
ORIGIN = {
    "maker": "a man with an oar, who is being quite careful",
    "today": "duck",
    "needs": "a spoon, somebody had dropped it",
}
ROMAN, WATER, BRICK = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it is the drain and it is round at the top, and you could get a cart down it
    for i in range(17):
        z = -760 + 95 * i
        for n in range(19):
            b = math.radians(-14 + 208 * n / 18); q = P(math.cos(b) * 640, -60 + math.sin(b) * 640, z); 
            if np.linalg.norm(q) > 1095: continue
            if i % 4 == 2 and 7 < n < 11: continue
            fill(w, q, P(math.cos(b), math.sin(b), 0), Z, (104 if n % 1 == 0 else 90, 13 if i % 4 else 24, 87), W.BLUE if (2 * n + 3 * i) % 9 == 0 else ROMAN if i % 4 == 0 else BRICK, "it was so big that a cart could go down it", 446, 1130)
    # the way in has got three rings of stones round it
    for m in range(3): R = 650 + 72 * m; k = 23 + 2 * m; [fill(w, q, -Z, P(math.cos(b), math.sin(b), 0), (math.pi * 1.1 * R / k * 0.88, 44 - 6 * m, 62), W.BLUE if n % 4 == m else ROMAN if m % 2 == 0 else BRICK, "you came out in the river", 446, 1130) for n in range(k) for b in [math.radians(-9 + 198 * n / (k - 1))] for q in [P(math.cos(b) * R, -60 + math.sin(b) * R, -780 + 30 * m)] if np.linalg.norm(q) < 1112]
    # he let seven rivers go down it
    for j_ in range(7):
        s_ = -1 if j_ % 2 else 1; z = -560 + 190 * j_; y0 = 170 + 40 * (j_ % 3)
        [fill(w, q, W.unit(P(-s_, 0.7 * (m < 3), 0)), W.unit(P(-s_ * 0.55 * (4 - m) / 4 if m < 4 else 0, -1, 0)), (71, 13, 74), W.BLUE if (m + v) % 3 == 0 else WATER, "he let seven rivers go down it", 446, 1130) for v in range(2) for m in range(9) for q in [P(s_ * (596 - 26 * min(m, 4)), y0 - 76 * m, z + 78 * (v - 0.5))] if 458 < np.linalg.norm(q) < 1095]
        [fill(w, P(s_ * 612 , y0 + 74 * math.sin(b) + 10, z + 100 * math.cos(b)), P(-s_, 0, 0), P(0, math.cos(b), -math.sin(b)), (26, 24, 56), ROMAN, "he let seven rivers go down it", 446, 1130) for b in [math.pi * n / 5 for n in range(6)] if np.linalg.norm(P(s_ * 612, y0, z)) < 1050]
    # the water, it has been cleaned
    for r in range(18):
        for i in range(12): x, z = (i - 5.5) * 100, -860 + 100 * r; q = P(x, -530 + 13 * math.sin(i * 1.3 + r * 0.9), z); (fill(w, q, W.unit(P(0.12 * math.cos(i * 1.3 + r * 0.9), 1, 0.1 * math.sin(r))), Z, (90, 11, 93), W.BLUE if (i + 2 * r) % 5 == 0 else WATER, "it was all clean and he had done it", 446, 1130) if np.linalg.norm(q) < 1110 else None)
    # there he is, in the boat
    c = P(0, -500, -720)
    for m in range(4):
        for n in range(26): b = math.tau * n / 26; k = 0.62 + 0.13 * m; fill(w, c + P(math.cos(b) * 330 * k, 28 * m + 50 * abs(math.cos(b)) ** 3, math.sin(b) * 135 * k), W.unit(P(math.cos(b) * 0.5, -0.5, math.sin(b))), W.unit(P(-math.sin(b) * 330, 0, math.cos(b) * 135)), (27, 13, math.tau * (math.hypot(math.sin(b) * 330, math.cos(b) * 135)) * k / 26 * 0.88), W.BLUE if m == 2 and n % 2 else ROMAN if m == 3 else BRICK, "he went along it in a boat", 446, 1130)
    q = c + P(60, 30, 0); man(w, q, UP, W.unit(P(-0.5, 0, -0.85)), ROMAN, 1.4, ((0.5, 2.3), (0.4, 0.4)), 0.1, part="he was the emperor's best friend"); hd(q + UP * 274, 42, W.unit(P(-0.5, 0, -0.85)), W.BLUE, BRICK, "he was the emperor's best friend", False); [fill(w, q + UP * (60 + 40 * m) + P(40, 0, 40), W.unit(P(1, 0, 0.8)), UP, (92, 13, 37), W.BLUE if m == 0 else ROMAN, "he was the emperor's best friend", 446, 1130) for m in range(4)]
    t_ = q + UP * 350 + P(-60, 0, -80); rod(t_ - UP * 130, t_, 19, BRICK, "he had a look at the ceiling", 42); ball(t_ + UP * 42, P(36, 54, 36), ROMAN, "he had a look at the ceiling", 22, 13)
    q = c + P(-150, 40, 0); f = X; sit(w, q, f, BRICK, 1.35, ((1.0, 1.0), (1.0, 0.9)), "somebody else did the rowing"); hd(q + UP * 165, 36, f, W.BLUE, ROMAN, "somebody else did the rowing", False); [rod(q + P(90, 90, e * 50), q + P(-30, -40, e * 290), 17, W.BLUE if e > 0 else ROMAN, "somebody else did the rowing", 52) for e in (-1,)]
    # on the top there is only the street, and there is a cart with hay on it
    for i in range(9): [fill(w, q, W.unit(P(0, 1, 0)), X, (89, 13, 90), W.BLUE if (i + j_) % 4 == 0 else BRICK if (i + j_) % 2 else ROMAN, "nobody on the top knew", 446, 1130) for j_ in range(5) for q in [P((i - 4) * 97, 690, -390 + 97 * j_)] if np.linalg.norm(q) < 1105]
    c = P(120, 720, -220); beast(w, c + P(-280, 0, 0), UP, -X, BRICK, 1.2, legs=70, neck=(40, 60), ears=24, nose=44, tail=((-20, -10), (-24, -50)), horns=BRICK, part="nobody on the top knew"); ball(c + P(20, 170, 0), P(150, 92, 96), ROMAN, "nobody on the top knew", 44, 13); [[fill(w, c + P(20 + math.cos(b) * 70, 74 + math.sin(b) * 70, e * 112), Z, P(-math.sin(b), math.cos(b), 0), (21, 19, 35), W.BLUE if n % 3 == 0 else BRICK, "nobody on the top knew", 446, 1130) for n in range(11) for b in [math.tau * n / 11]] for e in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was the emperor's best friend", "he had a look at the ceiling", "somebody else did the rowing", "he went along it in a boat", "nobody on the top knew")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "drain": eye([0, 100, -1950], [0, 0, 0], 66),
    "boat": eye([-450, -200, -1700], [0, -400, -650], 42),
    "cart": eye([-420, 1650, -1500], [0, 760, -200], 42),
}
PARTS = {"nucleus": "Lightship", "membrane": "Icicles", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Podiceps", "Time", 4), ("Mudskipper", "Charge", 4), ("Caddis", "Mass", 4), ("Salamander", "Space", 4), ("Puffin", "Charge", 4))]
HIVES = []
