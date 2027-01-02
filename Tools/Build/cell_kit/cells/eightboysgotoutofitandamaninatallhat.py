"""Two hundred and twenty-seven gallons, two quarts. And one boy.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "eightboysgotoutofitandamaninatallhat"
SEED = 4101
NAME = "Everybody Wrote Down How Much Tea and One Lady Was Right"
DESCRIPTION = "It is a kettle, and it is gold, and it is as big as a car, and it is hanging over a shop, and there is steam coming out of it. And it is a shop for tea. And they put it up and everybody said, how much does it hold? And so they had a competition, and you wrote it on a bit of paper, and you could win some tea. And thirteen thousand people did it. And on the day there were ten thousand people in the street. And somebody took the lid off to measure it. And a boy got out. And then another boy got out. And there were eight boys, one after the other one, and then there was a man, and he had got a tall hat on. And everybody cheered. And then they did it properly, with a jug, and it took an hour. And eight people had got it right. And it was in the newspaper. And it has moved, three times, because they knocked the shop down and they built it again, and the kettle always comes too. And there is a tiny pipe up to it so that it steams all day. And it has never made one cup of tea."
SUBJECT = "Boston Steaming Kettle, Oriental Tea Company, Court Street 1875 guessing contest, eight boys and a man in a tall hat"
ORIGIN = {
    "maker": "the ninth boy, he is still in there, he likes it",
    "today": "one, two, three, four, how many MORE, eight, and a hat",
    "needs": "a cup, just one, after all this time",
}
KETTLE, BOY, STREET = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is the kettle, it is as big as a house, the core is the tea, and that is the lid, it is off
    PK = "that is the kettle and it is over the shop"; FY = -800
    for r in range(13):
        y = -430 + 84 * r; t = r / 12; R = 640 * (1 - 0.18 * abs(2 * t - 0.8) ** 2) if r < 10 else 640 - 90 * (r - 9); R = max(R, math.sqrt(max(0, 520 ** 2 - y * y))); k = round(math.tau * R / 100)
        for n in range(k):
            b = math.tau * (n + 0.5 * (r % 2)) / k; e_ = P(math.cos(b), 0, math.sin(b)); q = e_ * R + UP * y
            if e_[2] < -0.42 and 1 < r < 9 and abs(q[0]) < 440: continue
            if 508 < np.linalg.norm(q) < 1085: fill(w, q, W.unit(e_ + UP * (0.7 if r > 9 else 0.1)), P(-e_[2], 0, e_[0]), (80, 11, math.tau * R / k * 0.9), W.BLUE if r in (1, 9) and n % 2 else KETTLE, PK, 446, 1130)
    pts = [P(-600, -190, -60), P(-740, -90, -90), P(-840, 60, -110), P(-900, 210, -120), P(-960, 300, -130)]; tube(w, pts, [120, 98, 78, 62, 56], KETTLE, "and that is where the steam comes out and it is always on", 9, 80, lambda t, k: W.BLUE if k % 9 == 0 else KETTLE, th=13)
    for i in range(16): q = P(-900 + 34 * i + 40 * math.sin(1.7 * i), 380 + 34 * i, -130 + 60 * math.sin(1.1 * i)); fill(w, q, W.unit(P(math.sin(i), 0.4, -1)), W.unit(P(0.5, 1, 0)), (66 + 3 * i, 13, 60), W.BLUE if i % 3 else BOY, "and that is where the steam comes out and it is always on", 446, 1130) if np.linalg.norm(q) < 1080 else None
    for g in range(15): a = math.radians(12 + 156 * g / 14); q = P(math.cos(a) * 690, 400 + math.sin(a) * 560, 40); fill(w, q, P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (66, 40, 116), W.BLUE if g % 4 == 0 else STREET, "that is the handle and it goes over the top", 446, 1130) if np.linalg.norm(q) < 1085 else None
    # those are the boys, they are all coming out, there are eight, and that is the man, he has got a tall hat on
    PB = "those are the boys and there are eight of them"
    for (i, (x, y, z)) in enumerate(((330, 480, -420), (520, 130, -480), (560, -170, -560), (500, -440, -640), (380, FY + 14, -740), (210, FY + 14, -790), (40, FY + 14, -800), (-130, FY + 14, -790))):
        c = P(x, y, z); f = W.unit(P(0.4 if y > -700 else -0.8, 0, -0.8)); up = W.unit(UP + X * (0.25 if y > -700 else 0)); man(w, c, up, f, BOY, 1.15, ((0.8, 2.7), (0.8, 2.5)) if i % 2 else ((0.4, 1.4), (0.8, 2.6)), 0.5, part=PB); hd(c + up * 226, 37, f, W.BLUE, STREET if i % 2 else KETTLE, PB, False)
    PH = "and that is a man and he has got a tall hat on"; c = P(-60, 640, -300); f = W.unit(P(0.1, 0, -1)); man(w, c, UP, f, STREET, 1.3, ((0.8, 2.6), (0.4, 0.6)), 0.0, part=PH); h = c + UP * 255; hd(h, 40, f, W.BLUE, BOY, PH, False); [fill(w, h + UP * (36 + 34 * g), UP, X, (94 if g == 0 else 62, 14 if g == 0 else 32, 94 if g == 0 else 62), W.BLUE if g == 1 else STREET, PH, 446, 1130) for g in range(4)]
    PJ = "that is the man with the jug and he has got to start again"; c = P(-430, FY + 14, -660); f = W.unit(P(0.6, 0, -0.6)); man(w, c, UP, f, STREET, 1.8, ((0.9, 1.6), (0.6, 0.9)), 0.1, part=PJ); hd(c + UP * 353, 49, W.unit(f + UP * 0.5), W.BLUE, KETTLE, PJ, False); o = c + f * 180 + UP * 300; [fill(w, o + P(math.cos(b) * 48, 52 * m, math.sin(b) * 48), P(math.cos(b), 0, math.sin(b)), UP, (44, 11, 48), W.BLUE if m == 1 else KETTLE, PJ, 446, 1130) for m in range(2) for n in range(6) for b in [math.tau * n / 6]]

    for i in range(14):
        a = math.radians(20 + (160 - (20)) * i / max(1, 14 - 1)); c = P(math.cos(a) * 860, FY + 10, math.sin(a) * 860); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (STREET, BOY)[i % len((STREET, BOY))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.3, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="and those are all the people who guessed"); hd(c + UP * 1.3 * 196, 27 * 1.3, W.unit(f + UP * 0.3), W.BLUE, (STREET, BOY)[(i + 1) % len((STREET, BOY))], "and those are all the people who guessed", i % 3 == 0)

    floors.lay(w, "street", FY - 6, "that is the street and there is some spilled", STREET, BOY)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are the boys and there are eight of them", "and that is a man and he has got a tall hat on", "that is the kettle and it is over the shop")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "kettle": eye([-60, 200, -1950], [-40, 60, 0], 92),
    "boys": eye([400, -150, -1950], [300, -430, -680], 50),
    "hat": eye([-100, 950, -1500], [-60, 780, -300], 40),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Gaslights", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cockroach", "Time", 3), ("Earwig", "Charge", 4), ("Mouse", "Mass", 3), ("Squirrel", "Space", 2), ("Myrmecobius", "Space", 4))]
HIVES = []
