"""It has come from Boston and there is a fish in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theydidnotknowwhattodowithitandhemadethemapudding"
SEED = 3827
NAME = "He Sent Them a Ship Full and They Did Not Know What It Was"
DESCRIPTION = "It is a pond and it is on a ship. Frederic Tudor, in Boston. It was in 1806, and he was twenty two, and his brother said for a joke, why do we not sell the ice off the pond. And he did not think that it was a joke. And everybody laughed at him in the paper. They said that they hoped it would not be a slippery speculation. He had to buy a ship because nobody would carry it. And he took a hundred and thirty tons of it to Martinique, where it was very hot, and they had never seen any. And they did not know what to do with it. They took it home and they put it in the sun, and they put it in water, and they put it in salt, and they came back and said that it had gone. So he made them some ice cream. And he went to prison for owing money, twice. And then he found out about sawdust. And a man made him a plough with teeth, and a horse pulled it up and down the pond, and it cut it all in squares. And he sent it to Calcutta. It was four months, and it went across the middle of the world two times. And only a third of it had melted. And there was a man who lived by one of the ponds, and he wrote it down in a book, that they were drinking his water in India."
SUBJECT = "frederic tudor the ice king, harvesting ice from new england ponds and shipping it to martinique and calcutta"
ORIGIN = {
    "maker": "a brother who was only joking",
    "today": "there was a hundred and thirty tons and there is still some",
    "needs": "sawdust, and a bit more sawdust",
}
SHIP, ICE_, SHORE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it is a pond and it is on a ship, and the core is packed in it
    for i in range(-6, 7):
        for m in range(8):
            for z in (-1, 1):
                x = 124 * i; t = m / 7; hw = 250 + 210 * math.sin(math.pi * t / 2); sh = 1 - 0.55 * (abs(x) / 800) ** 2.4; q = P(x * (0.88 + 0.12 * t), -520 + 84 * m - 0 + 60 * (abs(x) / 800) ** 2 * t, z * hw * sh)
                if z < 0 and abs(i) < 5 and m > 1: continue
                if 455 < np.linalg.norm(q) < 1090: fill(w, q, W.unit(P(0.6 * (x / 800) ** 3, -0.35 * (1 - t), z)), X, (80, 13, 118), W.BLUE if m == 5 or (i + m) % 7 == 0 else SHIP, "he had to buy a ship because nobody would carry it", 446, 1130)
    for i in range(-6, 7):
        for z in range(-1, 2): q = P(122 * i, -600, 122 * z); fill(w, q, -UP, X, (116, 14, 116), SHIP if (i + z) % 3 else W.BLUE, "he had to buy a ship because nobody would carry it", 446, 1130)
    # and it is cut in squares, you can see it, they have left the side open
    for i in range(-4, 5):
        for m in range(8):
            q = P(118 * i, -430 + 104 * m, -390 + 20 * ((i + m) % 2))
            if np.linalg.norm(q[:2]) < 440 or np.linalg.norm(q) > 1000 or (m > 5 and abs(i) < 3): continue
            for d_, u_, sz in ((-Z, UP, (92, 13, 104)), (UP, X, (104, 13, 90)), (X, UP, (92, 13, 90))): fill(w, q + d_ * (52 if d_ is not UP else 46), d_, u_, sz, W.BLUE if (i * 2 + m) % 5 == 0 else ICE_, "it cut it all in squares", 446, 1130)
    for (x, h_, k_) in ((-430, 880, 0), (330, 940, 1)):
        top = math.sqrt(1060 ** 2 - x * x); tube(w, [P(x, 420, 60), P(x, top - 40, 60)], [26, 14], SHORE, "it was four months and it went across the middle twice", 7, 60)
        for lv, (y, hw) in enumerate(((560, 230), (790, 170))):
            for j_ in range(-3, 4):
                for m in range(3): q = P(x + hw / 3 * j_, y + 62 * m, 20 - 60 * math.sin(math.pi * (m + 0.5) / 3) - 16 * math.cos(j_ / 3 * 1.5)); (fill(w, q, W.unit(P(0.12 * j_, 0.4 * (m - 1), -1)), UP, (58, 9, hw / 3 * 0.92), W.BLUE if (j_ + m) % 4 == 0 else SHORE, "it was four months and it went across the middle twice", 446, 1130) if np.linalg.norm(q) < 1080 else None)
    # they took it home and they put it in the sun, and it has gone
    for n in range(6):
        for m in range(18): R = 480 + 104 * n; a = math.radians(-180 + 180 * (m + 0.5) / 18); 
    for r in range(6): R = 330 + 118 * r; k = round(math.tau * R / 118); [fill(w, P(math.cos(a) * R, -880 + 8 * math.sin(5 * a + r), math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (110, 10, math.tau * R / k * 0.92), W.BLUE if (n + r) % 7 == 0 else SHORE if math.sin(a) < 0.12 else ICE_, "it was very hot and they had never seen any", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 880) < 1108]
    for x, z, C_ in ((-460, -430, SHIP), (-60, -560, ICE_)): b = P(x, -865, z); g = W.unit(P(0.6 if x < -200 else -0.75, 0, -0.75)); man(w, b, UP, g, C_, 1.55, ((1.0, 1.6), (1.4, 2.9)), 0.4, part="they said that it had gone"); hd(b + UP * 304, 47, W.unit(g - UP * 0.4), W.BLUE, SHORE, "they said that it had gone")
    t0 = P(-270, -800, -560); disc(t0, UP, 74, SHIP, "they said that it had gone", 28, 12); rod(t0 - UP * 10, t0 - UP * 66, 18, SHIP, "they said that it had gone", 30); [fill(w, t0 + P(40 * math.cos(1.3 * i) * (i % 3) / 2, 12, 40 * math.sin(1.3 * i) * (i % 3) / 2), UP, X, (22, 9, 22), ICE_, "they said that it had gone", 446, 1130) for i in range(7)]; [ball(t0 + P(60 + 4 * i, -16 - 24 * i, -44), 9 - i, ICE_, "they said that it had gone", 9, 9) for i in range(3)]
    # so he made them some ice cream
    b = P(480, -865, -420); g = W.unit(P(-0.65, 0, -0.76)); s_ = np.cross(UP, g); man(w, b, UP, g, SHORE, 1.75, ((1.2, 2.3), (0.9, 1.4)), 0.3, part="so he made them some ice cream"); h = b + UP * 343; hd(h, 53, g, W.BLUE, SHIP, "so he made them some ice cream"); tube(w, [h + UP * 36, h + UP * 48, h + UP * 130], [82, 50, 52], SHORE, "so he made them some ice cream", 10, 34, lambda t, k: W.BLUE if 0.25 < t < 0.45 else SHORE); ic = b + UP * 372 + g * 170 + s_ * 40; tube(w, [ic - UP * 96, ic - UP * 50, ic], [22, 20, 58], W.BLUE, "so he made them some ice cream", 9, 28); [ball(ic + UP * (30 + 40 * (i == 2)) + s_ * 34 * (0 if i == 2 else 2 * i - 1), 40, (ICE_, SHIP, ICE_)[i], "so he made them some ice cream", 21, 9) for i in range(3)]
    # and a horse pulled a plough up and down the pond, that is at home, behind
    for i in range(-5, 6):
        for j_ in range(3): q = P(116 * i, -700, 560 + 116 * j_); (fill(w, q, UP, X, (106, 26, 106), W.BLUE if (i + j_) % 5 == 0 else ICE_, "it cut it all in squares", 446, 1130) if np.linalg.norm(q) < 1090 else None)
    beast(w, P(60, -610, 640), UP, X, SHORE, 1.7, legs=70, neck=(70, 90), ears=30, nose=48, trim=W.BLUE, part="a horse pulled a plough up and down the pond"); [rod(P(-60 - 60 * i, -650, 640), P(-60 - 60 * i, -580 - 0 * i, 640), 16, SHIP, "a horse pulled a plough up and down the pond", 40) for i in range(4)]; rod(P(-20, -560, 640), P(-330, -540, 640), 20, SHIP, "a horse pulled a plough up and down the pond", 52)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "so he made them some ice cream", "they said that it had gone", "a horse pulled a plough up and down the pond", "it was four months and it went across the middle twice")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "icecream": eye([350, -300, -1750], [330, -620, -460], 46),
    "gone": eye([-350, -350, -1750], [-260, -680, -520], 44),
    "ship": eye([-600, 600, -1650], [0, 100, 0], 66),
}
PARTS = {"nucleus": "Icecreamvan", "membrane": "Buoys", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1},
    {"species": "Hoodia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Seal", "Mass", 2), ("Octopus", "Space", 4), ("Eunice", "Time", 4), ("Chimaera", "Charge", 4), ("WhaleShark", "Charge", 2))]
HIVES = []
