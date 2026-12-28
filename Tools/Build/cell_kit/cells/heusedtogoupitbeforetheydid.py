"""It is a cat and it has been all the way round.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heusedtogoupitbeforetheydid"
SEED = 3552
NAME = "He Had Been to Sea All His Life and He Was Only a Cat"
DESCRIPTION = "He was born on a ship, and he fell off it when he was little. And it was night, and they put a rope over, and he climbed up it. And they all said, oh, he will do. And he was all black, and he had got white feet, and he had got a white star on his front, and it looked like he had put it on. And he could do a jump over your hands. And when they had to go up the mast in a hurry, then somebody shouted, away up aloft, and he was always the first one up. And he had his dinner with the officers. And he did not snatch. He just put his paw out, and he put it on your arm, very politely, and you gave him a bit. And if you were talking then he had the whole lot off your fork. And he went all the way round Australia, and nobody had ever done that, and nobody had ever done it with a cat. And he looked after the bread. And then the ship hit a reef, and they were all on a bit of sand for seven weeks, and he was the one who cheered them up. And his captain got put in prison on an island, and he went too. And one day he did not come back. And his captain wrote him a whole book."
SUBJECT = "Trim, the ship's cat of Matthew Flinders, born on HMS Reliance in 1799, who sailed round Australia on HMS Investigator, was wrecked on Wreck Reef in 1803 and vanished on Mauritius; Flinders wrote A Biographical Tribute to the Memory of Trim."
ORIGIN = {
    "maker": "a ship, and he fell off it",
    "today": "he is on the captain's fork",
    "needs": "somebody to talk so that he can have the rest",
}
SHIP, SEA, CAT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    ct = P(0, 640, 30)                                                        # and he was all black, and he had got white feet
    ball(ct, (300, 206, 190), CAT, "he was all black", 54, 18, lambda q: W.BLUE if q[1] < -0.55 and abs(q[0]) < 0.5 and q[2] < -0.1 else CAT)
    for e in (-1, 1):
        [fill(w, ct + P(e * (232 - 20 * m), 176 + 46 * m, -40), P(e * 0.3, 0.1, -1), P(-0.3 * e, 1, 0), (118 - 30 * m, 40, 46), W.BLUE if m == 1 else CAT, "he was all black", 446, 1130) for m in range(4)]
        disc(ct + P(118 * e, 26, -176), P(0.35 * e, 0, -1), 64, W.BLUE, "he put his paw on your arm very politely", 26, 20, lambda t: SHIP if t > 0.55 else SEA if t < 0.3 else W.BLUE)
        [rod(ct + P(70 * e, -76 + 16 * j, -196), ct + P(330 * e, -110 + 62 * j, -230), 10, W.BLUE, "he was all black", 54) for j in range(3)]
        tube(w, [P(300 * e, 560, 60), P(560 * e, 420, 30), P(690 * e, 120, -20), P(660 * e, -200, -90), P(560 * e, -420, -190)], [150, 146, 116, 84, 78], CAT, "he was all black", 16, 56, lambda t, k: W.BLUE if t > 0.8 or (k * 5 + int(t * 21)) % 41 == 0 else CAT); ball(P(530 * e, -480, -250), (108, 70, 104), W.BLUE, "he had got white feet", 36, 14); [ball(P((530 + 56 * g) * e, -490, -350), 34, W.BLUE, "he had got white feet", 20, 12) for g in (-1, 0, 1)]
    ball(ct + P(0, -30, -196), (40, 30, 30), SHIP, "he was all black", 22, 12); tube(w, [P(620, 60, 260), P(900, 120, 180), P(980, 380, 60), P(840, 560, -20), P(900, 690, -60)], [60, 56, 54, 50, 34], CAT, "he was all black", 11, 52, lambda t, k: W.BLUE if t > 0.9 else CAT)
    for i in range(5): a = math.tau * i / 5 + math.pi / 2; rod(P(0, 455, -200), P(math.cos(a) * 74, 455 + math.sin(a) * 60, -215), 26, W.BLUE, "he had got a white star", 34)
    dk = P(0, -640, -80)                                                      # and he went to sea
    for i in range(-9, 10):
        x = i * 88; wd = 330 * math.sqrt(max(0, 1 - (x / 900) ** 2)); sh = 0.00016 * x * x
        for j in range(-4, 5):
            z = j * 82
            if abs(z) < wd: fill(w, dk + P(x, sh, z), UP, X, (76, 18, 84), W.BLUE if (i + j) % 7 == 0 else SHIP, "he looked after the bread", 446, 1130)
        for m in range(4):
            for g in (-1, 1): p = dk + P(x * (1 - 0.05 * m), sh + 60 - 74 * m, g * (wd + 30 - 34 * m)); (fill(w, p, P(0, -0.35, g), X, (66, 22, 84), W.BLUE if m == 1 else SEA if m == 0 and i % 2 else SHIP, "he was born on a ship", 446, 1130) if np.linalg.norm(p) < 1120 and wd + 30 - 34 * m > 0 else None)
    for x, h_ in ((-790, 5), (790, 5)): pass
    for g, x in enumerate((-880, 880)):                                       # and he was always the first one up
        rod(P(x * 0.92, -560, 60), P(x * 0.92, 430, 60), 34, SHIP, "he was always the first one up", 58, 5)
        for v in range(3): y = -300 + 260 * v; [fill(w, P(x * 0.92 + 62 * (i - 1.5) * (1 - 0.1 * v), y + 62 * m, 20 - 40 * math.sin(math.pi * (m + 0.5) / 3)), P(0, 0.5 * (m - 1), -1), UP, (56, 11, 58), W.BLUE if (i + m) % 2 else SEA, "he was always the first one up", 446, 1130) for i in range(4) for m in range(3) if np.linalg.norm(P(x * 0.92 + 62 * (i - 1.5), y + 62 * m, 0)) < 1115]
    fk = P(-300, -300, -600); man(w, P(-640, -600, -480), UP, P(1, 0, -0.35), SHIP, 1.9, ((1.8, 1.5), (0.6, 0.5)), 0, hat=SEA, part="he had his dinner with the officers"); rod(P(-510, -300, -500), P(-280, -270, -590), 18, W.BLUE, "you gave him a bit", 40); [rod(P(-280, -270 + 22 * e, -590), P(-200, -262 + 22 * e, -615), 10, W.BLUE, "you gave him a bit", 34) for e in (-1, 0, 1)]; ball(P(-190, -256, -622), (44, 30, 34), SEA, "you gave him a bit", 24, 12)
    for n in range(4): b_ = P(300 + 116 * n, -560 + 14 * n, -400 + 40 * n); ball(b_, (52, 42, 44), SEA if n % 2 else SHIP, "he looked after the bread", 24, 12, lambda q: W.BLUE if q[1] > 0.6 else SHIP)
    for r in range(11):                                                       # and he went all the way round Australia
        for i in range(-11, 12):
            x = i * 94; z = -760 + 150 * r; y = -850 + 44 * math.sin(i * 0.8 + r * 1.1); p = P(x, y, z)
            if np.linalg.norm(p) < 1115: fill(w, p, P(-0.35 * math.cos(i * 0.8 + r * 1.1), 1, -0.3), X, (120, 14, 90), W.BLUE if math.sin(i * 0.8 + r * 1.1) > 0.75 else SEA, "he went all the way round Australia", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got a white star", "you gave him a bit", "he put his paw on your arm very politely", "he had his dinner with the officers", "he was all black", "he had got white feet", "he looked after the bread", "he was always the first one up")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cat": eye([0, 120, -2050], [0, 40, 0], 78),
    "fork": eye([-560, -40, -1550], [-140, 0, -40], 70),
    "face": eye([280, 620, -1500], [20, 340, 0], 68),
}
PARTS = {"nucleus": "Anchors", "membrane": "Rigging", "cytoplasm": ("Rain", "even"), "sky": "Tallships"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crab", "Mass", 3), ("Swift", "Space", 2))]
HIVES = []
