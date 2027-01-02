"""He carried the water, and he was winning.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hisfriendsgavehimredeggsandaglassofwine"
SEED = 3728
NAME = "He Stopped for a Glass of Wine and He Asked Who Was Ahead"
DESCRIPTION = "It was the first one there had ever been, and it was twenty five miles, and it was hot. And they had won nothing at all, and it was their own country, and there were eighty thousand people in the seats and they were very quiet. And he was a man who carried water. And he ran it every day at the side of his mule. And they set off. And there was a Frenchman, and he went off like a rabbit, and there was an Australian, and there was an American. And he went along. And he came to his own village, and his stepfather was standing at the side of the road with a glass of wine, and he stopped, and he had it. And he said, who is in front. And they told him. And he wiped his mouth. And he said, I will catch them up. And the Frenchman lay down, and the American lay down, and the Australian hit somebody. And a man came in the stadium on a horse, covered with dust, and he shouted, it is a Greek. And there he was in the gate, and he was very small. And the whole place stood up. And two princes jumped down and they ran at the side of him all the way to the end, in their boots. And the king said that he could have anything that he wanted. And he thought about it. And he said, I would like a better cart, for the water."
SUBJECT = "Spyridon Louis, the water carrier from Marousi who won the first Olympic marathon at Athens in 1896."
ORIGIN = {
    "maker": "a man who carried water, on foot, beside his mule",
    "today": "twenty five miles, and he had a drink on the way",
    "needs": "a better cart",
}
PEOPLE, HIM, STONE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # there were eighty thousand people in the seats, and it is a horseshoe and it is open at the front
    for r in range(7):
        R = 560 + 70 * r; y = -430 + 78 * r; k = round(math.radians(290) * R / 104)
        for n in range(k):
            a = math.radians(-55 + 290 * (n + 0.5) / k); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); L = math.radians(290 / k) * R * 0.93
            if n % (k // 9) == 0: fill(w, o * R + UP * (y + 14), UP, t, (62, 30, L), W.BLUE, "eighty thousand people in the seats", 446, 1130); continue
            fill(w, o * R + UP * y, UP, t, (64, 8, L), STONE, "eighty thousand people in the seats", 446, 1130)
            if r < 6: ball(o * (R + 4) + UP * (y + 50), P(25, 36, 25), (PEOPLE, PEOPLE, HIM, PEOPLE, W.BLUE)[(n * 3 + r) % 5], "eighty thousand people in the seats", 27, 11)
    # and there he was in the gate, and he was very small, and he is the one in front
    G_ = P(0, 0, -1); c = P(90, -760, -560); man(w, c, UP, G_, HIM, 2.1, ((1.4, 1.6), (0.4, 0.6)), 1.3, part="and there he was in the gate"); h = c + UP * 412; hd(h, 70, G_, W.BLUE, HIM, "and there he was in the gate"); [fill(w, c + UP * (230 + 62 * m) + G_ * 66, G_, X, (52, 12, 78), W.BLUE, "and there he was in the gate", 446, 1130) for m in range(2)]
    # two princes jumped down and they ran at the side of him in their boots
    for e in (-1, 1):
        b = c + P(300 * e, -10, 90); man(w, b, UP, G_, STONE, 2.0, ((1.3, 1.5), (0.5, 0.6)), 1.2, part="two princes jumped down"); h = b + UP * 392; hd(h, 62, G_, W.BLUE, STONE, "two princes jumped down"); tube(w, [h + UP * 48, h + UP * 60, h + UP * 170], [92, 54, 60], PEOPLE, "two princes jumped down", 9, 40, lambda t, k: W.BLUE if 0.35 < t < 0.6 else PEOPLE)
    # the road, and it came all the way from his own village
    for n in range(44):
        a = math.radians(-92 - 312 * n / 43); R = 560 + 6.5 * n; o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); y = -770 + 6 * n if n < 30 else -590 - 0 * n
        for j_ in (-1, 0, 1): fill(w, o * (R + 92 * j_) + UP * (-790 + 3 * n), UP, t, (87, 9, math.radians(312 / 43) * R * 0.93), W.BLUE if j_ == 0 and n % 2 else PEOPLE if j_ == 0 else HIM if n % 6 == 0 else STONE, "it was twenty five miles and it was hot", 446, 1130)
    # his stepfather was standing at the side of the road with a glass of wine
    b = P(-690, -700, -430); g = W.unit(P(0.75, 0, -0.55)); man(w, b, UP, g, PEOPLE, 1.9, ((1.4, 2.2), (0.6, 0.7)), 0.0, part="he stopped for a glass of wine"); hd(b + UP * 372, 60, g, W.BLUE, HIM, "he stopped for a glass of wine"); q = b + UP * 380 + g * 190 - np.cross(UP, g) * 40
    tube(w, [q, q + UP * 12, q + UP * 90, q + UP * 120, q + UP * 215], [54, 12, 14, 62, 76], W.BLUE, "he stopped for a glass of wine", 10, 34, lambda t, k: HIM if t > 0.7 else W.BLUE)
    # and the water, and the mule
    m0 = P(660, -640, -470); f = W.unit(P(-0.6, 0, -0.8)); beast(w, m0, UP, f, PEOPLE, 1.45, neck=(62, 74), ears=62, nose=48, part="the water and the mule", trim=HIM); s_ = np.cross(UP, f)
    for e in (-1, 1): tube(w, [m0 + s_ * 120 * e + UP * 210 - UP * 100, m0 + s_ * 130 * e + UP * 170, m0 + s_ * 120 * e + UP * 230], [44, 62, 44], HIM, "the water and the mule", 9, 38, lambda t, k: W.BLUE if 0.4 < t < 0.6 else HIM)
    # a pole, and they ran up the flag, and it went up all over again
    for e in (-1, 1):
        q = P(600 * e, 100, 200); tube(w, [q, q + UP * 640], [15, 11], STONE, "they ran up the flag", 6, 66)
        for i in range(8): [fill(w, q + UP * (610 - 36 * j_) + X * e * (-38 - 44 * i) + Z * 26 * math.sin(i * 0.9), -Z, X, (32, 10, 40), HIM if j_ % 2 == 0 else W.BLUE, "they ran up the flag", 446, 1130) for j_ in range(7)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and there he was in the gate", "he stopped for a glass of wine", "two princes jumped down", "the water and the mule")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "gate": eye([-120, -300, -1650], [80, -500, -450], 56),
    "wine": eye([-100, -200, -1500], [-600, -430, -400], 52),
    "mule": eye([200, -250, -1500], [640, -460, -430], 54),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Climbers", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "DevilsClaw", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "DragonTree", "element": "Time", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Baobab", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ostrich", "Space", 2), ("Myrmecocystus", "Charge", 4), ("Vinegaroon", "Mass", 4), ("Phrynosoma", "Time", 4), ("Lion", "Mass", 2))]
HIVES = []
