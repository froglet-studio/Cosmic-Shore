"""It is a train with no roof on, and they are all going to have a bun.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwaselevenmilesandtherewasaband"
SEED = 3775
NAME = "They Were All Going to the Same Place for a Shilling"
DESCRIPTION = "He was walking along a road, and it was a long one, and he was going to a meeting about not drinking. And he thought, there is a railway now. And what if everybody went, at once, and they all paid the same. So he went and asked the railway. And they said, how many. And he said, I do not know. And it was five hundred. And it was the fifth of July. And they did not have any roofs on the carriages, and there was one carriage with seats, and the rest of it was standing up. And there was a band. And there were people on all the bridges, and they were waving, and some of them had climbed up on the roofs. And the smuts came down, and everybody had got their best things on. And a lady had a hole in her hat, and she did not mind. And it was eleven miles, and it was a shilling, and it was there and back. And when they got there it was somebody's park, and he had had a lot of ham cut up. And there was a bun. And there was tea, and there was a game where you had to run about and catch somebody, and the vicar was quite good at it. And there were speeches, and it was about beer, and nobody listened to that bit. And they came home in the dark, singing. And he stood on the platform and he counted them. And it was the right number. And he thought about that. And he thought, I wonder if they would like to go to Scotland. And after that it was the Pyramids. And he counted them there as well."
SUBJECT = "Thomas Cook's first railway excursion, a temperance outing from Leicester to Loughborough on 5 July 1841."
ORIGIN = {
    "maker": "a man who was walking to a meeting",
    "today": "it is somewhere in the middle, and somebody has lost a hat",
    "needs": "some more ham, there were five hundred of them",
}
PARK, TRAIN, BRIDGE = W.TEAMS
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
    # it goes over a bridge, and you can see the arches
    BY = -430; BZ = -430
    for n in range(31):
        x = -930 + 62 * n; [fill(w, P(x, BY, BZ + 62 * j_), UP, X, (57, 14, 57), W.BLUE if (n + j_) % 5 == 0 else BRIDGE, "there were people on all the bridges", 446, 1130) for j_ in (-1, 0, 1) if np.linalg.norm(P(x, BY, BZ + 62 * j_)) < 1100]
        fill(w, P(x, BY + 40, BZ + 104), Z, X, (46, 11, 57), BRIDGE if n % 4 else W.BLUE, "there were people on all the bridges", 446, 1130) if np.linalg.norm(P(x, BY, BZ + 104)) < 1100 else None
    for i in range(-3, 4):
        x0 = 265 * i
        for v in np.linspace(0.12, math.pi - 0.12, 9): q = P(x0 + 112 * math.cos(v), BY - 150 + 104 * math.sin(v), BZ - 62); (fill(w, q, W.unit(P(-math.cos(v), -math.sin(v), 0)), Z, (40, 24, 128), W.BLUE if abs(v - 1.57) < 0.2 else BRIDGE, "there were people on all the bridges", 446, 1130) if np.linalg.norm(q) < 1110 else None)
        for m in range(4): q = P(x0 + 132, BY - 190 - 62 * m, BZ - 20); (fill(w, q, -Z, UP, (44, 40, 57), BRIDGE if m % 3 else W.BLUE, "there were people on all the bridges", 446, 1130) if np.linalg.norm(q) < 1110 else None)
    # they did not have any roofs on the carriages, and there was one with seats, and the rest was standing up
    def wh(c, R): [fill(w, c + P(math.cos(v), math.sin(v), 0) * R, P(math.cos(v), math.sin(v), 0), P(-math.sin(v), math.cos(v), 0), (16, 13, math.tau * R / 9 * 0.88), TRAIN, "it was eleven miles and it was a shilling", 446, 1130) for v in np.linspace(0, math.tau, 9, endpoint=False)]
    for ci in range(4):
        cx = -700 + 300 * ci; cc = P(cx, BY + 56, BZ - 10)
        for i in range(-2, 3): [fill(w, cc + P(52 * i, 24 + 42 * m, -78), -Z, X, (39, 11, 48), W.BLUE if m == 1 and i % 2 == 0 else TRAIN if ci % 2 else PARK, "they did not have any roofs on the carriages", 446, 1130) for m in range(2)]; fill(w, cc + P(52 * i, 4, 0), UP, X, (140, 11, 48), TRAIN, "they did not have any roofs on the carriages", 446, 1130)
        [wh(cc + P(86 * e, -16, -92), 26) for e in (-1, 1)]
        for n in range(6):
            b = cc + P(-110 + 44 * n, 12, -34 + 62 * (n % 2)); C_ = (PARK, TRAIN, BRIDGE)[(n + ci) % 3]; up_ = (n * 3 + ci) % 4 == 0; tube(w, [b + UP * 40, b + UP * 124], [24, 26], C_, "there were five hundred of them", 6, 40); h = b + UP * 158; ball(h, 24, W.BLUE, "there were five hundred of them", 10, 8); (fill(w, h + UP * 25, UP, X, (58, 9, 58), (BRIDGE, PARK, TRAIN)[(n + ci) % 3], "there were five hundred of them", 446, 1130), fill(w, h + UP * 44, UP, X, (32, 26, 32), (BRIDGE, PARK, TRAIN)[(n + ci) % 3], "there were five hundred of them", 446, 1130)); (rod(b + P(20, 116, -10), b + P(44, 210, -20), 11, C_, "there were five hundred of them", 40) if up_ else None)
    e0 = P(480, BY + 104, BZ - 10); tube(w, [e0, e0 + X * 210], [66, 66], TRAIN, "it was eleven miles and it was a shilling", 13, 40, lambda t, k: W.BLUE if k in (1, 4) else TRAIN); disc(e0 + X * 222, X, 64, PARK, "it was eleven miles and it was a shilling", 26, 11); ch = e0 + X * 170 + UP * 62; tube(w, [ch, ch + UP * 120, ch + UP * 150], [22, 20, 34], TRAIN, "it was eleven miles and it was a shilling", 8, 34, lambda t, k: W.BLUE if t > 0.8 else TRAIN); [wh(e0 + P(40 + 120 * i, -50, -80), 40) for i in range(2)]; [ball(ch + P(-70 * i - 20, 200 + 40 * i, 20 * i), 40 + 10 * i, W.BLUE, "the smuts came down on everybody's best things", 22 + 5 * i, 9) for i in range(6)]
    # when they got there it was somebody's park, and there was a bun, and there was tea
    for r in range(7):
        R = 400 + 100 * r; k = round(math.tau * R / 116); [fill(w, P(math.cos(a) * R, -640 + 0.10 * R * (math.sin(a) > 0) * math.sin(a), math.sin(a) * R), W.unit(UP + P(0, 0, -0.1)), P(-math.sin(a), 0, math.cos(a)), (92, 10, math.tau * R / k * 0.92), W.BLUE if (n * 2 + r) % 7 == 0 else PARK, "it was somebody's park", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.sin(a) > -0.22 and math.hypot(R, 640) < 1110]
    for n, (x, z) in enumerate(((-520, 330), (-180, 560), (240, 560), (560, 300))): c = P(x, -540, z); disc(c, UP, 104, W.BLUE, "there was a bun and there was tea", 40, 11); rod(c - UP * 80, c - UP * 10, 16, BRIDGE, "there was a bun and there was tea", 40); [ball(c + P(math.cos(v) * 58, 26, math.sin(v) * 58), P(24, 18, 24), BRIDGE if i % 2 else TRAIN, "there was a bun and there was tea", 12, 8) for i, v in enumerate(np.linspace(0, math.tau, 5, endpoint=False))]
    for n in range(6): a = math.radians(20 + 28 * n); c = P(math.cos(a) * 900, -560, math.sin(a) * 800); tube(w, [c, c + UP * 170], [22, 16], BRIDGE, "it was somebody's park", 6, 44); ball(c + UP * 280, P(116, 124, 116), PARK, "it was somebody's park", 46, 10, lambda q: W.BLUE if q[1] > 0.8 else PARK) if np.linalg.norm(c + UP * 280) < 1000 else None
    # and there was a band
    for n in range(6): b = P(-330 + 130 * n, -880, -560 - 20 * (n % 2)); g = P(0, 0, -1); C_ = (TRAIN, BRIDGE)[n % 2]; man(w, b, UP, g, C_, 1.05, ((1.1, 1.8), (1.1, 1.7)), 0.4, part="there was a band"); hd(b + UP * 206, 36, g, W.BLUE, PARK, "there was a band"); fill(w, b + UP * 246, UP, X, (50, 28, 50), PARK, "there was a band", 446, 1130); q = b + UP * 190 - Z * 60; (disc(b + UP * 110 - Z * 74, -Z, 56, PARK, "there was a band", 24, 22, lambda t: W.BLUE if t < 0.7 else PARK) if n in (2, 3) else tube(w, [q, q - Z * 60 + UP * 20, q - Z * 120 + UP * 44], [8, 16, 42], PARK, "there was a band", 7, 32, lambda t, k: W.BLUE if t > 0.85 else PARK))
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there were five hundred of them", "they did not have any roofs on the carriages", "there was a band", "there was a bun and there was tea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "train": eye([-250, -50, -1650], [-200, -300, -440], 50),
    "band": eye([0, -500, -1700], [0, -740, -580], 44),
    "park": eye([500, 700, -1500], [0, -500, 350], 60),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Kites", "cytoplasm": ("Button", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "StranglerFig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Goose", "Mass", 3), ("FlyingFrog", "Space", 3), ("Raccoon", "Charge", 3), ("Gharial", "Time", 2))]
HIVES = []
