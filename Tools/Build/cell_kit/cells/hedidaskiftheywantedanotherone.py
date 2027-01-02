"""It is a harp and he is only pretending to be bad at it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hedidaskiftheywantedanotherone"
SEED = 3543
NAME = "He Did Four Songs and He Counted All the Tents"
DESCRIPTION = "He was a king, and he had lost nearly all of it. He had got a bog, and he had got some friends, and that was the lot. And the other ones had got everything else, and they were on a hill, and they were having a party. And he said, what do they like. And somebody said, they like a tune. So he took his crown off, and he put some mud on. And he borrowed a harp, and he walked in at the front. And nobody said anything, because nobody ever looks at the band. And he sat down next to their king. And he did a sad one, and he did one about a duck. And while he was doing it he had a good look round. And he counted the tents, and he counted the horses, and he had a look at the bit of the fence that was broken. And there was nobody awake on the gate. And they gave him a chicken leg. And they said, you are all right, you are, come back on Friday. And he said that he would. And he did come back, and it was not on the Friday, and he had not brought the harp. And afterwards they all had a big wash in the river and they were friends, mostly."
SUBJECT = "The legend of King Alfred the Great disguised as a minstrel in the Danish camp of Guthrum before the battle of Edington in 878, told by William of Malmesbury; Athelney marshes, the harp, the later baptism of Guthrum."
ORIGIN = {
    "maker": "somebody who had not got time to do it properly",
    "today": "he is on his third one and he has got as far as forty",
    "needs": "a tent that is easy to count",
}
TENT, KING, HARP = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    bx = [P(-300, -760, -210), P(-520, -330, -170), P(-690, 160, -150), P(-800, 560, -140)]   # and he borrowed a harp
    tube(w, bx, [150, 128, 100, 72], HARP, "he borrowed a harp", 17, 58, lambda t, k: W.BLUE if (k * 5 + int(t * 21) * 2) % 17 == 0 else KING if t < 0.06 or t > 0.95 else HARP)
    nk = [P(-810, 590, -140), P(-560, 800, -150), P(-240, 720, -160), P(120, 760, -160), P(470, 850, -160), P(660, 760, -160)]; tube(w, nk, [74, 82, 66, 66, 84, 92], HARP, "he borrowed a harp", 13, 58, lambda t, k: W.BLUE if int(t * 30) % 4 == 0 and k % 3 == 0 else HARP)
    pl = [P(670, 740, -160), P(760, 300, -170), P(640, -250, -190), P(330, -640, -210), P(-120, -790, -220)]; tube(w, pl, [84, 76, 74, 84, 104], HARP, "he borrowed a harp", 13, 58, lambda t, k: W.BLUE if (k + int(t * 30)) % 6 == 0 else HARP)
    ball(P(740, 850, -170), (96, 88, 84), HARP, "he borrowed a harp", 36, 14, lambda q: W.BLUE if q[2] < -0.75 and abs(q[1]) < 0.4 else HARP)
    for i in range(13):                                                       # and they like a tune
        x = -640 + 98 * i; top = 720 + 30 * math.sin(i * 0.9); bot = max(-690 + 0.9 * max(0, -300 - x) * 1.9, -640 + 0.0011 * max(0, x) ** 2)
        k = int((top - bot) / 62); [fill(w, P(x, bot + (top - bot) * (j + 0.5) / k, -160), P(0, 0, -1), UP, (15, 15, 58), KING if i % 4 == 0 else W.BLUE, "they liked a tune", 446, 1130) for j in range(k) if math.hypot(x, bot + (top - bot) * (j + 0.5) / k) > 470]
    m = P(-330, -750, -580); sit(w, m, P(0.7, 0.1, -0.7), KING, 2.6, ((1.7, 1.5), (1.5, 0.9)), "he put some mud on"); hd(m + P(20, 350, -20), 96, P(0.25, 0.1, -1), KING, W.BLUE, "he put some mud on")
    cr = P(-640, -740, -480); [fill(w, cr + P(math.cos(q) * 84, 40 * h + 16 * (h and z % 2), math.sin(q) * 84), P(math.cos(q), 0, math.sin(q)), UP, (36, 13, 38 + 30 * (h and z % 2)), W.BLUE if z % 4 == 0 else HARP, "he took his crown off", 446, 1130) for h in (0, 1) for z in range(14) for q in [math.tau * z / 14]]
    n = 0
    for g in range(11):                                                       # and he counted the tents
        a = math.radians(-64 + 12.8 * g) + math.pi / 2; R = 860 + 60 * (g % 2); c = P(math.cos(a) * R, -520 + 40 * (g % 3), math.sin(a) * R * 0.98)
        if np.linalg.norm(c) > 1010: c = c * 1005 / np.linalg.norm(c)
        for h in range(5):
            r_ = 118 * (1 - h / 5.4); kk = max(5, round(math.tau * r_ / 56)); [fill(w, c + P(math.cos(q) * r_, 52 * h - 60, math.sin(q) * r_), P(math.cos(q), 0.55, math.sin(q)), P(-math.cos(q) * 0.55, 1, -math.sin(q) * 0.55), (52 - 3 * h, 13, 60), W.BLUE if z % 3 == 0 else TENT if g % 3 else KING, "he counted the tents", 446, 1130) for z in range(kk) for q in [math.tau * z / kk]]
        rod(c + P(0, 215, 0), c + P(0, 310, 0), 13, W.BLUE, "he counted the tents", 40); fill(w, c + P(36, 292, 0), P(0, 0, 1), X, (30, 9, 66), HARP, "he counted the tents", 446, 1130)
    for e, (x, z) in enumerate(((250, -620), (470, -540), (670, -420))): c = P(x, -715, z); sit(w, c, P(-0.6, 0, -0.75), TENT, 2.0 + 0.2 * (e == 1), (((0.9, 2.6), (1.2, 1.3)), ((1.0, 2.7), (1.0, 2.5)), ((1.2, 1.0), (0.9, 2.5)))[e], "they were having a party"); h_ = c + P(-10, 300 + 26 * (e == 1), -20); [tube(w, [h_ + P(52 * g, 40, 0), h_ + P(100 * g, 74, 0), h_ + P(108 * g, 136, 0)], [22, 17, 7], W.BLUE, "they were having a party", 7, 32) for g in (-1, 1)]
    tube(w, [P(40, -790, -700), P(70, -720, -715), P(90, -640, -720)], [22, 52, 34], HARP, "they gave him a chicken leg", 9, 34, lambda t, k: W.BLUE if t < 0.3 else HARP)
    for i in range(12): x = -1020 + 70 * i; [fill(w, P(-900 + 40 * math.sin(i), -560, -420 + 74 * i), P(-1, 0, 0), UP, (40, 14, 150), W.BLUE if i % 4 == 0 else TENT, "he looked at the bit of the fence that was broken", 446, 1130)] if i not in (5, 6) and np.linalg.norm(P(-900, -640, -420 + 74 * i)) < 1120 else None
    for x in range(-12, 13): [fill(w, P(x * 92, -850, z * 92), UP, X, (87, 14, 87), W.BLUE if (x + z * 2) % 5 == 0 else TENT if (x + z) % 2 else KING, "he had got a bog", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -850, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he took his crown off", "they gave him a chicken leg", "he put some mud on", "they were having a party", "they liked a tune", "he counted the tents", "he looked at the bit of the fence that was broken", "he borrowed a harp")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "harp": eye([0, 60, -2050], [0, 0, 0], 78),
    "him": eye([-620, -260, -1550], [-120, -180, -40], 70),
    "tents": eye([620, 420, -1450], [40, -120, 0], 74),
}
PARTS = {"nucleus": "Campfires", "membrane": "Lampions", "cytoplasm": ("Note", "streams"), "sky": "Bonfires"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Flytrap", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tiger", "Space", 2), ("Paradisaea", "Mass", 4), ("Lyrebird", "Charge", 4), ("FlyingFrog", "Time", 3), ("PeacockSpider", "Charge", 4))]
HIVES = []
