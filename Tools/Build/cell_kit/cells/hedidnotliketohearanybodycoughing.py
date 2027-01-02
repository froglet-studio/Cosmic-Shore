"""It is an egg and there are forty nine more in the pan.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hedidnotliketohearanybodycoughing"
SEED = 3610
NAME = "He Did Them Fifty at a Time to Save on the Fire"
DESCRIPTION = "He was a painter and he lived by himself. And he did not let anybody sweep up, and he did not let anybody do the garden, and he said that you should leave it, it knows what it is doing. And there was a fig tree and it had come in at the window. And you boil glue, if you are a painter, you have it going in a pot. And he thought, that is a waste of hot water. And so he put his eggs in. And he did not do six, he did fifty, and he had them in a basket. And that was what he had, he had an egg, and he walked about with it, and he had another egg. And he did not like it when babies cried, and he did not like it when people coughed, and he did not like bells, and he did not like thunder, and if there was thunder then he got in the corner with his coat over his head. And he did like rain, when it comes straight down off a roof. And he looked at walls where somebody had been sick, and he saw horses in them, and battles. And he did a dragon, and it is a bit like a dog, and everybody feels sorry for it."
SUBJECT = "Piero di Cosimo, the Florentine painter who boiled fifty eggs at a time in his glue pot, never had his rooms swept or garden pruned, and feared thunder, in Vasari's Lives; the Perseus and Andromeda dragon."
ORIGIN = {
    "maker": "somebody who did not want to waste the hot water",
    "today": "forty nine of them are done",
    "needs": "it to stop thundering",
}
POT, HIM, EGG = W.TEAMS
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
    for r in range(9):                                                        # and he put his eggs in with the glue, and it was fifty: the core is one of them
        ph = math.radians(168 - 9.6 * r); R0 = 640; k = max(7, round(math.tau * 760 * math.sin(ph) / 104))
        for j in range(k): a = math.tau * (j + 0.5 * (r % 2)) / k; q = P(math.sin(ph) * math.cos(a) * 790, math.cos(ph) * 640 - 60, math.sin(ph) * math.sin(a) * 790); nn = W.unit(P(q[0] / 790, (q[1] + 60) / 640, q[2] / 790)); (fill(w, q, nn, P(-math.sin(a), 0, math.cos(a)), (104, 7, math.tau * 790 * math.sin(ph) / k * 0.94), W.BLUE if (j + r * 2) % 9 == 0 else POT, "you have it going in a pot if you are a painter", 446, 1130) if np.linalg.norm(q) < 1106 else None)
    for j in range(44): a = math.tau * j / 44; fill(w, P(math.cos(a) * 815, 14, math.sin(a) * 815), UP, P(-math.sin(a), 0, math.cos(a)), (74, 26, 108), W.BLUE if j % 4 == 0 else POT, "you have it going in a pot if you are a painter", 446, 1130)
    for e in (-1, 1): tube(w, [P(e * 830, -20, -60), P(e * 985, -20, -80), P(e * 1000, -170, -80), P(e * 860, -210, -70)], [34, 34, 34, 34], POT, "you have it going in a pot if you are a painter", 7, 44, lambda t, k: W.BLUE if k % 3 == 0 else POT)
    for n in range(19):                                                       # and he did not do six, he did fifty
        a = n * W.GOLDEN; R = 560 + 150 * ((n * 0.7549) % 1); c = P(math.cos(a) * R, 70 + 60 * ((n * 0.5698) % 1), math.sin(a) * R); tl = W.unit(P(math.sin(n * 2.1) * 0.6, 1, math.cos(n * 1.7) * 0.6)); t1, t2 = W.tangent_pair(tl)
        for v in range(34):
            q = np.array(W.fibonacci(34)[v], float); p = c + (t1 * q[0] * 62 + t2 * q[2] * 62 + tl * q[1] * (92 if q[1] > 0 else 72)); nn = W.unit(t1 * q[0] + t2 * q[2] + tl * q[1] * 0.75); (fill(w, p, nn, W.tangent_pair(nn)[0], (44, 14, 44), W.BLUE if q[1] > 0.72 else EGG, "he did not do six and he did fifty", 446, 1130) if np.linalg.norm(p) > 485 else None)
    for n in range(14):                                                       # the fire
        a = math.radians(-168 + 156 * n / 13); b = P(math.cos(a) * 520, -960 + 0 * n, math.sin(a) * 460); [fill(w, b + P(26 * math.sin(m * 1.3 + n), 52 * m, 0), P(math.cos(a), 0, math.sin(a)), P(0.3 * math.cos(m * 1.3 + n), 1, 0), (64 - 12 * m, 24, 56), W.BLUE if m == 0 else HIM if (m + n) % 3 == 0 else EGG, "he did not like to waste the fire", 446, 1130) for m in range(3 + n % 2) if np.linalg.norm(b + UP * 52 * m) < 1100 and np.linalg.norm(b + UP * 52 * m) > 700]
    for n, (x, z) in enumerate(((-600, -640), (640, -600))):                  # he in the corner with his coat over his head; and here he is again, having an egg
        c = P(x, -780, z) * 0.95
        if n: man(w, c, UP, W.unit(P(-0.5, 0.2, -0.8)), HIM, 2.3, ((1.3, 2.3), (1.2, 1.2)), 0.1, part="he walked about with an egg"); hd(c + UP * 442, 74, P(-0.4, 0.2, -0.8), W.BLUE, HIM, "he walked about with an egg"); ball(c + P(-190, 440, -170), (40, 52, 40), EGG, "he walked about with an egg", 20, 13, lambda q: W.BLUE if q[1] > 0.6 else EGG)
        else:
            for r in range(6): [fill(w, c + P(math.cos(q) * (70 + 24 * r), 330 - 66 * r, math.sin(q) * (70 + 24 * r)), P(math.cos(q), 0.4, math.sin(q)), P(-math.sin(q), 0, math.cos(q)), (74, 18, math.tau * (70 + 24 * r) / 11 * 0.93), W.BLUE if (z_ + r) % 5 == 0 else HIM, "he got in the corner with his coat over his head", 446, 1130) for z_ in range(11) for q in [math.tau * z_ / 11] if np.linalg.norm(c + P(math.cos(q) * (70 + 24 * r), 330 - 66 * r, math.sin(q) * (70 + 24 * r))) < 1106]
            [ball(c + P(50 + 44 * e, 250, -170), 21, EGG, "he got in the corner with his coat over his head", 12, 11) for e in (-1, 1)]
    br = [P(960, 420, -100), P(820, 640, -130), P(560, 800, -170), P(230, 850, -210), P(-120, 800, -240)]                   # there was a fig tree and it had come in at the window
    tube(w, br, [44, 40, 34, 28, 18], HIM, "there was a fig tree and it had come in at the window", 8, 54, lambda t, k: W.BLUE if k % 5 == 0 else HIM)
    for n in range(9): t = (n + 0.5) / 9; i = min(3, int(t * 4)); b = br[i] + (br[i + 1] - br[i]) * (t * 4 - i); d = W.unit(P(0.4 * math.sin(n * 2.0), -1 if n % 2 else 0.8, -0.4)); [fill(w, b + d * 96 + X * 58 * v + UP * -abs(v) * 14, P(0, 0.2, -1), d + X * 0.4 * v, (54, 13, 96 - 22 * abs(v)), W.BLUE if v == 0 else POT, "there was a fig tree and it had come in at the window", 446, 1130) for v in (-1, 0, 1) if 485 < np.linalg.norm(b + d * 96) < 1090]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a fig tree and it had come in at the window", "he got in the corner with his coat over his head", "he walked about with an egg", "he did not do six and he did fifty", "you have it going in a pot if you are a painter")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pot": eye([0, 300, -2050], [0, 0, 0], 82),
    "eggs": eye([260, 900, -1380], [0, 40, 0], 72),
    "corner": eye([-420, -300, -1700], [-60, -260, -60], 70),
}
PARTS = {"nucleus": "Clutch", "membrane": "Thistles", "cytoplasm": ("Eggshell", "even"), "sky": "Cloister"}
FLORA = [
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Charge", 4), ("Colugo", "Time", 4), ("Mouse", "Mass", 3), ("Draco", "Space", 4), ("Spoonwing", "Time", 4))]
HIVES = []
