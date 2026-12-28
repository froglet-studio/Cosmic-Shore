"""Two centimetres. Good. Tea. And two centimetres.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "itwentdowntherailwaywithitswindowsin"
SEED = 4080
NAME = "There Was Some Coal Under It and So They Moved the Church"
DESCRIPTION = "It is a church and it is on a train. And it is not a little one, it is a great big one, it is ten thousand tons, and it has got all its windows in. And there was a town and there was coal under it. And they knocked down all of the town, and there was only the church left standing there by itself. And somebody said, you can not knock down that, it is too beautiful. And so they took off its tower, and they put a big iron belt round it so that it did not burst, and they put it on wheels, and there were fifty-three little trucks under it. And they pushed it. And it went for half a mile, round a bend. And it went as fast as the end of a clock hand. And there was a man who only looked at whether it was cracking. And it took a month. And it had never been so far. And the candles did not go out, well they were not lit, but if they had been. And it is the heaviest thing that ever went on rails, it is in the book. And there is a lake now where the town was. And the church looks at it."
SUBJECT = "Church of the Assumption, Most, Czechoslovakia 1975, moved on rails for lignite mining"
ORIGIN = {
    "maker": "the lake, it is waiting to be let in",
    "today": "two centimetres, stop, look for cracks, two centimetres",
    "needs": "a flatter road, and a bit more notice",
}
CHURCH, TRUCKS, MEN = W.TEAMS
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
    # that is the church, it is a great big one, it has got all its windows in, it is on a train, and the core is inside
    PC = "that is the church and it is on a train"; FY = -800
    for s in range(10):
        a = math.radians(-72 + 36 * s) if False else math.tau * (s + 0.5) / 10; e_ = P(math.cos(a), 0, math.sin(a)); t_ = P(-math.sin(a), 0, math.cos(a)); front = math.sin(a) < -0.7
        for m in range(13):
            y = -430 + 84 * m
            for e in (-1, 1): q = e_ * 640 + t_ * e * 168 + UP * y; fill(w, q, W.unit(e_ + t_ * e * 0.3), UP, (62, 26, 79), W.BLUE if m % 6 == 0 else CHURCH, PC, 446, 1130) if np.linalg.norm(q) < 1085 else None
            if not front:
                q = e_ * 622 + UP * y
                if m < 2 or m == 11: [fill(w, q + t_ * g * 78, e_, UP, (73, 16, 79), W.BLUE if (m + g) % 5 == 0 else CHURCH, PC, 446, 1130) for g in (-1, 0, 1) if np.linalg.norm(q) < 1085]
                elif m < 11: fill(w, q, e_, UP, (13, 12, 79), MEN, "and those are the windows and not one of them broke", 446, 1130) if np.linalg.norm(q) < 1085 else None; fill(w, q, e_, t_, (12, 12, 200), MEN, "and those are the windows and not one of them broke", 446, 1130) if m % 3 == 0 and np.linalg.norm(q) < 1085 else None
            elif m > 10: [fill(w, e_ * 622 + UP * y + t_ * g * 78, e_, UP, (73, 16, 79), CHURCH, PC, 446, 1130) for g in (-1, 0, 1) if np.linalg.norm(e_ * 622 + UP * y) < 1085]
    for m in range(5): R = 660 - 128 * m; k = max(6, round(math.tau * R / 104)); [fill(w, q, W.unit(P(math.cos(b), 1.6, math.sin(b))), P(-math.sin(b), 0, math.cos(b)), (126, 15, math.tau * R / k * 0.9), W.BLUE if n % 7 == 0 else TRUCKS, "that is the roof and they left it on", 446, 1130) for n in range(k) for b in [math.tau * (n + 0.5 * (m % 2)) / k] for q in [P(math.cos(b) * R, 690 + 76 * m, math.sin(b) * R)] if np.linalg.norm(q) < 1085]
    for h in range(2): k = 40; [fill(w, P(math.cos(b) * 730, -360 + 300 * h, math.sin(b) * 730), P(math.cos(b), 0, math.sin(b)), P(-math.sin(b), 0, math.cos(b)), (44, 16, math.tau * 730 / k * 0.9), W.BLUE if n % 5 == 0 else TRUCKS, "that is the iron belt and it is so that it does not burst", 446, 1130) for n in range(k) for b in [math.tau * n / k] if not (h == 1 and math.sin(b) < -0.62)]
    # those are the trucks, there are fifty-three, and those are the rails, they go round a bend, there are four of them
    PT_ = "those are the trucks and there are fifty-three of them"
    for (j, x0) in enumerate((-430, -145, 145, 430)):
        for i in range(17):
            z = -800 + 100 * i; bend = 0.00012 * z * z * (1 if True else 0); q = P(x0 + bend, FY + 36, z)
            if np.linalg.norm(q) < 1085: fill(w, q, UP, W.unit(P(0.00024 * z, 0, 1)), (22, 26, 95), W.BLUE if i % 4 == 0 else TRUCKS, "those are the rails and they go round a bend", 446, 1130)
            if i % 2 == 0 and abs(z) < 620: [fill(w, P(x0 + bend, FY + 170, z) + P(dx * 46, 0, 0), UP, Z, (86, 66, 150), W.BLUE if (i // 2 + j) % 4 == 0 else TRUCKS, PT_, 446, 1130) for dx in (0,)]; [disc(P(x0 + bend + e * 56, FY + 94, z + dz), P(e, 0, 0), 40, MEN, PT_, 24, 11) for e in (-1, 1) for dz in (-42, 42)]
    # those are the men, that one is only looking for cracks, and that is the clock, it goes as fast as the end of the hand
    PM = "he is only looking to see if it is cracking"; c = P(-560, FY + 14, -610); f = W.unit(P(0.7, 0, 0.5)); man(w, c, UP, f, MEN, 1.7, ((0.9, 1.6), (0.4, 1.8)), 0.0, part=PM); hd(c + UP * 333, 47, W.unit(f + UP * 0.5), W.BLUE, TRUCKS, PM, False)
    PP = "and those ones are pushing, well, it is a machine"
    for i in range(5): c = P((i - 2) * 190, FY + 14, 770 - 30 * abs(i - 2)); f = P(0, 0, -1); up = W.unit(UP + f * 0.45); man(w, c, up, f, MEN, 1.5, ((1.0, 1.4), (1.0, 1.4)), 0.5, part=PP); hd(c + up * 294, 41, f, W.BLUE, CHURCH, PP, False)
    c = P(540, FY + 190, -650); disc(c, W.unit(P(-0.2, 0.1, -1)), 150, MEN, "it goes as fast as the end of the big hand", 48, 14, lambda t: W.BLUE if t < 0.75 else MEN); [fill(w, c + P(-6, 0, -34) + d * (20 + 40 * g), W.unit(P(-0.2, 0.1, -1)), d, (18, 14, 36), TRUCKS, "it goes as fast as the end of the big hand", 446, 1130) for (d, n) in ((W.unit(P(0, 1, 0.1)), 3), (W.unit(P(0.9, 0.3, -0.15)), 2)) for g in range(n)]

    floors.lay(w, "star", FY - 6, "that is where the town was and there is only grass", CHURCH, MEN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the church and it is on a train", "those are the trucks and there are fifty-three of them", "he is only looking to see if it is cracking")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "church": eye([-60, 60, -1950], [0, 60, 0], 88),
    "trucks": eye([-450, -450, -1900], [-60, -620, -500], 48),
    "clock": eye([350, -300, -1950], [500, -600, -640], 38),
}
PARTS = {"nucleus": "Clocks", "membrane": "Buoys", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Mass", 3), ("Minnow", "Charge", 5), ("WeaverBird", "Time", 4), ("Kingfisher", "Time", 3), ("Salamander", "Space", 4))]
HIVES = []
