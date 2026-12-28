"""It is some wallpaper and there is a lady behind it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasthepatternthatdidit"
SEED = 3495
NAME = "She Had Been Told to Have a Rest and to Look at the Wall"
DESCRIPTION = "Her husband was a doctor, and he said that there was nothing the matter with her. He said that she had got to have a lie down for three months, and she had not got to write anything. So she had a lie down. And it was a big room at the top of the house, and it had got bars on the windows. And there was the wallpaper. And it was yellow. And it was a horrible yellow, and it had got a smell. And the pattern went along, and then it did something it should not do, and it had got eyes in it, and they were upside down. And she said, could we have some different wallpaper. And he laughed, and he said, whatever next. And there was not anything else to look at. So she followed it round. And she did it every day. And at night, when the moon came in, there was another pattern, and it was at the back of the front one. And the front one was bars. And there was a lady in there, and she was creeping about, and she was giving it a shake. And she wanted to get out. And anybody would. So on the last night she locked the door, and she threw the key down the path. And she pulled, and the lady shook. And by the morning they had got yards of it off. And he came in, and he fell over. And she had to go round him every time."
SUBJECT = "The Yellow Wallpaper, Charlotte Perkins Gilman, 1892: the rest cure, the nursery with barred windows, a woman creeping behind the pattern, who peels the paper off, John faints."
ORIGIN = {
    "maker": "her husband, and he was a doctor",
    "today": "she has got hold of two of them and she is giving them a shake",
    "needs": "some different wallpaper",
}
LADY, BARS, PAPER = W.TEAMS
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
    for i in range(44):                                                       # and there was the wallpaper
        a = math.radians(-24 + 228 * i / 43)
        for r in range(15):
            y = -640 + 92 * r; R = 790 + 20 * (i % 2); p = P(math.cos(a) * R, y, math.sin(a) * R)
            if np.linalg.norm(p) > 1090 or (r > 10 and (i * 7 + r) % 4 == 0): continue
            sw = math.sin(i * 0.72 + 1.7 * math.sin(r * 0.8)) + math.sin(r * 0.9 - 1.3 * math.cos(i * 0.5)); fill(w, p, P(-math.cos(a), 0, -math.sin(a)), UP, (72, 9, 88), W.BLUE if sw > 1.35 else LADY if sw < -1.45 else BARS if -0.1 < sw < 0.08 else PAPER, "the pattern went along and then it did something it should not do", 446, 1130)
    for n in range(9):                                                        # and it had got eyes in it, and they were upside down
        a = math.radians(12 + 19.5 * n); c = P(math.cos(a) * 735, 330 - 560 * ((n * 0.618) % 1) + 200, math.sin(a) * 735); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); s_ = np.cross(UP, f)
        disc(c, f, 54, W.BLUE, "it had got eyes in it", 26, 13, lambda t: BARS if t < 0.4 else W.BLUE); [fill(w, c + s_ * 30 * v + UP * (-74 + 5 * abs(v) ** 1.5) - f * 6, f, s_, (15, 14, 28), LADY, "it had got eyes in it", 446, 1130) for v in (-2, -1, 0, 1, 2)]
    for n in range(8):                                                        # and the front one was bars
        x = (-760, -590, -420, -245, 245, 420, 590, 760)[n]; ph = n * 1.1; L_ = [P(x + 30 * math.sin(ph + j * 0.9), -760 + 118 * j, -(max(0, 640 ** 2 - x * x) ** 0.5) * 0.72 - 160) for j in range(14)]; L_ = [q for q in L_ if 470 < np.linalg.norm(q) < 1080]
        tube(w, L_, [21] * len(L_), BARS, "the front one was bars", 7, 58, lambda t, k, n=n: W.BLUE if int(t * 24) % 6 == n % 6 else BARS)
        for j in range(2, len(L_) - 1, 4): g = 1 if (j + n) % 2 else -1; [fill(w, L_[j] + P(g * (34 + 30 * math.sin(q)), 60 - 44 * math.cos(q) + 20, -12), P(0, 0, -1), P(math.cos(q) * g, math.sin(q), 0), (22, 14, 34), PAPER if n % 2 else BARS, "the front one was bars", 446, 1130) for q in (0.2, 0.9, 1.6, 2.3, 3.0, 3.7)]
    hd(P(0, 600, -330), 138, P(0, -0.12, -1), LADY, W.BLUE, "there was a lady in there", 2.0)
    for g in (-1, 1): tube(w, [P(110 * g, 440, -330), P(280 * g, 330, -400), P(252 * g, 150, -560)], [52, 44, 34], LADY, "she wanted to get out", 10, 42, lambda t, k: W.BLUE if 0.8 < t < 0.88 else LADY); [fill(w, P(262 * g, 132 - 30 * v, -650), P(0.3 * g, 0, -1), P(1, 0.1, 0), (24, 18, 82), LADY, "she wanted to get out", 446, 1130) for v in range(4)]
    for n in range(8):                                                        # and by the morning they had got yards of it off
        x = -620 + 178 * n; z0 = 420 - 0.0006 * x * x; [fill(w, P(x + 10 * m, 800 - 40 * abs(n - 3.5) - 150 * math.sin(0.62 * m) , z0 - 92 * m), P(0, math.cos(0.62 * m), 0.9 * math.sin(0.62 * m) + 0.1), P(0, -math.cos(0.62 * m) * 0.9, -0.8), (130, 12, 94), W.BLUE if m % 3 == 2 else PAPER, "they had got yards of it off", 446, 1130) for m in range(5) if 480 < np.linalg.norm(P(x, 800 - 40 * abs(n - 3.5) - 150 * math.sin(0.62 * m), z0 - 92 * m)) < 1080]
    for x in range(-10, 11): [fill(w, P(x * 86, -760, z * 88), UP, Z, (80, 13, 84), W.BLUE if (x * 3 + z) % 8 == 0 else LADY if x % 2 else PAPER, "it was a big room at the top of the house", 446, 1130) for z in range(-9, 9) if np.linalg.norm(P(x * 86, -760, z * 88)) < 1090]
    jh = P(-330, -690, -560); tube(w, [jh, jh + P(130, 6, -20), jh + P(270, 0, -30), jh + P(400, -14, -10)], [52, 66, 52, 34], BARS, "he came in and he fell over", 11, 42, lambda t, k: W.BLUE if k % 5 == 0 else BARS); ball(jh + P(-80, 6, 0), 56, PAPER, "he came in and he fell over", 27, 12); tube(w, [jh + P(60, 0, -60), jh + P(20, -20, -150), jh + P(-40, -24, -200)], [24, 22, 16], BARS, "he came in and he fell over", 7, 32)
    cr = P(420, -660, -430); tube(w, [cr + P(-110, 40, 0), cr, cr + P(140, 30, 20)], [48, 56, 90], LADY, "she had to go round him every time", 11, 40, lambda t, k: W.BLUE if k % 4 == 0 else LADY); hd(cr + P(-180, 70, -10), 54, P(-0.8, 0.1, -0.6), LADY, PAPER, "she had to go round him every time"); [tube(w, [cr + P(-100, 20, 36 * g), cr + P(-150, -70, 50 * g)], [20, 16], LADY, "she had to go round him every time", 6, 32) for g in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a lady in there", "she wanted to get out", "it had got eyes in it", "he came in and he fell over", "she had to go round him every time", "the front one was bars")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "wall": eye([0, 160, -1950], [0, 40, 0], 72),
    "lady": eye([-300, 520, -1400], [0, 360, -100], 66),
    "floor": eye([420, -420, -1600], [0, -260, 0], 78),
}
PARTS = {"nucleus": "Ribcage", "membrane": "Scrollwork", "cytoplasm": ("Key", "even"), "sky": "Bedroom"}
FLORA = [
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "PaperLantern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Deinopis", "Space", 4), ("Duskbat", "Charge", 4), ("Orthocone", "Time", 4), ("Whale", "Mass", 1), ("Caligo", "Mass", 4))]
HIVES = []
