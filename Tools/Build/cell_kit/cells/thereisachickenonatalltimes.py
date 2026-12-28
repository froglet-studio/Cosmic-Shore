"""It is a duke and he does not want to be seen.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thereisachickenonatalltimes"
SEED = 3583
NAME = "He Built a Ballroom and He Did Not Ask Anybody to Come"
DESCRIPTION = "He was a duke, and he had got a very big house, and he lived in five of the rooms, and they were all pink. And there was nothing in them, there was only a toilet in the corner. And he did not like it if you looked at him. So he had a tunnel dug, and it went from the house to the station, and it was wide enough for two carriages, and it had got skylights in it, and he went along it with the blinds down. And they put the carriage on the train and he was still in it. And then he had some more done. He had a library, and it was under the ground. And he had a ballroom, and it was the biggest one in the country, and it was pink as well, and you came down to it in a lift. And there were two thousand people dancing in it, only there were not, he had not asked anybody. And he had fifteen hundred men digging. And every one of them got an umbrella and a donkey. And he had a letter box in his door, and you put it through and he put it back. And there was always a chicken roasting, all day and all night, in case he wanted a bit, and it came down on a little railway. And if you met him in the garden you had to pretend that he was a tree. And he had three coats on, and a very tall hat, and an umbrella to go behind. And when he was gone they opened the door and they all looked at the ballroom. And they said, it is ever so nice."
SUBJECT = "William Cavendish-Scott-Bentinck, fifth Duke of Portland, 1800 to 1879, recluse of Welbeck Abbey, who built miles of tunnels, an underground library and a great ballroom, and kept a chicken roasting at all hours."
ORIGIN = {
    "maker": "somebody who did not like to be looked at",
    "today": "there is nobody in it",
    "needs": "somebody to ask, but do not ask",
}
ROOM, CLAY, HEN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for h in range(13):                                                       # and he had a tunnel dug and it was wide enough for two carriages
        z = -780 + 130 * h; R = min(880, math.sqrt(max(1.0, 1085 ** 2 - z * z)) - 20) - (26 if h % 2 else 0); k = round(math.radians(236) * R / 104)
        for i in range(k + 1):
            a = math.radians(-28 + 236 * i / k); sky = abs(a - math.pi / 2) < 0.30
            if sky and h % 3 != 0: continue
            p = P(math.cos(a) * R, math.sin(a) * R - 20, z); (fill(w, p, P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (112 if h % 2 else 96, 26 if h % 3 == 0 else 14, 98), W.BLUE if h % 3 == 0 and i % 2 else CLAY if h % 3 == 0 else W.BLUE if (i * 3 + h) % 11 == 0 else ROOM, "he had a tunnel dug", 446, 1130) if 485 < np.linalg.norm(p) < 1106 else None)
    for h in range(13):
        for i in range(-7, 8): z = -780 + 130 * h; p = P(i * 100, -540, z); (fill(w, p, UP, X, (118, 12, 94), HEN if (i + h) % 8 == 2 else W.BLUE if (i + h) % 2 == 0 else ROOM if abs(i) < 5 else CLAY, "he had a ballroom and it was the biggest one", 446, 1130) if 485 < np.linalg.norm(p) < 1106 else None)
    for i in range(-6, 7):                                                    # and there were two thousand people dancing in it, only there were not
        for e in (-1, 1): fill(w, P(e * 660, -470 + 60 * 0, i * 110), P(e, 0, 0), UP, (20, 60, 96), HEN if i % 2 else W.BLUE, "there was nobody dancing in it", 446, 1130) if np.linalg.norm(P(660, -470, i * 110)) < 1090 else None
    for n, (y, r_) in enumerate(((560, 300), (490, 380))):                    # a chandelier over the core
        for j in range(16 + 4 * n): a = math.tau * j / (16 + 4 * n); c = P(math.cos(a) * r_, y, math.sin(a) * r_); fill(w, c, P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (26, 26, math.tau * r_ / (16 + 4 * n) * 0.9), HEN, "it was ever so nice", 446, 1130); (fill(w, c + UP * 50, P(math.cos(a), 0, math.sin(a)), UP, (22, 22, 56), W.BLUE, "it was ever so nice", 446, 1130) if j % 2 else None)
    du = P(-470, -540, -640); man(w, du, UP, W.unit(P(0.35, 0, -0.95)), CLAY, 2.2, ((0.9, 2.0), (0.6, 0.6)), 0.2, part="he had three coats on and a very tall hat"); hu = du + UP * 420; hd(hu, 66, P(0.3, 0, -1), W.BLUE, CLAY, "he had three coats on and a very tall hat"); [fill(w, hu + P(math.cos(q) * 62, 76 + 58 * m, math.sin(q) * 62), P(math.cos(q), 0, math.sin(q)), UP, (44, 14, 54), W.BLUE if m == 0 else CLAY, "he had three coats on and a very tall hat", 446, 1130) for m in range(4) for z in range(8) for q in [math.tau * z / 8]]; [fill(w, hu + P(math.cos(q) * 98, 46, math.sin(q) * 98), UP, P(-math.sin(q), 0, math.cos(q)), (50, 12, 62), CLAY, "he had three coats on and a very tall hat", 446, 1130) for z in range(9) for q in [math.tau * z / 9]]
    um = du + P(150, 330, -110); rod(um - UP * 60, um + UP * 230, 14, W.BLUE, "every one of them got an umbrella", 40); [fill(w, um + UP * (240 - 26 * m) + P(math.cos(q), 0, math.sin(q)) * 58 * (m + 0.5), P(math.cos(q) * 0.5 * (m + 0.4), 1, math.sin(q) * 0.5 * (m + 0.4)), P(math.cos(q), 0, math.sin(q)), (46 * (m + 0.7), 12, 60), W.BLUE if z % 2 else HEN, "every one of them got an umbrella", 446, 1130) for m in range(3) for z in range(8) for q in [math.tau * z / 8]]
    ch = P(420, -330, -640)                                                   # and there was always a chicken roasting
    ball(ch, (150, 108, 104), HEN, "there was always a chicken roasting", 40, 15, lambda q: W.BLUE if q[1] > 0.8 else HEN); [tube(w, [ch + P(70, -30, 76 * g), ch + P(150, 30, 100 * g), ch + P(230, 24, 96 * g)], [58, 42, 20], HEN, "there was always a chicken roasting", 9, 38, lambda t, k: W.BLUE if t > 0.75 else HEN) for g in (-1, 1)]; [tube(w, [ch + P(-60, 50, 88 * g), ch + P(20, 10, 128 * g)], [32, 22], HEN, "there was always a chicken roasting", 7, 34) for g in (-1, 1)]
    rod(ch + P(-290, 0, 0), ch + P(-150, 0, 0), 22, W.BLUE, "it came down on a little railway", 48); rod(ch + P(150, 0, 0), ch + P(290, 0, 0), 22, W.BLUE, "it came down on a little railway", 48); [rod(ch + P(270 * e, -200, 0), ch + P(270 * e, 30, 0), 26, CLAY, "it came down on a little railway", 48) for e in (-1, 1)]; [fill(w, ch + P(-150 + 50 * i, -168 + 22 * (i % 2), 0), P(0, 0, -1), UP, (34, 15, 72 + 26 * (i % 3)), W.BLUE if i % 3 == 0 else HEN, "it came down on a little railway", 446, 1130) for i in range(7)]
    for n, x in enumerate((-150, 60)): c = P(x, -520, -700 + 30 * n); beast(w, c + UP * 0, UP, X, CLAY, 0.8, part="every one of them got a donkey", trim=W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had three coats on and a very tall hat", "every one of them got an umbrella", "there was always a chicken roasting", "it came down on a little railway", "every one of them got a donkey", "it was ever so nice", "there was nobody dancing in it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tunnel": eye([0, 0, -2050], [0, 0, 0], 80),
    "duke": eye([-640, -160, -1500], [-200, -200, -40], 68),
    "chicken": eye([620, -80, -1500], [200, -160, -40], 70),
}
PARTS = {"nucleus": "Crockery", "membrane": "Chandeliers", "cytoplasm": ("Key", "even"), "sky": "Undercroft"}
FLORA = [
    {"species": "Fuchsia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Time", 4), ("Microraptor", "Charge", 4), ("Dryocopus", "Space", 4), ("Butterfly", "Time", 3), ("Spoonwing", "Mass", 4))]
HIVES = []
