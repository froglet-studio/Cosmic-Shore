"""It is a bicycle and one of the wheels is much too big.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadgotasparepairofsocksandaraincoatthatwasatent"
SEED = 3646
NAME = "He Went the Long Way and It Was Thirteen Thousand Miles"
DESCRIPTION = "He had only had it for a few weeks. And it was the sort with one very big wheel and one very little one, and you sit on the top, and if you stop you fall off. And he went out of San Francisco, and he had some socks, and a spare shirt, and a raincoat, and that was the tent as well. And there was not a road. And so he went along the railway, and there was a tunnel, and there was a train. And once there was a bridge and he had to hang off the side of it with the bicycle in his other hand. And he got to Boston. And nobody had done that. And he thought, I might as well go on. And he went across England, and he went across France, and he had a white hat like a soldier's. And in Turkey they made him ride it round and round for them, in every village, and he had not had his dinner. And in Persia the king rode along next to him on a horse, and he had all his men with him. And they would not let him in to one place, and they sent him all the way back. And in China they threw things. And he got to the sea and he got on a boat. And he had been going for nearly three years, and he had been round."
SUBJECT = "Thomas Stevens, the first person to cycle round the world, 1884 to 1886, on a Columbia penny-farthing from San Francisco across America, Turkey, Persia, India, China and Japan."
ORIGIN = {
    "maker": "a man with a spare pair of socks",
    "today": "he has got to the bit with the king",
    "needs": "the next road",
}
WHEEL, ROAD, SADDLE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for z_ in range(46):                                                      # it was the sort with one very big wheel: the core is the hub
        a = math.tau * z_ / 46; o = P(math.cos(a), math.sin(a), 0); [fill(w, o * R + Z * zz, nn if False else o, P(-math.sin(a), math.cos(a), 0), (sz, 24, math.tau * R / 46 * 0.96), W.BLUE if z_ % 6 == 0 and R < 700 else WHEEL, "it was the sort with one very big wheel", 446, 1130) for R, zz, sz in ((722, 0, 74), (686, -30, 26), (686, 30, 26))]
    for z_ in range(23):
        a = math.tau * z_ / 23; o = P(math.cos(a), math.sin(a), 0); [fill(w, o * (505 + 60 * m), Z, o, (13, 13, 56), W.BLUE if m else WHEEL, "it was the sort with one very big wheel", 446, 1130) for m in range(3)]
    fk = [P(30, 800, 0), P(20, 640, -130), P(0, 0, -150 - 0)]; [rod(P(20, 800, 70 * e), P(8, 500, 96 * e), 22, SADDLE, "you sit on the top and if you stop you fall off", 62) for e in (-1, 1)]
    bb = [P(20, 830, 0), P(-300, 770, 0), P(-640, 520, 0), P(-850, 130, 0), P(-930, -330, 0)]; tube(w, bb, [30, 32, 28, 26, 24], SADDLE, "you sit on the top and if you stop you fall off", 7, 58, lambda t, k: W.BLUE if k % 6 == 0 else SADDLE)
    for z_ in range(18): a = math.tau * z_ / 18; o = P(math.cos(a), math.sin(a), 0); c = P(-905, -510, 0); (fill(w, c + o * 150, o, P(-math.sin(a), math.cos(a), 0), (52, 22, 50), WHEEL, "it was one very little one", 446, 1130) if np.linalg.norm(c + o * 130) < 1110 else None); (fill(w, c + o * 84, Z, o, (12, 12, 74), W.BLUE, "it was one very little one", 446, 1130) if z_ % 3 == 0 else None)
    me = P(-90, 800, 0); sit(w, me, W.unit(P(1, 0, -0.25)), ROAD, 1.55, ((1.2, 1.0), (1.2, 1.0)), "he had a white hat like a soldier's"); hd(me + UP * 200, 52, P(0.9, 0, -0.4), W.BLUE, ROAD, "he had a white hat like a soldier's") if np.linalg.norm(me + UP * 200) < 1080 else None; [disc(me + UP * (240 + 20 * m), UP, 66 - 20 * m, W.BLUE, "he had a white hat like a soldier's", 26, 18) for m in range(2)]
    for e in (-1, 1): rod(P(60, 800, 0), P(110, 790, 190 * e), 18, SADDLE, "you sit on the top and if you stop you fall off", 60)
    [fill(w, P(-210 - 40 * v, 832, 62 * q), UP, X, (54, 44, 40), SADDLE if v else W.BLUE, "he had a raincoat and that was the tent as well", 446, 1130) for v in range(2) for q in (-1, 0, 1)]
    for i in range(64):                                                       # and he had been round: the road goes all the way round the world, under him
        a = math.tau * i / 64; o = P(math.cos(a), math.sin(a), 0)
        for v in range(-3, 4):
            q = o * 800 + Z * 86 * v; hill = 22 * math.sin(3 * a + v); 
            if abs(v) < 1 or not (-2.62 < ((a + math.pi) % math.tau - math.pi) < -0.52): continue
            p = o * (810 + hill) + Z * 86 * v; fill(w, p, -o, P(-math.sin(a), math.cos(a), 0), (80, 13, math.tau * 810 / 64 * 0.92), W.BLUE if (i + v) % 4 == 0 else ROAD, "there was not a road and so he went along the railway", 446, 1130)
        if -2.62 < ((a + math.pi) % math.tau - math.pi) < -0.52: fill(w, o * 806, -o, Z, (30, 24, 150), SADDLE, "there was not a road and so he went along the railway", 446, 1130)
    BL = lambda a_, z, h=0: P(math.cos(math.radians(a_)) * (790 - h), math.sin(math.radians(a_)) * (790 - h), z)
    def up(a_): return -P(math.cos(math.radians(a_)), math.sin(math.radians(a_)), 0)
    for n in range(9):                                                        # what he went past: domes, tents, palms and pagodas, standing on the road, pointing in at the core
        a_ = -148 + 14.5 * n; z = (-215, 215)[n % 2]; u = up(a_); al = np.cross(u, Z); c = BL(a_, z)
        if n % 3 == 0: [disc(c + u * (30 + 40 * m), u, 70 * math.cos(0.36 * m) , SADDLE if m % 2 else W.BLUE, "he went across France and Turkey and Persia and China", 30, 26) for m in range(4)]
        elif n % 3 == 1: [fill(w, c + u * (24 + 54 * m) , u, Z, (150 - 34 * m, 18, 150 - 34 * m), W.BLUE if m == 2 else SADDLE, "he went across France and Turkey and Persia and China", 446, 1130) for m in range(4)]
        else: rod(c, c + u * 150, 24, ROAD, "he went across France and Turkey and Persia and China", 50); [fill(w, c + u * 160 + (al * math.cos(q) + Z * math.sin(q)) * 48, u, al * math.cos(q) + Z * math.sin(q), (32, 13, 84), W.BLUE if z_ % 3 == 0 else ROAD, "he went across France and Turkey and Persia and China", 446, 1130) for z_ in range(6) for q in [math.tau * z_ / 6]]
    hb = P(640, -560, -430); beast(w, hb, UP, X, SADDLE, 1.7, part="the king rode along next to him on a horse", trim=W.BLUE); sit(w, hb + UP * 270, X, WHEEL, 1.1, ((1.1, 1.0), (1.0, 2.4)), "the king rode along next to him on a horse"); hd(hb + UP * 420, 40, X, W.BLUE, WHEEL, "the king rode along next to him on a horse")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had a white hat like a soldier's", "the king rode along next to him on a horse", "you sit on the top and if you stop you fall off", "he went across France and Turkey and Persia and China")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "wheel": eye([0, 40, -2050], [0, 20, 0], 84),
    "him": eye([420, 900, -1450], [-60, 420, 0], 70),
    "king": eye([1100, -200, -1350], [260, -260, -100], 70),
}
PARTS = {"nucleus": "Pennyfarthings", "membrane": "Signals", "cytoplasm": ("Leaf", "streams"), "sky": "Horizon"}
FLORA = [
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Apalone", "Mass", 4), ("Mayfly", "Charge", 5), ("Podiceps", "Space", 4), ("Carassius", "Time", 4), ("Sunbittern", "Space", 4))]
HIVES = []
