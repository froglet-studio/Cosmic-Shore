"""It is ringing. It is still ringing. It is in the pond.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hethrewhistelephoneandsomebodysaidhello"
SEED = 4125
NAME = "If You Cry When You Do It You Get Extra"
DESCRIPTION = "It is a telephone and it is up in the air, and somebody has thrown it as hard as he could, and he looks so happy. And it is in Finland, it is a championship. And there was a lake, and there were a lot of telephones at the bottom of it, because people were cross, or they dropped them. And somebody said, let us do it on purpose, and then pick them up after. And you can do it like a stone, over your shoulder, and it is who goes the furthest. And there is another one where you can do it however you like, you can spin, and you can sing, and it is for how good it looks. And there was a man who kissed it first. And there was a lady who did a dance and she told it that it was over. And there is one for children. And you do not have your own one, there is a big box and you choose, and people look for a long time, they look for one that is like theirs. And a man threw one so far that nobody could find it. And so they rang it. And a long way off, in the grass, somebody picked it up."
SUBJECT = "Mobile Phone Throwing World Championships, Savonlinna Finland"
ORIGIN = {
    "maker": "somebody, in the grass, a long way off",
    "today": "ring ring, whirl, HUP, ring ring, plip, hello",
    "needs": "a pocket with a button on it",
}
PHONE, MEADOW, PEOPLE = W.TEAMS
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
    # that is the telephone, it is as big as a house and it is ringing, the core is in the screen, and those are the buttons
    PP = "that is the telephone and it is still ringing"; FY = -800; tl = W.unit(P(0.16, 1, 0)); sd = W.unit(P(1, -0.16, 0))
    for i in range(12):
        for m in range(17):
            u, v = (i - 5.5) * 100, (m - 7.2) * 104; q = sd * u + tl * v + Z * 40; r = np.linalg.norm(q)
            edge = i in (0, 11) or m in (0, 16); hole = r < 530
            if hole or r > 1088: continue
            if edge: [fill(w, q + Z * zz, -Z if not i in (0, 11) else (sd if i == 11 else -sd), tl, (95, 24, 99), W.BLUE if m % 6 == 5 else PHONE, PP, 446, 1130) for zz in (-50, 50)]
            else: fill(w, q, -Z, tl, (95, 16, 99), PEOPLE if (abs(u) < 480 and abs(v) < 520 and (i + m) % 2) else PHONE, PP, 446, 1130)
    PB = "and those are the buttons and the star one is stuck"
    for i in range(3):
        for m in range(3): q = sd * (i - 1) * 210 + tl * (-610 - 0 - 96 * m) + Z * -60; fill(w, q, -Z, sd, (150, 34, 70), W.BLUE if (i + m) % 2 else MEADOW, PB, 446, 1130) if 508 < np.linalg.norm(q) < 1090 else None
    for s in (-1, 1):
        for g in range(3): R = 700 + 120 * g; [fill(w, P(s * math.cos(b) * R, math.sin(b) * R + 60, -120), P(s * math.cos(b), math.sin(b), 0), P(-s * math.sin(b), math.cos(b), 0), (34, 16, R * 0.105), W.BLUE if g == 1 else MEADOW, "that is the ringing", 446, 1130) for n in range(7) for b in [math.radians(-6 + 8 * n)]]
    # that is the man, he has just thrown his, he is so happy, that is the lady, she kissed hers first, that is the box
    def phone(c, d, C, k=1.0): fill(w, c, W.unit(np.cross(d, X) if abs(d[0]) < 0.9 else np.cross(d, UP)), d, (44 * k, 20 * k, 92 * k), C, "those are the ones in the air", 446, 1130)
    for (i, (x, y, z)) in enumerate(((130, -420, -700), (330, -290, -640), (-150, -350, -720), (560, -160, -560), (-420, -230, -600), (720, 60, -420), (-700, 40, -420))): phone(P(x, y, z), W.unit(P(math.sin(2.3 * i), 1, 0.4 * math.cos(3 * i))), W.BLUE if i % 3 == 2 else PHONE if i % 3 else PEOPLE, 1.1)
    PM = "that is the man and he is so happy"; c = P(-60, FY + 14, -750); f = W.unit(P(0.6, 0, -0.7)); up = W.unit(UP + f * 0.16); man(w, c, up, f, PEOPLE, 2.0, ((0.9, 2.7), (0.5, 0.2)), 0.7, part=PM); hd(c + up * 392, 54, W.unit(f + UP * 0.3), W.BLUE, PHONE, PM, False)
    PL = "that is the lady and she is telling hers that it is over"; c = P(-420, FY + 14, -640); f = W.unit(P(0.4, 0, -0.9)); man(w, c, UP, f, PHONE, 1.8, ((0.8, 1.9), (0.7, 1.8)), 0.0, part=PL); hd(c + UP * 353, 50, f, W.BLUE, PEOPLE, PL, True); fill(w, c + f * 150 + UP * 330, W.unit(P(0.3, 0, -1)), UP, (48, 20, 92), W.BLUE, PL, 446, 1130)
    PX = "that is the box and you have to choose one like yours"; o = P(330, FY + 14, -680); [fill(w, o + P(math.cos(b) * 110, 60, math.sin(b) * 110), P(math.cos(b), 0, math.sin(b)), UP, (150, 16, 112), W.BLUE if n == 3 else PEOPLE, PX, 446, 1130) for n in range(4) for b in [math.tau * n / 4 + 0.3]]; [fill(w, o + P(60 * math.cos(2.4 * n) * (n % 3) / 2, 120 + 9 * n, 60 * math.sin(2.4 * n) * (n % 3) / 2), W.unit(P(math.sin(n), 1, math.cos(2 * n))), W.unit(P(math.cos(n), 0, 1)), (34, 13, 70), PHONE if n % 2 else W.BLUE, PX, 446, 1130) for n in range(9)]; c = P(540, FY + 14, -560); f = W.unit(P(-0.8, 0, -0.3)); up = W.unit(UP + f * 0.4); man(w, c, up, f, PEOPLE, 1.6, ((0.9, 1.0), (0.9, 0.9)), 0.0, part=PX); hd(c + up * 314, 45, W.unit(f - UP * 0.5), W.BLUE, MEADOW, PX, False)
    PH = "and that is somebody and they have said hello"; c = P(690, FY + 40, 330); f = W.unit(P(-0.4, 0, -0.9)); man(w, c, UP, f, PEOPLE, 1.5, ((0.8, 2.6), (0.3, 0.3)), 0.0, part=PH); hd(c + UP * 294, 42, f, W.BLUE, PHONE, PH, True); fill(w, c + UP * 300 + X * 74, X, UP, (34, 18, 84), PHONE, PH, 446, 1130)

    floors.lay(w, "sunflower", FY - 6, "that is the grass and there are eleven more in it", MEADOW, PEOPLE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the man and he is so happy", "that is the lady and she is telling hers that it is over", "that is the box and you have to choose one like yours")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "telephone": eye([-60, 160, -1950], [0, 60, 0], 92),
    "thrower": eye([-100, -260, -1950], [-120, -540, -720], 50),
    "box": eye([500, -200, -1850], [420, -620, -640], 40),
}
PARTS = {"nucleus": "Dice", "membrane": "Telegraph", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dytiscus", "Charge", 4), ("Rootvole", "Time", 3), ("Aix", "Space", 4), ("Triturus", "Mass", 4), ("Tadpole", "Charge", 4))]
HIVES = []
