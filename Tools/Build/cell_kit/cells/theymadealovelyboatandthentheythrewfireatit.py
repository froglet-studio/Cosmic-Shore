"""It took four months. Yes. And now you burn it. Yes.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "theymadealovelyboatandthentheythrewfireatit"
SEED = 4042
NAME = "They Had All Got Beards and They Were Plumbers Really"
DESCRIPTION = "It is a boat and it is a dragon, and it has got a head and a tail, and it is all on fire, and there are a thousand men. And it is the last Tuesday in January, and it is on an island, and it gets dark at tea time. And they had been growing their beards for a year. And there is one who is the chief, and he has got wings on his hat and an axe and a silver shield, and it takes him fifteen years to get his turn. And they pull the boat all through the town, with torches, and there is a band. And there is not a single light on, they turn them all off. And they get in a ring, and it goes round and round. And then there is a rocket, and they all throw their torches in, all together. And they sing. And the head is the last bit to go. And then they go to every hall and they do a silly dance in each one till it is morning. And the next day is a holiday, because it has to be."
SUBJECT = "Up Helly Aa, Lerwick Shetland, Guizer Jarl, torchlit procession and burning galley"
ORIGIN = {
    "maker": "the head of the dragon, it is the last bit",
    "today": "sing up, and mind your beard, mind your BEARD",
    "needs": "another boat, please, by next January",
}
SHIP, FIRE, JARL = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # that is the boat, it is a dragon, it has got a head and a tail, and the core is sitting in it, it is on fire
    PS = "it took them four months and it was a lovely boat"; FY = -800
    for i in range(23):
        t = (i - 11) / 11; x = t * 960; wd = 440 * max(0.05, 1 - abs(t) ** 2.4); lift = 300 * abs(t) ** 2.6
        for g in range(6):
            for e in (-1, 1):
                th = math.radians(14 + 15 * g); q = P(x, -230 - 330 * math.cos(th) + lift, e * wd * math.sin(th) * 1.12); n_ = W.unit(P(0.2 * t, -math.cos(th), e * math.sin(th)))
                if 500 < np.linalg.norm(q) < 1085: fill(w, q, n_, X if abs(t) < 0.5 else W.unit(P(1, 0.7 * t, 0)), (82, 15, 82), W.BLUE if (i + g) % 8 == 0 else JARL if g == 5 else SHIP, PS, 446, 1130)
        if abs(t) < 0.72:
            for e in (-1, 1): q = P(x, -250 + lift + 40, e * (wd * 1.12 + 34)); (disc(q, Z * e, 62, (JARL, FIRE, SHIP)[(i // 1) % 3], "and those are the shields and everybody did their own", 27, 13, lambda t_, C=(JARL, FIRE, SHIP)[i % 3]: W.BLUE if t_ < 0.35 else C) if i % 2 else None) if np.linalg.norm(q) > 540 else None
    PH = "that is the head and it is the very last bit to go"
    tube(w, [P(830, -10, 0), P(900, 190, 0), P(850, 380, 0), P(720, 480, 0)], [64, 58, 54, 62], JARL, PH, 9, 70, lambda t, k: W.BLUE if k % 4 == 0 else JARL, th=14); h = P(690, 520, 0); [fill(w, h + P(-60 - 62 * g, 30 * s_ - 4, z), W.unit(P(0, s_, 0)), X, (52, 18, 58), JARL if s_ > 0 else W.BLUE, PH, 446, 1130) for g in range(3) for s_ in (-1, 1) for z in (-26, 26)]; [ball(h + P(-20, 40, e * 50), P(22, 22, 14), W.BLUE, PH, 13, 11) for e in (-1, 1)]; [fill(w, P(900 - 50 * g * 0.6, 280 + 80 * g, 0) + P(40, 20, 0), W.unit(P(0, 0, 1)), W.unit(P(0.9, 0.6, 0)), (40, 16, 76), FIRE if g % 2 else W.BLUE, PH, 446, 1130) for g in range(3)]
    tube(w, [P(-830, -10, 0), P(-920, 200, 0), P(-880, 400, 0), P(-760, 440, 0), P(-740, 350, 0)], [60, 50, 40, 30, 20], JARL, PH, 8, 68, lambda t, k: W.BLUE if k % 4 == 0 else JARL, th=13)
    # that is the fire, it goes right up, and those are the torches, they all threw them, all together
    PF = "there was a rocket and then they all threw their torches in"
    for i in range(90):
        b = i * W.GOLDEN; h_ = (i * 0.7549) % 1; r = (1 - 0.8 * h_) * 560; q = P(math.cos(b) * r * 1.1, 60 + 900 * h_ , math.sin(b) * r * 0.75); d = W.unit(P(math.cos(b), 0.3, math.sin(b))); tt = W.unit(P(0.25 * math.sin(i), 1, 0.25 * math.cos(i))); tt = W.unit(tt - d * float(np.dot(tt, d)))
        if 510 < np.linalg.norm(q) < 1085: fill(w, q, d, tt, (70 - 34 * h_, 12, 150 - 60 * h_), W.BLUE if i % 5 == 0 else FIRE, PF, 446, 1130)
    # those are the men, they are plumbers really, and that is the chief, he has got wings on his hat and an axe
    PM = "he is the chief and he had to wait fifteen years for his go"; c = P(250, FY + 14, -740); f = W.unit(P(-0.2, 0, -1)); man(w, c, UP, f, JARL, 1.95, ((0.4, 2.0), (0.7, 1.0)), 0.1, part=PM); h = c + UP * 382; hd(h, 53, f, W.BLUE, FIRE, PM, False); [fill(w, h + UP * (34 + 22 * g), UP, f, (100 - 40 * g, 20, 106 - 40 * g), W.BLUE if g else JARL, PM, 446, 1130) for g in range(2)]; s = P(-f[2], 0, f[0]); [fill(w, h + UP * (54 + 30 * g) + s * e * (62 + 20 * g), f, W.unit(UP + s * e * 0.5), (34, 13, 70), W.BLUE if g else SHIP, PM, 446, 1130) for e in (-1, 1) for g in range(3)]; [fill(w, h + f * 40 - UP * (36 + 28 * g), f, s, (26, 22, 66 - 18 * g), FIRE, PM, 446, 1130) for g in range(3)]; disc(c + UP * 190 + f * 100 - s * 40, f, 78, W.BLUE, PM, 30, 13, lambda t: JARL if t > 0.7 else W.BLUE)
    for i in range(15):
        a = math.radians(-160 + 21.5 * i); c = P(math.cos(a) * 830, FY + 12, math.sin(a) * 800); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (SHIP, JARL)[i % 2]
        if np.linalg.norm(c - P(250, FY, -740)) < 190: continue
        man(w, c, UP, f, C, 1.4, ((0.6, 2.0), (0.1, 0.3)), 0.2, part="they had all got beards and they were plumbers really"); hd(c + UP * 274, 38, f, W.BLUE, (JARL, SHIP)[i % 2], "they had all got beards and they were plumbers really", False); q = c + UP * 330 + f * 90 + P(-f[2], 0, f[0]) * 40; [fill(w, q + UP * 40 * g, P(-f[2], 0, f[0]), UP, (15 if g < 1 else 44 - 12 * g, 13, 38), SHIP if g < 1 else W.BLUE if g == 1 else FIRE, "they had all got beards and they were plumbers really", 446, 1130) for g in range(3)]

    floors.lay(w, "rings", FY - 6, "that is the park and it is ever so dark they turned the lights off", FIRE, JARL)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it took them four months and it was a lovely boat", "he is the chief and he had to wait fifteen years for his go", "there was a rocket and then they all threw their torches in")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boat": eye([-150, 120, -1950], [0, 40, 0], 86),
    "chief": eye([-50, -350, -1950], [200, -580, -700], 42),
    "round": eye([1300, 450, -1250], [0, 0, 0], 60),
}
PARTS = {"nucleus": "Campfires", "membrane": "Fishbones", "cytoplasm": ("Ash", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Heterocentrotus", "Mass", 4), ("Euprymna", "Time", 4), ("Fregata", "Space", 4), ("Wobbegong", "Charge", 4), ("Turtle", "Time", 2))]
HIVES = []
