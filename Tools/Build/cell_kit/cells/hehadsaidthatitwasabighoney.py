"""It is a bear and he has got his nose stuck in a tree.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadsaidthatitwasabighoney"
SEED = 3437
NAME = "He Was Told That He Could Have as Much as He Liked"
DESCRIPTION = "The king was a lion, and he wanted the fox to come in and say sorry. And nobody would go and get him. So they sent the bear. And they said, do not let him trick you. And the bear said, I am not stupid. And the fox came to the door, and he was holding his tummy. And he said, I would have come before, but I have had so much honey that I can not walk. And the bear said, how much. And the fox said, there is a man just down the lane who has got some more of it than he knows what to do with. And there was a big log in the yard. And the man had started to split it, and he had gone in for his dinner, and he had left the wedges in. And the fox said, it is right down inside, mind you do not have too much. And the bear put his head in up to the ears, and both of his front feet. And the fox pulled the wedges out. And you could hear him from the church. And they all came out, with the rakes, and the priest came with the cross, and the priest's housekeeper had got a broom. And he left his ears."
SUBJECT = "Reynard the Fox, medieval beast epic: Bruin the bear is sent by King Noble the lion and trapped with his nose and paws in a cloven oak at Lanfert the carpenter's by the promise of honey."
ORIGIN = {
    "maker": "a fox, and he was holding his tummy",
    "today": "somebody has taken the wedges out",
    "needs": "his ears back",
}
LOG, BEAR, PEOPLE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    dx = W.unit(P(0.93, 0.12, -0.10)); vv = W.unit(np.cross(P(0, 0, 1), dx)); fr = W.unit(np.cross(vv, dx)); fr = fr if fr[2] < 0 else -fr      # there was a big log in the yard
    for m in range(23):
        s_ = (m - 11) * 82; gap = 250 * max(0.0, 1 - ((s_ + 40) / 780) ** 2) ** 0.7; c = dx * s_
        for g in (-1, 1):
            for i in range(17):
                a = math.radians(-90 + 180 * i / 16); R = 330; q = vv * g * (gap + 180 + math.cos(a) * R * 0.86) + fr * math.sin(a) * R * 1.12; p = c + q - vv * 0
                fill(w, p, vv * g * math.cos(a) + fr * math.sin(a), dx, (62, 14 + 5 * math.sin(m * 1.7 + i * 2.1), 79), W.BLUE if (m * 3 + i * 7) % 23 == 0 else LOG, "there was a big log in the yard", 446, 1130) if 450 < np.linalg.norm(p) < 1095 else None
            for z in range(-4, 5): p = c + vv * g * (gap + 176) + fr * 80 * z; fill(w, p, -vv * g, dx, (77, 13, 79), PEOPLE if z % 3 == 0 and m % 2 else W.BLUE if z % 3 == 0 else BEAR if (m + z) % 7 == 0 else LOG, "he had started to split it", 446, 1130) if 450 < np.linalg.norm(p) < 1095 else None
    for g in (-1, 1): e_ = dx * 945 * g; [[fill(w, e_ + vv * (h * (60 + 0) + math.cos(a) * R * 0.9) + fr * math.sin(a) * R, dx * g, vv * math.cos(a) + fr * math.sin(a), (math.tau * R / kk * 0.9, 18, 50), W.BLUE if r % 2 else LOG, "right down inside", 446, 1130) for a in [math.tau * z / kk for z in range(kk)] if np.linalg.norm(e_ + vv * math.cos(a) * R + fr * math.sin(a) * R) < 1100] for h in (0,) for r, (R, kk) in enumerate(((60, 6), (120, 11), (180, 17), (240, 22), (300, 28)))]
    bx = P(-420, -330, -620)                                                  # he put his head in up to the ears
    tube(w, [P(-330, -930, -400), P(-440, -760, -520), P(-470, -560, -600), P(-400, -360, -600), P(-290, -200, -540)], [190, 210, 200, 150, 116], BEAR, "you could hear him from the church", 18, 56, lambda t, k: W.BLUE if k % 6 == 5 else BEAR, 19); hd = P(-250, -130, -500); ball(hd, (140, 132, 128), BEAR, "his nose stuck in a tree", 42, 15, lambda q: PEOPLE if q[0] > 0.6 else BEAR); [ball(hd + P(-90, 110, 80 * g), 50, BEAR, "he left his ears", 23, 13, lambda q: PEOPLE if q[2] * 1 < -0.4 else BEAR) for g in (-1, 1)]; ball(hd + P(20, 60, -112), 19, W.BLUE, "his nose stuck in a tree", 12, 11)
    for g in (0, 1): tube(w, [P(-360, -400, -650 + 60 * g), P(-190, -420, -700 + 30 * g), P(-40, -330, -640 + 20 * g), P(30 + 60 * g, -240, -540)], [78, 66, 58, 52], BEAR, "both of his front feet", 11, 44, lambda t, k: W.BLUE if t > 0.88 else BEAR)
    for g in (-1, 1): ft = P(-330 + 190 * g, -900, -540); ball(ft, (80, 60, 110), BEAR, "you could hear him from the church", 34, 14, lambda q: W.BLUE if q[2] < -0.75 else BEAR)
    fx = P(330, -920, -620); tube(w, [fx, fx + UP * 100, fx + UP * 200, fx + UP * 280], [72, 74, 58, 42], PEOPLE, "the fox pulled the wedges out", 11, 40, lambda t, k: W.BLUE if k in (2, 3) else PEOPLE); fh = fx + UP * 340; ball(fh, 62, PEOPLE, "the fox pulled the wedges out", 26, 13); tube(w, [fh + P(-40, -8, -20), fh + P(-120, -26, -40)], [36, 13], W.BLUE, "the fox pulled the wedges out", 7, 32, lambda t, k: PEOPLE if k == 0 else W.BLUE); [fill(w, fh + P(10, 72 + 26 * m, 34 * g), X, UP, (36 - 14 * m, 13, 30), LOG if m else PEOPLE, "the fox pulled the wedges out", 446, 1130) for g in (-1, 1) for m in range(2)]; tube(w, [fx + P(50, 40, 40), fx + P(160, 60, 80), fx + P(230, 170, 90), fx + P(220, 290, 80)], [34, 56, 58, 20], PEOPLE, "the fox pulled the wedges out", 9, 42, lambda t, k: W.BLUE if t > 0.75 else PEOPLE)
    for n in range(2): c = fh + P(-180 - 20 * n, 60 + 170 * n, -10); [fill(w, c + P(0, 40 * m, 0), Z, UP, (26 + 18 * m, 60, 38), W.BLUE if m == 3 else LOG, "the wedges", 446, 1130) for m in range(4)] if 0 else [fill(w, P(150 + 230 * n, -330 + 40 * m - 40 * n, -640 + 30 * n), P(0.3, 0, -1), UP + P(0.3 - 0.6 * n, 0, 0), (26 + 20 * m, 54, 38), W.BLUE if m == 3 else PEOPLE, "he had left the wedges in", 446, 1130) for m in range(4)]
    for n in range(6):                                                        # they all came out, with the rakes
        p = P(560 - 0 * n, -900, -300) if 0 else P(math.cos(math.radians(8 + 33 * n)) * 700, -860, math.sin(math.radians(8 + 33 * n)) * 600); man(w, p, UP, W.unit(P(-p[0], 0, -p[2])), (PEOPLE, LOG, BEAR)[n % 3], 1.75, ((1.0, 2.0), (1.0, 1.2)), 0.9, hat=(W.BLUE if n % 2 else PEOPLE), part="they all came out, with the rakes"); q = p + UP * 330 + P(-p[0], 0, -p[2]) * 0.12; rod(q - UP * 200, q + UP * 240, 15, LOG, "they all came out, with the rakes", 46, 4); [fill(w, q + UP * (246 - 30 * (z % 2 == 0)) + P(-p[2], 0, p[0]) / 1000 * 26 * z, P(p[0], 0, p[2]), UP, (18, 13, 48), W.BLUE, "they all came out, with the rakes", 446, 1130) for z in range(-3, 4)] if n % 2 == 0 else [fill(w, q + UP * 180 + P(-p[2], 0, p[0]) / 1000 * 40 * z, P(p[0], 0, p[2]), P(-p[2], 0, p[0]), (28, 15, 38), PEOPLE, "the priest came with the cross", 446, 1130) for z in (-1, 0, 1)]
    for n in range(24): a = n * 2.4; p = P(560 * math.cos(a) * 0.9, 760 + 60 * math.sin(a * 1.7), 330 * math.sin(a)); ball(p, (24, 18, 18), PEOPLE, "so much honey", 14, 10, lambda q: LOG if abs(q[0]) < 0.3 else PEOPLE) if n % 2 else None; fill(w, p + UP * 26, UP, X, (24, 8, 30), W.BLUE, "so much honey", 446, 1130) if n % 2 else None
    for x in range(-12, 13): [fill(w, P(x * 88, -965, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else PEOPLE if (x + z) % 2 else BEAR, "in the yard", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -965, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his nose stuck in a tree", "he left his ears", "both of his front feet", "the fox pulled the wedges out", "he had left the wedges in", "you could hear him from the church", "the priest came with the cross", "they all came out, with the rakes")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bear": eye([-460, -360, -1560], [-120, -360, 0], 68),
    "fox": eye([420, -420, -1560], [120, -440, 0], 68),
    "end": eye([1080, 460, -900], [0, 0, 0], 88),
}
PARTS = {"nucleus": "Husk", "membrane": "Woodgrain", "cytoplasm": ("Bee", "streams"), "sky": "Poplars"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 5), ("Beetle", "Time", 3))]
HIVES = []
