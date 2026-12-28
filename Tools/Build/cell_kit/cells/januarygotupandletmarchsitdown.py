"""It is a fire and there are twelve of them sitting round it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "januarygotupandletmarchsitdown"
SEED = 3443
NAME = "He Let March Have the Stick for a Minute"
DESCRIPTION = "It was January, and her stepmother said that she wanted some violets. And she said, it is January. And her stepmother shut the door. So she went up through the snow, and she could not see anything, and then there was a light right up at the top. And it was a fire, and there were twelve people sitting round it on twelve stones. And three of them were old, and three of them were not so old, and three of them were young, and three of them were only children really. And the oldest one had got the stick. And she said, please can I get warm. And he said, what are you doing up here. And she said, I have got to get some violets. And he said, it is January. And then he got up, and he went round to the other side, and he gave the stick to March, and he said, you have my chair for a minute. And March waved it over the fire. And the snow went, and there was grass, and she had to be quick. And then it was strawberries that she wanted. So June had a go. And then her stepsister went up to get some for herself. And he said, what do you want. And she said, what has it got to do with you."
SUBJECT = "The Twelve Months, a Slovak and Czech fairy tale of Bozena Nemcova: Maruska and Holena, violets, strawberries and apples in winter, the twelve months sit around a fire on the glass mountain and pass the staff."
ORIGIN = {
    "maker": "all twelve of them, they take it in turns",
    "today": "March has got the chair, but only for a minute",
    "needs": "somebody who says please",
}
COLD, WARM, FIRE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    def yr(a): return (math.degrees(a) + 90) % 360                            # twelve people on twelve stones
    for n in range(12):
        a = math.radians(-90 + 15 + 30 * n); fr = a < math.radians(10) or n > 10; R = 800; d = P(math.cos(a), 0, math.sin(a)); c = d * R + UP * (-700 if n in (0, 11) else -560 if n in (1, 10) else -430 if n in (2, 9) else -330); D = (COLD, W.BLUE, WARM, WARM, WARM, FIRE, FIRE, FIRE, WARM, COLD, COLD, W.BLUE)[n]
        for h in range(9):
            y = c[1] - 60 - 78 * h
            if y > -960 and np.linalg.norm(P(c[0], y, c[2])) < 1080: [fill(w, P(c[0], y, c[2]) + P(math.cos(q), 0, math.sin(q)) * (118 + 12 * (h % 2)), P(math.cos(q), 0.1, math.sin(q)), UP, (76, 26, 74), W.BLUE if h == 0 and i % 2 else COLD if n in (0, 1, 9, 10, 11) else WARM if n < 5 else FIRE, "on twelve stones", 446, 1130) for i, q in enumerate([math.tau * z / 9 for z in range(9)])]
        if n != 2: sit(w, c, -d, D, 2.5 if n in (9, 10, 11) else 2.2 if n > 5 else 1.9, ((0.9, 0.9), (0.9, 0.7)), "twelve people sitting round it")
        hh = c + UP * (128 * (2.5 if n in (9, 10, 11) else 2.2 if n > 5 else 1.9)); [fill(w, hh + P(math.cos(q) * 58, 20, math.sin(q) * 58), P(math.cos(q), 0.4, math.sin(q)), UP, (40, 14, 50), (W.BLUE, COLD, W.BLUE, COLD, W.BLUE, WARM, WARM, FIRE, FIRE, FIRE, COLD, W.BLUE)[n], "three of them were old", 446, 1130) for q in [math.tau * z / 9 for z in range(9)]] if n != 2 else None
        if n in (9, 10, 11): [fill(w, hh - d * 56 + UP * (-40 - 40 * m), -d, UP, (56 - 13 * m, 13, 40), W.BLUE, "three of them were old", 446, 1130) for m in range(4)]
    a = math.radians(-15); mc = P(math.cos(a), 0, math.sin(a)) * 800 + UP * -430; man(w, mc, UP, W.unit(P(-1, 0, -0.1)), WARM, 3.0, ((1.0, 2.4), (1.1, 1.9)), 0.4, hat=FIRE, part="March waved it over the fire"); st = [mc + P(-150, 520, -60), P(420, 480, -300), P(120, 610, -330), P(-190, 640, -290)]; [rod(st[i], st[i + 1], 30, COLD, "March waved it over the fire", 50, 4) for i in range(3)]; ball(P(-230, 640, -280), 46, W.BLUE, "March waved it over the fire", 22, 14)
    for n in range(19):                                                       # it was a fire, right up at the top
        a = math.tau * n / 19 + 0.1; dn = math.sin(a) < -0.3; hgt = (3 if dn else 9 + (n * 5) % 5); x, z = math.cos(a) * 520, math.sin(a) * 520; [fill(w, P(x * (1 + 0.02 * h - 0.0052 * h * h * (h > 5)) + 34 * math.sin(h * 0.8 + n), -480 + 84 * h, z * (1 + 0.02 * h) + 24 * math.cos(h * 0.7 + n)), P(math.cos(a), -0.1, math.sin(a)), P(0.35 * math.cos(h * 0.8 + n), 1, 0), (112 * (1 - (h / (hgt + 0.6)) ** 1.6) + 14, 22, 82), W.BLUE if h == hgt - 1 else COLD if h == 0 else FIRE, "and it was a fire", 446, 1130) for h in range(hgt)]
    for n in range(11): a = math.tau * n / 11; tube(w, [P(math.cos(a) * 240, -470, math.sin(a) * 240), P(math.cos(a) * 560, -560, math.sin(a) * 560)], [46, 52], FIRE if n % 3 else COLD, "and it was a fire", 9, 60, lambda t, k: W.BLUE if t > 0.85 else WARM)
    for r in range(3, 12):                                                    # and the snow went, and there was grass
        R = 88 * r; k = round(math.tau * R / 90)
        for i in range(k):
            a = math.tau * i / k; y = -660 - 0.00032 * R * R; g_ = math.cos(a + math.radians(35)) > 0.35 + 0.1 * math.sin(r * 2); p = P(math.cos(a) * R, y, math.sin(a) * R)
            if np.linalg.norm(p) < 1105: fill(w, p, UP + P(math.cos(a), 0, math.sin(a)) * 0.0006 * R, P(-math.sin(a), 0, math.cos(a)), (84, 20, 84), WARM if g_ else W.BLUE if (i + r) % 3 == 0 else COLD, "and the snow went, and there was grass" if g_ else "she went up through the snow", 446, 1130)
    for n in range(13): a = math.radians(-78 + 6.0 * n); R = 540 + 300 * ((n * 0.618) % 1); c = P(math.cos(a) * R, -640 - 0.00032 * R * R, math.sin(a) * R); rod(c, c + UP * 60, 11, WARM, "she had got to get some violets", 30); [fill(w, c + UP * 78 + P(math.cos(q), 0, math.sin(q)) * 26, UP + P(math.cos(q), 0, math.sin(q)) * -0.5, P(math.cos(q), 0, math.sin(q)), (26, 9, 34), COLD, "she had got to get some violets", 446, 1130) for q in [math.tau * z / 5 for z in range(5)]]
    gl = P(60, -870, -610); man(w, gl, UP, W.unit(P(0.7, 0, 0.6)), FIRE, 1.7, ((1.1, 1.3), (1.2, 1.2)), 0.2, hat=W.BLUE, part="please can I get warm"); [fill(w, gl + P(110 + math.cos(q) * 34, 150 + 30 * h, math.sin(q) * 34), P(math.cos(q), 0, math.sin(q)), UP, (24, 9, 28), W.BLUE if h else WARM, "please can I get warm", 446, 1130) for h in range(2) for q in [math.tau * z / 8 for z in range(8)]]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "March waved it over the fire", "please can I get warm", "three of them were old", "twelve people sitting round it", "she had got to get some violets", "on twelve stones", "and it was a fire")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "stick": eye([620, 260, -1540], [160, 40, 0], 72),
    "girl": eye([-60, -480, -1660], [40, -420, 0], 66),
    "above": eye([-560, 1080, -860], [0, -80, 0], 82),
}
PARTS = {"nucleus": "Campfires", "membrane": "Fourseasons", "cytoplasm": ("Clover", "even"), "sky": "Sierra"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "GlacierMouse", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "WindPine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Skua", "Space", 3), ("Bison", "Mass", 2), ("Waxwing", "Space", 3), ("Seal", "Mass", 2), ("Badger", "Time", 4))]
HIVES = []
