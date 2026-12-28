"""You can fight, or you can pay. Can I pay with a goose?
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hedidnotwanttogotothewarsohesentsomemoney"
SEED = 4145
NAME = "The King Said Good Because He Wanted the Money More"
DESCRIPTION = "It is a table and there is a king at it and there is a very long line of knights, and each one has got a bag, and they are not looking at each other. And if you had a castle, it was because the king had given it to you, and you had to come and fight for him, for forty days, and bring your own horse. And some of them did not want to. And one had a bad knee. And one had only just got married, and one did not like shouting. And so they said, could I give you something instead? And the king thought about it. And he said, how much? And it was called scutage, and that is because of shield. And with the money he got some other men, and they were real ones, and they liked it, and they did not go home after forty days. And there was one king and he said that there was a war when there was not. And he did it eleven times. And they were so cross with him that they wrote it all down on a big piece of paper and they made him put his stamp on it, in a field. And there was one knight and he went anyway. And he was the only one there. And he had a lovely time, and somebody lent him a horse."
SUBJECT = "Scutage, shield tax, knights paying to avoid military service, King John, Magna Carta"
ORIGIN = {
    "maker": "the king's big pot of money, he keeps looking in it",
    "today": "clink, sorry, clink, next, clink, my knee",
    "needs": "a horse of its own",
}
KNIGHT, KING, SHIELD = W.TEAMS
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
    # those are the shields, they are as big as a house, there are five and they stand all round, the core is the pot
    FY = -800; PS = "those are the shields and nobody is using them"
    for (j, a0) in enumerate((200, 146, 90, 34, 340)):
        a = math.radians(a0); c = P(math.cos(a) * 760, 150, math.sin(a) * 760); n = W.unit(P(-math.cos(a), 0, -math.sin(a))); u = P(-math.sin(a), 0, math.cos(a)); C = (SHIELD, KNIGHT, KING)[j % 3]; C2 = (KNIGHT, KING, SHIELD)[j % 3]
        for gy in range(-7, 7):
            for gx in range(-4, 5):
                y = gy * 72 + 36; x = gx * 72; wide = 316 if y > 40 else 316 * math.sqrt(max(0, 1 - ((40 - y) / 540) ** 1.7))
                if abs(x) > wide: continue
                edge = abs(x) + 74 > wide or gy == 6
                col = W.BLUE if edge else C2 if (j == 0 and abs(gx) < 1 or j == 1 and abs(gy - 1) < 1.5 or j == 2 and (abs(gx) < 1 or abs(gy - 1) < 1) or j == 3 and abs(gx + gy * 0.7) < 1.4 or j == 4 and (gx + gy) % 2 == 0) else C
                q = c + u * x + UP * y - n * (abs(x) / 316) ** 2 * 0 + n * (60 - 60 * (abs(x) / 316) ** 2); fill(w, q, W.unit(n + u * (x / 316) * 0.35), UP, (68, 18, 68), col, PS, 446, 1130) if 505 < np.linalg.norm(q) < 1090 else None
    # that is the king, he is at the table, that is the line, each one has got a bag, and that is the one who went anyway
    PK = "that is the king and he wanted the money more"; c = P(-60, FY + 14, -560); f = P(0, 0, -1); sit(w, c + UP * 70, f, KING, 2.4, ((0.9, 0.7), (0.9, 0.9)), PK); hd(c + UP * 370, 60, f, W.BLUE, SHIELD, PK, True); [fill(w, c + UP * 440 + P(math.cos(b), 0, math.sin(b)) * 56, P(math.cos(b), 0, math.sin(b)), UP, (44, 13, 74 if n % 2 else 44), W.BLUE if n % 2 else KING, PK, 446, 1130) for n in range(8) for b in [math.tau * n / 8]]
    [fill(w, P(-60 + (i - 2.5) * 86, FY + 170, -760 + (j - 0.5) * 80), UP, X, (76, 20, 82), W.BLUE if (i + j) % 5 == 0 else SHIELD, "that is the table and the money is on it", 446, 1130) for i in range(6) for j in range(2)]; [ball(P(-200 + 92 * i, FY + 216, -756), P(30, 34, 30), KING if i % 2 else KNIGHT, "that is the table and the money is on it", 14, 11) for i in range(4)]
    PL = "that is the line and they are not looking at each other"
    for i in range(18):
        a = math.radians(292 + 236 * i / 17); c = P(math.cos(a) * 800, FY + 14, math.sin(a) * 800); f = W.unit(P(math.sin(a), 0, -math.cos(a))); k = 1.35 + 0.35 * ((i * 0.618) % 1); C = KNIGHT if i % 3 else SHIELD if i % 2 else KING; man(w, c, UP, f, C, k, ((0.7, 0.9), (0.2, -0.6)), 0.2, part=PL); h = c + UP * k * 212; ball(h, P(24 * k, 30 * k, 24 * k), W.BLUE if i % 4 == 0 else C, PL, 14 * k, 11); [fill(w, h + UP * (38 + 20 * g) * k - f * 14 * g, np.cross(UP, f), UP, (18 * k, 13, 19 * k), KING if C is not KING else KNIGHT, PL, 446, 1130) for g in range(3)]; ball(c + f * 92 * k + UP * 108 * k, P(24, 30, 24) * 1.2, W.BLUE, "and those are the bags", 13, 11)
    PG = "and that one has brought a goose"; c = P(250, FY + 14, -745); q = c + UP * 60; ball(q, P(60, 42, 42), W.BLUE, PG, 17, 12); [fill(w, q + P(-54 - 6 * g, 40 + 34 * g, 0), X, UP, (22, 22, 32), W.BLUE if g < 3 else KING, PG, 446, 1130) for g in range(4)]

    for i in range(23):
        for j_ in range(23):
            x, z = (i - 11) * 90, (j_ - 11) * 90; q = P(x, FY - 6, z); r_ = math.hypot(x, z)
            if np.linalg.norm(q) < 1102: fill(w, q, UP, Z, (85, 13, 85), W.BLUE if (3 * i + 5 * j_) % 19 == 0 else KNIGHT if (i + j_) % 2 else SHIELD if i % 3 else KING, "that is the field and it is Runnymede", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the king and he wanted the money more", "that is the line and they are not looking at each other", "that is the table and the money is on it", "and that one has brought a goose")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "shields": eye([-60, 160, -1950], [0, 60, 0], 92),
    "king": eye([-200, -250, -1950], [-40, -600, -640], 46),
    "line": eye([1500, 300, -1300], [400, -600, 0], 56),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Bunting", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Moth", "Space", 2))]
HIVES = []
