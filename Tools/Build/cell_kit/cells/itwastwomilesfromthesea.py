"""It is a ship and it is in a wood.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwastwomilesfromthesea"
SEED = 3509
NAME = "It Was Up a Hill and It Had Still Got Its Kettle On"
DESCRIPTION = "There was an island, and it blew up. And it was the loudest noise that there has ever been, and somebody heard it three thousand miles away, and he thought that it was some guns. And the sea stood up. And there was a ship, and it was in the harbour next door, and it was tied to a big buoy. And it had a wheel on each side. And the first wave put it up on the beach. And they thought that that was bad enough. And then there was another wave, and it was as high as a church. And it picked it up, and it took it over the top of the houses, and up the valley, and round the bend. And it put it down. And it was two miles from the sea. And it was in the middle of a forest, and it was across a river, like a bridge. And it was hardly even bent. And there was not anybody to ask about it. And there was a monkey on the funnel. And the trees grew up through it, and there were things in the engine. And people came, and they took a bit each, for a souvenir. And it was still there when they were old. And the moon was blue for years, and the sky was green, and everybody was painting it. And the buoy went as well, and that is up there too. It is next to the road. And there are some goats."
SUBJECT = "The gunboat Berouw, a paddle steamer carried two miles inland up the Koeripan valley by the tsunami of Krakatoa, 27 August 1883, and left whole across the river in the jungle at Telok Betong, Sumatra."
ORIGIN = {
    "maker": "a very big wave, and it had been in a hurry",
    "today": "there is a monkey up there and he has got used to it",
    "needs": "the tide to come in",
}
SHIP, GOATS, TREES = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for i in range(30):                                                       # and it had a wheel on each side
        a = math.tau * i / 30; n_ = P(math.cos(a), math.sin(a), 0); t_ = P(-math.sin(a), math.cos(a), 0)
        [fill(w, n_ * 500 + Z * (-150 + 110 * g), n_, t_, (34, 34, 96), W.BLUE if i % 5 == 0 else GOATS, "it had a wheel on each side", 446, 1130) for g in (-1, 1)]; fill(w, n_ * 568 + Z * -150, t_, n_, (190, 15, 86), W.BLUE if i % 6 == 0 else SHIP if i % 2 else GOATS, "it had a wheel on each side", 446, 1130) if i % 2 == 0 else None
    for i in range(29):                                                       # and there was a ship, and it was hardly even bent
        x = -1020 + 73 * i; sh = 0.00016 * x * x; wd = 210 * max(0.12, 1 - (abs(x) / 1080) ** 2.6)
        for g in (-1, 1):
            for h in range(4):
                p = P(x, -300 + sh - 74 * h, g * wd * (1 - 0.14 * h) + 90)
                if np.linalg.norm(p) > 1090 or np.linalg.norm(p) < 470: continue
                fill(w, p, P(0, -0.25, g), P(1, 0.0003 * x, 0), (68, 16, 66), W.BLUE if h == 0 and i % 2 or (h == 1 and i % 4 == 0) else GOATS if h == 3 else SHIP, "it was hardly even bent", 446, 1130)
        fill(w, P(x, -262 + sh, 90), UP, X, (wd * 1.9, 15, 66), W.BLUE if i % 4 == 0 else SHIP, "it was hardly even bent", 446, 1130) if 470 < np.linalg.norm(P(x, -262 + sh, 90)) < 1080 and abs(x) > 420 else None
    tube(w, [P(0, 640, 40), P(-6, 780, 40), P(-14, 940, 40)], [104, 98, 108], SHIP, "it had still got its kettle on", 17, 58, lambda t, k: W.BLUE if 0.55 < t < 0.75 else GOATS if t > 0.8 else SHIP); [fill(w, P(84 * x, 606 - 10 * abs(x), 84 * z + 20), UP, X, (80, 22, 80), W.BLUE if (x + z) % 3 == 0 else SHIP, "it was hardly even bent", 446, 1130) for x in range(-5, 6) for z in (-1, 0, 1)]
    for g in (-1, 1): tube(w, [P(760 * g, -190, 90), P(770 * g, 200, 100), P(752 * g, 560, 110)], [30, 25, 16], SHIP, "it was hardly even bent", 7, 60, lambda t, k: W.BLUE if int(t * 13) % 5 == 0 else SHIP); [rod(P(760 * g, 480 - 90 * m, 100), P((760 - 210 - 40 * m) * g, 380 - 200 * m * 0.6, 100), 11, W.BLUE, "it was hardly even bent", 60) for m in range(2)]
    mk_ = P(20, 960, -70); ball(mk_ + UP * 20, (40, 50, 36), GOATS, "there was a monkey on the funnel", 24, 12); ball(mk_ + UP * 92 + P(0, 0, -14), 34, GOATS, "there was a monkey on the funnel", 19, 11, lambda q: W.BLUE if q[2] < -0.55 else GOATS); tube(w, [mk_ + P(30, 0, 10), mk_ + P(96, -30, 0), mk_ + P(130, 40, 0), mk_ + P(96, 84, 0)], [11, 11, 10, 8], GOATS, "there was a monkey on the funnel", 5, 34); [tube(w, [mk_ + P(34 * e, 46, -10), mk_ + P(70 * e, 0, -40), mk_ + P(50 * e, -50, -50)], [12, 11, 11], GOATS, "there was a monkey on the funnel", 5, 32) for e in (-1, 1)]
    for n in range(11):                                                       # and the trees grew up through it
        x = (-930, -640, -470, 480, 640, 930, -800, 800, -300, 300, 560)[n]; z = (60, 330, -300, -290, 320, 80, -330, -340, 560, 580, 640)[n]; tp = (420, 640, 330, 380, 700, 380, 250, 200, 760, 720, 420)[n]
        pts = [P(x, -780, z), P(x + 26 * math.sin(n), -260, z), P(x * 0.96, tp * 0.5, z), P(x * 0.9, tp, z)]; pts = [q for q in pts if 480 < np.linalg.norm(q) < 1070]
        if len(pts) < 2: continue
        tube(w, pts, [48, 38, 30, 24][:len(pts)], TREES, "the trees grew up through it", 8, 64, lambda t, k: W.BLUE if (k + int(t * 17)) % 8 == 0 else TREES); c = pts[-1]
        for m in range(9): q = math.tau * m / 9 + n; e = P(math.cos(q), 0, math.sin(q)); [fill(w, c + e * (56 + 72 * j) + UP * (46 - 15 * j * j), UP + e * 0.42 * j, e - UP * 0.38 * j, (54 - 10 * j, 12, 82), W.BLUE if j == 0 and m % 3 == 0 else TREES, "the trees grew up through it", 446, 1130) for j in range(3) if np.linalg.norm(c + e * (56 + 72 * j)) < 1090]
    for x in range(-11, 12):                                                  # and it was across a river, like a bridge
        for z in range(-9, 10):
            p = P(x * 88, -800 + 90 * min(1, (abs(x) / 4.5) ** 2) + 14 * math.sin(z * 0.9 + x), z * 88); rv = abs(x + 0.8 * math.sin(z * 0.6)) < 2.7
            if np.linalg.norm(p) < 1100: fill(w, p, P(-0.2 * np.sign(x) * (not rv), 1, 0.15 * math.cos(z * 0.9)), Z, (84, 15, 84), W.BLUE if rv and (z + x) % 3 == 0 or (x * 5 + z * 3) % 17 == 0 else GOATS if rv else TREES, "it was across a river like a bridge", 446, 1130)
    by = P(-560, -580, -560); ball(by, (92, 92, 92), GOATS, "the buoy went as well", 40, 13, lambda q: W.BLUE if abs(q[1]) < 0.18 else SHIP if q[1] > 0.18 else GOATS); rod(by + UP * 92, by + UP * 170, 18, W.BLUE, "the buoy went as well", 40)
    [beast(w, P(330 + 150 * n, -700 + 30 * n, -640 + 90 * n), UP, W.unit(P((-1) ** n, 0, -0.5)), GOATS, 1.15, part="there are some goats") for n in range(3)]; tr = P(-330, -760, -640); man(w, tr, UP, W.unit(P(0.4, 0.5, 0.6)), SHIP, 1.7, ((1.0, 2.0), (0.9, 0.9)), 0.1, hat=W.BLUE, part="people came and they took a bit each")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a monkey on the funnel", "it had a wheel on each side", "the buoy went as well", "there are some goats", "people came and they took a bit each", "it had still got its kettle on")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ship": eye([0, 160, -1950], [0, 40, 0], 74),
    "funnel": eye([-420, 940, -1200], [0, 520, 0], 70),
    "bank": eye([480, -480, -1500], [0, -260, 0], 76),
}
PARTS = {"nucleus": "Pillarbox", "membrane": "Monkeyvines", "cytoplasm": ("Froglet", "even"), "sky": "Hornsforeverything"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Beetle", "Time", 3))]
HIVES = []
