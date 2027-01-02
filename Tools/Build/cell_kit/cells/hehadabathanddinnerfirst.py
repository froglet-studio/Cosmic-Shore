"""It is a mountain and he has gone to have a look.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadabathanddinnerfirst"
SEED = 3508
NAME = "They All Tied a Pillow on Their Head and They Went Outside"
DESCRIPTION = "He was very clever, and he had written thirty seven books about everything, and he was in charge of the boats. And his sister came in and she said, there is a funny cloud. And it was like a tree. It went right up, and then it had branches. And he asked for his shoes. And he said to the boy, do you want to come. And the boy said, no thank you, I have got my homework. So he went. And everybody else was coming the other way. And there were hot stones coming down on the boat, and the man who was steering said that they should go back. And he said, no, keep going. And he had somebody next to him and he told him what it all looked like, and he wrote it down. And he got there, and his friend was in a terrible state. So he gave him a hug, and he said that he would like a bath. And then he had his dinner, and he was very jolly, and then he had a sleep, and you could hear him through the door, he had a big snore. And the stones were getting deep, and they had to go and wake him up. And they had a talk about it, and they all got a pillow, and they tied it on their head with a bit of string. And they went out. And it was day time, and it was the darkest night there ever was. And the boy did his homework. And then he wrote it all down, and that is how we know about the pillows."
SUBJECT = "Pliny the Elder at the eruption of Vesuvius, AD 79, told by his nephew Pliny the Younger to Tacitus: the cloud like an umbrella pine, the voyage to Stabiae and Pomponianus, pillows tied on heads against falling pumice."
ORIGIN = {
    "maker": "a mountain that everybody had thought was only a hill",
    "today": "he has asked for his shoes",
    "needs": "somebody to say that it could wait",
}
CLOUD, SEA, ROCK = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for r in range(9):                                                        # there was a mountain, and it had had its top off
        y = -330 - 62 * r; R = 440 + 62 * r + 5 * r * r; k = round(math.tau * R / 92)
        for i in range(k):
            a = math.tau * (i + 0.5 * (r % 2)) / k; rr = R * (1 + 0.05 * math.sin(7 * a) + 0.03 * math.sin(13 * a + r)); p = P(math.cos(a) * rr, y, math.sin(a) * rr)
            lava = math.sin(4 * a + 0.6 * math.sin(r * 0.9)) > 0.86; fill(w, p, P(math.cos(a), 0.9, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (86, 15 + 10 * lava, 84), W.BLUE if (i * 5 + r * 3) % 17 == 0 or r == 0 and i % 2 else CLOUD if lava else ROCK, "his sister said that there was a funny cloud", 446, 1130) if np.linalg.norm(p) < 1090 else None
    for n in range(9):                                                        # and it was like a tree, it went right up and then it had branches
        a0 = math.radians(-4 + 188 * n / 8); u = P(math.cos(a0), 0, 0.55 * math.sin(a0) + 0.1); tube(w, [u * 455 + UP * 60, u * 500 + UP * 300, u * (430 + 40 * (n % 2)) + UP * 520, u * 620 + UP * 700], [56, 50, 58, 84], CLOUD, "it was like a tree", 11, 58, lambda t, k: W.BLUE if (k * 2 + int(t * 11)) % 9 == 0 else ROCK if (k + int(t * 11)) % 7 == 0 else CLOUD)
    for n in range(30):
        a = n * W.GOLDEN; r = 760 * math.sqrt((n + 0.5) / 30); c = P(math.cos(a) * r, 850 - 0.00036 * r * r + 30 * math.sin(n * 2), math.sin(a) * r * 0.8 + 40); R = 128 - 0.05 * r
        ball(c, (R * 1.2, R * 0.75, R), CLOUD, "and then it had branches", 58, 13, lambda q, n=n: W.BLUE if q[1] < -0.62 else ROCK if n % 5 == 0 and q[1] < 0 else CLOUD, lambda q: q[1] > -0.9) if np.linalg.norm(c) < 1010 else None
    for n in range(54): a = n * W.GOLDEN; r = 470 + 480 * ((n * 0.7549) % 1); p = P(math.cos(a) * r, 560 - 1050 * ((n * 0.5698) % 1), math.sin(a) * r - 80); ball(p, 17 + 12 * (n % 3), ROCK if n % 3 else W.BLUE, "there were hot stones coming down", 16, 11) if 500 < np.linalg.norm(p) < 1060 and not (abs(p[0]) < 420 and abs(p[1]) < 420 and p[2] < 0) else None
    for x in range(-12, 13):                                                  # and everybody else was coming the other way
        for z in range(-11, -3): p = P(x * 88, -850 + 26 * math.sin(x * 0.9 + z * 0.8) - 6 * (z + 4), z * 88); fill(w, p, P(-0.3 * math.cos(x * 0.9 + z * 0.8), 1, 0), X, (84, 15, 82), W.BLUE if math.sin(x * 0.9 + z * 0.8) > 0.8 else SEA, "everybody else was coming the other way", 446, 1130) if np.linalg.norm(p) < 1100 else None
    b = P(420, -760, -560)
    for i in range(9): x = -220 + 55 * i; [fill(w, b + P(x, 42 * h + 0.0013 * x * x, (76 - 0.0011 * x * x) * g), P(0, -0.4, g), P(1, 0.0026 * x, 0), (44, 16, 52), W.BLUE if h and i % 2 else ROCK, "he was in charge of the boats", 446, 1130) for h in (0, 1) for g in (-1, 1)]
    rod(b + P(20, 30, 0), b + P(20, 370, 0), 20, ROCK, "he was in charge of the boats", 48, 4); [fill(w, b + P(20 + 62 * v, 190 + 62 * h, -20 - 16 * (1 - abs(v) * 0.5)), P(0.1 * v, 0, -1), UP, (58, 13, 58), W.BLUE if h == 1 else SEA if (v + h) % 2 else CLOUD, "he was in charge of the boats", 446, 1130) for v in (-2, -1, 0, 1, 2) for h in range(3)]; [rod(b + P(-150 + 75 * n, 40, -70), b + P(-190 + 75 * n, -50, -190), 12, W.BLUE, "he was in charge of the boats", 48) for n in range(5)]
    for n, (x, z, k, d) in enumerate(((-560, -500, 2.5, SEA), (-390, -640, 2.0, ROCK), (-230, -590, 1.9, SEA), (-700, -330, 2.0, CLOUD), (-70, -650, 1.8, ROCK))):        # and they all got a pillow, and they tied it on their head
        c = P(x, -770, z); f = W.unit(P(0.3 * math.sin(n * 2), 0, -1)); man(w, c, UP, f, d, k, ((1.0, 2.2), (1.0, 2.2)) if n % 2 == 0 else ((0.9, 1.1), (1.0, 2.2)), 0.35, part="they tied it on their head with a bit of string"); t_ = c + UP * 216 * k; s_ = W.unit(np.cross(UP, f)); [fill(w, t_ + (s_ * 34 * v + f * 30 * q) * k + UP * (8 - 7 * (abs(v) + abs(q))) * k, UP + s_ * 0.25 * v + f * 0.25 * q, s_, (28 * k, 24 * k, 32 * k), W.BLUE if (v + q) % 2 else CLOUD if d is not CLOUD else SEA, "they all got a pillow", 446, 1130) for v in (-1, 0, 1) for q in (-1, 0, 1)]
    fr = P(790, -600, -140); man(w, fr, UP, W.unit(P(-0.4, 0, -1)), CLOUD, 2.0, ((1.2, 2.5), (1.1, 2.3)), 0.2, part="his friend was in a terrible state")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they all got a pillow", "they tied it on their head with a bit of string", "he was in charge of the boats", "his friend was in a terrible state", "there were hot stones coming down")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mountain": eye([0, 160, -1950], [0, 40, 0], 74),
    "pillows": eye([-420, -480, -1500], [-260, -440, -300], 66),
    "above": eye([520, 860, -1300], [0, 240, 0], 76),
}
PARTS = {"nucleus": "Peaks", "membrane": "Firemountain", "cytoplasm": ("Ash", "even"), "sky": "Volcanoes"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Styracosaurus", "Space", 2), ("Protoceratops", "Mass", 2), ("Rootvole", "Time", 3), ("Dimetrodon", "Charge", 2), ("Acherontia", "Mass", 4))]
HIVES = []
