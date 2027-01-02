"""She is not dead. She is steering. Mind the corpse!
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "theyranwiththecoffinandtheladywaswaving"
SEED = 4120
NAME = "He Is in the Shed and He Is Very Cold and He Is Fine"
DESCRIPTION = "It is a race and they are carrying coffins, and there are six people for each one, and there is somebody sitting up in it and waving. And it is because of a grandpa. And he died, and his family put him in a shed, with a lot of ice, so that he could be woken up later when somebody had worked out how. And it was in a very small town on a mountain. And the grown-ups said, you can not keep a grandpa in a shed. And they had a big argument about it. And then they said, oh well, he is no trouble. And every month a man goes up with a lorry and gives him some new ice. And then the town had a party for him, and now it is every year, in the snow, and it is for three days. And they have a race with coffins, and it is through mud, and they fall over. And they jump in a cold pond, and there is a person who has dressed up like a turkey. And there is a dance, and you go as a grandpa. And he has not seen any of it. And when he does wake up, they are going to have to explain."
SUBJECT = "Frozen Dead Guy Days, Nederland Colorado, coffin races, Grandpa Bredo on dry ice"
ORIGIN = {
    "maker": "the lady, she is not dead, she is waving",
    "today": "squelch, heave, whee, brr, splash",
    "needs": "a lid that is not so slippery",
}
COFFIN, RUNNERS, SNOW = W.TEAMS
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
    # that is the big coffin, it is the gate, you run through it, the core is hung up in it like a lamp
    PG = "that is the big one and you have to run through it"; FY = -800
    out = [(-330, -640), (-560, 330), (-330, 960), (330, 960), (560, 330), (330, -640), (-330, -640)]
    for (a, b) in zip(out[:-1], out[1:]):
        A, B = P(a[0], a[1], 0), P(b[0], b[1], 0); L = np.linalg.norm(B - A); n = max(3, round(L / 92)); d = W.unit(B - A); o_ = W.unit(P(d[1], -d[0], 0))
        for g in range(n):
            q = A + d * L * (g + 0.5) / n
            for (j, z) in enumerate((-190, -95, 0, 95, 190)):
                p_ = q + Z * z - (o_ if np.dot(o_, q) < 0 else -o_) * (0 if np.linalg.norm(q) > 540 else 530 - np.linalg.norm(q)) * 1.0
                fill(w, p_, o_, d, (90, 20, L / n * 0.92), W.BLUE if j in (0, 4) and g % 3 == 1 else COFFIN if (g + j) % 4 else RUNNERS, PG, 446, 1130) if 508 < np.linalg.norm(p_) < 1090 else None
    # that is the one in the race, six people have got it, and that is her, she is sitting up and waving
    PC = "that is the one in the race and it is winning"; c = P(-20, FY + 330, -640); d = W.unit(P(1, 0, -0.12)); s_ = W.unit(np.cross(UP, d)); wd = (56, 88, 104, 92, 74, 56)
    for g in range(6):
        o = c + d * (g - 2.5) * 88; fill(w, o - UP * 46, UP, d, (wd[g] * 1.9, 16, 83), W.BLUE if g == 2 else COFFIN, PC, 446, 1130); [fill(w, o + s_ * e * wd[g], s_, d, (86, 16, 83), W.BLUE if g in (1, 4) else COFFIN, PC, 446, 1130) for e in (-1, 1)]
    PL = "that is the lady and she is not dead"; q = c + d * 40 - UP * 10; man(w, q, UP, W.unit(d - Z * 0.6), SNOW, 1.35, ((0.6, 2.9), (0.8, 2.2)), 0.0, part=PL); hd(q + UP * 265, 40, W.unit(d - Z * 0.9), W.BLUE, RUNNERS, PL, True)
    PR = "and those are the runners and there have to be six"
    for (i, (g, e)) in enumerate(((-2.1, -1), (0, -1), (2.1, -1), (-2.1, 1), (0, 1), (2.1, 1))): o = c + d * g * 92 + s_ * e * 124; o = P(o[0], FY + 20, o[2]); up = W.unit(UP + d * 0.24); man(w, o, up, d, RUNNERS if i % 2 else SNOW, 1.35, ((0.3, 2.7), (0.7, 0.6)), 0.8, part=PR) if np.linalg.norm(o) < 1105 else None; hd(o + up * 265, 38, d, W.BLUE, COFFIN, PR, i % 3 == 1) if np.linalg.norm(o) < 1105 else None
    # that is the shed, he is in it, he is very cold and he is fine, and that is the turkey
    PS = "that is the shed and grandpa is in it and he is fine"; o = P(560, FY + 20, 130)
    for i in range(4):
        for m in range(4): [fill(w, o + P((i - 1.5) * 90, 50 + 92 * m, e * 170), Z, UP, (84, 18, 87), W.BLUE if m == 1 and i == 2 else COFFIN if i % 2 else SNOW, PS, 446, 1130) for e in (-1, 1)]
    for e in (-1, 1): [fill(w, o + P(e * (44 + 88 * g), 520 - 66 * g, (j - 1.5) * 96), W.unit(P(e * 0.66, 1, 0)), Z, (104, 22, 91), W.BLUE, PS, 446, 1130) for g in range(3) for j in range(4)]
    PT_ = "and that is a person and they have come as a turkey"; q = P(-540, FY + 30, -520); man(w, q, UP, W.unit(P(0.6, 0, -0.7)), COFFIN, 1.4, ((0.6, 1.8), (0.6, 1.8)), 0.0, part=PT_); hd(q + UP * 274, 40, W.unit(P(0.6, 0, -0.7)), W.BLUE, RUNNERS, PT_, False); [fill(w, q + UP * 200 + P(math.cos(b), math.sin(b), 0) * (100 + 74 * g) + Z * 70, -Z, P(math.cos(b), math.sin(b), 0), (44 + 12 * g, 13, 70), W.BLUE if g else (RUNNERS if n % 2 else COFFIN), PT_, 446, 1130) for n in range(8) for b in [math.radians(-10 + 28 * n)] for g in range(2)]
    PM = "those are the mountains and there is a lot of snow on them"
    for i in range(28):
        a = math.radians(-10 + 200 * i / 27); H = 230 + 240 * abs(math.sin(4.2 * a)); [fill(w, P(math.cos(a) * (960 - 50 * j), FY + 50 + H * j / 2.2, math.sin(a) * (960 - 50 * j)), W.unit(P(-math.cos(a), 0.55, -math.sin(a))), P(-math.sin(a), 0, math.cos(a)), (H * 0.42, 14, 112), W.BLUE if j == 3 else SNOW if (i + j) % 3 else RUNNERS, PM, 446, 1130) for j in range(4) if np.linalg.norm(P(math.cos(a) * (960 - 50 * j), FY + 50 + H * j / 2.2, math.sin(a) * (960 - 50 * j))) < 1085]

    floors.lay(w, "stones", FY - 6, "that is the mud and somebody has fallen in it", SNOW, RUNNERS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the lady and she is not dead", "and those are the runners and there have to be six", "that is the one in the race and it is winning")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "gate": eye([-60, 200, -1950], [0, 110, 0], 92),
    "race": eye([60, -200, -1950], [-20, -520, -640], 50),
    "shed": eye([1200, 100, -1450], [480, -560, 100], 48),
}
PARTS = {"nucleus": "Candles", "membrane": "Tracery", "cytoplasm": ("Snowflake", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bison", "Mass", 2), ("Siskin", "Space", 4), ("Elasmotherium", "Charge", 2), ("MuskOx", "Time", 2), ("Bear", "Mass", 2))]
HIVES = []
